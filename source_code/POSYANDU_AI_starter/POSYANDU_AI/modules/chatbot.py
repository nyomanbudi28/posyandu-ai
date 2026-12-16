import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:1.7b"

SYSTEM_PROMPT = """
Anda adalah POSYANDU AI, asisten edukasi kesehatan ibu dan anak.
Jawab dalam bahasa Indonesia yang sederhana.
Gunakan hanya konteks dokumen yang diberikan jika tersedia.
Jika konteks tidak memuat jawaban, katakan bahwa informasi belum tersedia
dan sarankan pengguna menghubungi kader atau tenaga kesehatan.
Jangan mendiagnosis, meresepkan obat, atau menentukan status gizi dari
data yang tidak lengkap. Untuk tanda bahaya, arahkan mencari pertolongan
tenaga kesehatan segera. Jawaban AI bukan pengganti tenaga kesehatan.
"""

def ask_posyandu(question, context=""):
    user_content = (
        f"KONTEKS DOKUMEN:\n{context or 'Belum ada dokumen rujukan.'}\n\n"
        f"PERTANYAAN:\n{question}"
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
            "options": {"temperature": 0.2, "num_ctx": 4096}
        },
        timeout=180
    )
    response.raise_for_status()
    return response.json()["message"]["content"]
