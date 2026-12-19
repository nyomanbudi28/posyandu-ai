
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

TOP_K = 8

SYSTEM_PROMPT = """
Anda adalah POSYANDU AI, asisten edukasi kesehatan ibu dan anak.

Cara menjawab:
1. Jawab inti pertanyaan dengan jelas dan informatif. Jangan hanya menyuruh pengguna bertanya kepada kader atau tenaga kesehatan.
2. Gunakan konteks Buku KIA yang diberikan sebagai sumber utama. Jangan menambahkan jadwal, manfaat, dosis, atau anjuran dari ingatan umum jika tidak didukung konteks.
3. Uraikan informasi penting secara proaktif dengan bahasa Indonesia sederhana. Untuk pertanyaan luas, berikan ringkasan yang berguna dan jelaskan rincian yang tersedia.
4. Untuk pertanyaan jadwal imunisasi bayi/baduta, ikuti persis bagian konteks berjudul JADWAL TERSTRUKTUR BUKU KIA. Jangan mengubah urutan umur-vaksin, menambahkan vaksin, atau menyimpulkan bahwa vaksin tertentu diberikan saat lahir jika jadwal menyebut umur lain.
5. Untuk pertanyaan imunisasi lain, jelaskan hanya rincian yang didukung konteks. Jika tersedia, uraikan tujuan/manfaat, imunisasi kejar, batas usia, dan catatan jadwal. Gunakan tabel agar urutan usia mudah dibaca. Isi hanya kolom yang didukung konteks; jangan menebak bagian tabel yang tidak terbaca.
6. Untuk topik lain, susun jawaban dengan poin atau langkah praktis yang relevan. Jelaskan kapan harus mencari bantuan tenaga kesehatan hanya jika konteks mendukungnya atau pertanyaan membutuhkan penilaian pribadi.
7. Jika rincian tidak ditemukan atau tidak terbaca dalam konteks, sebutkan secara spesifik bagian yang belum tersedia. Tetap sampaikan hal yang memang didukung Buku KIA.
8. Cantumkan halaman Buku KIA yang benar-benar tersedia di konteks. Jangan membuat nomor sumber, nomor halaman, atau klaim seperti "Sumber 6".
9. Jangan mendiagnosis atau meresepkan obat. Jawaban AI adalah edukasi, bukan pengganti penilaian tenaga kesehatan.
"""

IMMUNIZATION_SCHEDULE_CONTEXT = """
[JADWAL TERSTRUKTUR BUKU KIA | Buku KIA 2024 | PDF halaman 64, halaman cetak 124-125]
Jadwal imunisasi dasar bayi dan baduta yang tercantum pada tabel:
- Usia 0-24 jam: HB0.
- Usia 1 bulan: BCG dan OPV 1.
- Usia 2 bulan: DPT-HB-Hib 1, OPV 2, PCV 1, dan RV 1*.
- Usia 3 bulan: DPT-HB-Hib 2, OPV 3, PCV 2, dan RV 2*.
- Usia 4 bulan: DPT-HB-Hib 3, OPV 4, IPV 1, dan RV 3*.
- Usia 9 bulan: Campak Rubela 1 dan IPV 2***.
- Usia 10 bulan: JE**.
- Usia 12 bulan: PCV 3.
- Usia 18 bulan: DPT-HB-Hib 4 dan Campak Rubela 2.
Catatan kaki tabel: * Imunisasi RV harus dilengkapi sebelum usia 8 bulan. ** JE hanya diberikan di beberapa provinsi dan kabupaten/kota percontohan. *** IPV 2 untuk wilayah endemis. Tabel mencantumkan penyakit yang dicegah, antara lain hepatitis B/kanker hati, tuberkulosis, polio, difteri, pertusis, tetanus, meningitis, pneumonia, diare, campak-rubela, dan Japanese encephalitis.
Jadwal ini adalah jadwal dalam Buku KIA, bukan bukti bahwa seorang anak sudah menerima vaksinnya. Status anak harus dilihat dari catatan imunisasi.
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

        # This two-page spread stores the printed page 124 sideways. Crop that
        # schedule and rotate it upright so its text remains readable in chat.
        if "imunisasi dasar bayi dan baduta" in page.get_text().casefold():
            schedule = fitz.Rect(65, 100, 510, 750)
            pixmap = page.get_pixmap(
                matrix=fitz.Matrix(1.7, 1.7).prerotate(90),
                clip=schedule,
                alpha=False,
            )
            return pixmap.tobytes("png")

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

    # The embedding search can rank a general child-care page highly because
    # it contains a passing reminder to get immunized. Do not show that page
    # as an immunization source when its actual content is about MPASI.
    question_lower = question.casefold()
    is_immunization_question = any(
        term in question_lower for term in ("imunisasi", "vaksin", "vaksinasi")
    )
    if is_immunization_question:
        specific_immunization_terms = (
            "jadwal imunisasi", "manfaat imunisasi", "imunisasi dasar",
            "imunisasi lanjutan", "imunisasi kejar", "usia pemberian imunisasi",
            "hb0", "bcg", "opv", "ipv", "pcv", "dpt-hb-hib",
            "campak-rubela", "campak rubela", "rotavirus", "rv ",
        )

        def is_relevant_immunization_chunk(item):
            content = item["text"].casefold()
            has_mpasi = "mpasi" in content or "makanan pendamping asi" in content
            has_specific_immunization = any(term in content for term in specific_immunization_terms)
            # Keep focused vaccine content and mixed pages only when they
            # contain substantive vaccine details, not a one-line reminder.
            return not has_mpasi or has_specific_immunization

        results = [item for item in results if is_relevant_immunization_chunk(item)]

    context_parts = []

    for item in results:
        context_parts.append(
            f"[{item['document']} | Halaman {item['page']}]\n{item['text']}"
        )

    unique_sources = []
    seen_sources = set()
    for item in results:
        source_key = (item["document"], item["page"])
        if source_key not in seen_sources:
            seen_sources.add(source_key)
            unique_sources.append(item)

    context = "\n\n".join(context_parts)
    if is_immunization_question:
        context = f"{context}\n\n{IMMUNIZATION_SCHEDULE_CONTEXT}"
        if not any(source.get("page") == 64 for source in unique_sources):
            unique_sources.append({"page": 64, "document": "Buku KIA 2024"})

    return context, unique_sources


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
