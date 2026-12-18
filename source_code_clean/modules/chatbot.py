
import json
import re
import requests
import faiss
import pymupdf as fitz
import streamlit as st
from pathlib import Path
from sentence_transformers import SentenceTransformer

# ============================================================
# KONFIGURASI
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]

FAISS_PATH = BASE_DIR / "vector_database" / "kia_faiss.index"
METADATA_PATH = BASE_DIR / "embeddings" / "kia_metadata.json"
BOOK_PDF_PATH = BASE_DIR / "documents" / "Buku_KIA_2024.pdf"

EMBEDDING_MODEL = (
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:1.7b"

TOP_K = 5

SYSTEM_PROMPT = """
Anda adalah POSYANDU AI, asisten edukasi kesehatan ibu dan anak.

Aturan menjawab:
1. Gunakan konteks Buku KIA yang diberikan sebagai sumber utama.
2. Jangan mengarang informasi yang tidak terdapat dalam konteks.
3. Jika informasi tidak ditemukan, katakan bahwa informasi belum tersedia.
4. Gunakan bahasa Indonesia yang sederhana dan mudah dipahami.
5. Cantumkan nomor halaman sumber jika tersedia.
6. Jangan mendiagnosis atau meresepkan obat.
7. Untuk tanda bahaya, arahkan pengguna mencari pertolongan tenaga kesehatan.
8. Jawaban AI bukan pengganti tenaga kesehatan.
"""

# ============================================================
# MEMUAT DATABASE DAN MODEL
# ============================================================

_index = None
_metadata = None
_encoder = None


@st.cache_data(show_spinner=False, max_entries=64)
def render_book_page(page_number):
    """Render a 1-based PDF page as an image for the source dialog."""
    if not BOOK_PDF_PATH.exists():
        raise FileNotFoundError(f"Berkas Buku KIA tidak ditemukan: {BOOK_PDF_PATH}")

    with fitz.open(BOOK_PDF_PATH) as book:
        page_index = int(page_number) - 1
        if page_index < 0 or page_index >= len(book):
            raise ValueError(f"Halaman PDF {page_number} tidak tersedia.")
        page = book.load_page(page_index)
        pixmap = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
        return pixmap.tobytes("png")


def remove_unavailable_answer_images(answer):
    """Replace model-provided image URLs with text; page images come from the local PDF."""
    return re.sub(
        r"!\[([^\]]*)\]\([^)]*\)",
        lambda match: (
            f"📖 {match.group(1)} (gunakan tombol halaman sumber di bawah untuk melihat halaman asli)"
            if match.group(1).strip()
            else "📖 (gunakan tombol halaman sumber di bawah untuk melihat halaman asli)"
        ),
        answer,
    )


def load_knowledge_base():
    global _index, _metadata, _encoder

    if _index is None:
        if not FAISS_PATH.exists():
            raise FileNotFoundError(f"Index FAISS tidak ditemukan: {FAISS_PATH}")

        _index = faiss.read_index(str(FAISS_PATH))

    if _metadata is None:
        if not METADATA_PATH.exists():
            raise FileNotFoundError(f"Metadata tidak ditemukan: {METADATA_PATH}")

        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            _metadata = json.load(f)

    if _encoder is None:
        _encoder = SentenceTransformer(EMBEDDING_MODEL)

    if _index.ntotal != len(_metadata):
        raise ValueError(
            f"Jumlah index ({_index.ntotal}) tidak cocok "
            f"dengan metadata ({len(_metadata)})."
        )

    return _index, _metadata, _encoder


# ============================================================
# PENCARIAN INFORMASI BUKU KIA
# ============================================================

def retrieve_context(question, top_k=TOP_K):
    index, metadata, encoder = load_knowledge_base()

    query_vector = encoder.encode(
        [question],
        convert_to_numpy=True
    ).astype("float32")

    distances, indices = index.search(query_vector, top_k)

    results = []

    for distance, idx in zip(distances[0], indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue

        item = metadata[int(idx)]

        results.append({
            "text": item.get("text", ""),
            "page": item.get("page", "?"),
            "document": item.get("document", "Buku KIA"),
            "block": item.get("block"),
            "distance": float(distance)
        })

    context_parts = []

    for i, item in enumerate(results, start=1):
        context_parts.append(
            f"[Sumber {i} | {item['document']} | "
            f"Halaman {item['page']}]\n{item['text']}"
        )

    return "\n\n".join(context_parts), results


# ============================================================
# MEMBUAT JAWABAN DENGAN QWEN
# ============================================================

def ask_posyandu(question, context=None):
    if context is None:
        context, sources = retrieve_context(question)
    else:
        sources = []

    user_content = (
        f"KONTEKS DOKUMEN BUKU KIA:\n"
        f"{context or 'Informasi tidak ditemukan dalam dokumen.'}\n\n"
        f"PERTANYAAN PENGGUNA:\n{question}\n\n"
        "Jawablah berdasarkan konteks dokumen. "
        "Sertakan halaman sumber yang mendukung jawaban."
    )

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content}
            ],
            "stream": False,
            "options": {
                "temperature": 0.2,
                "num_ctx": 4096
            }
        },
        timeout=180
    )

    if not response.ok:
        try:
            detail = response.json().get("error", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(f"Ollama HTTP {response.status_code}: {detail}")

    answer = remove_unavailable_answer_images(response.json()["message"]["content"])

    return answer, sources
