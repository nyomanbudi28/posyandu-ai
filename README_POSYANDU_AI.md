# POSYANDU AI

## Panduan Instalasi dan Penggunaan

POSYANDU AI adalah aplikasi web proyek kelompok untuk mendukung
pencatatan data balita, pemantauan pertumbuhan, dan akses informasi
edukasi ibu dan anak. Pengguna sasaran aplikasi adalah kader Posyandu
dan orang tua.

## 1. Teknologi

-   Python dan Streamlit: menjalankan aplikasi web.
-   SQLite: penyimpanan data lokal.
-   Ollama dengan model `qwen3:1.7b`: chatbot lokal.
-   FAISS dan Sentence Transformers: pencarian informasi Buku KIA (RAG).
-   PyMuPDF: merender halaman asli dari PDF Buku KIA di pop-up sumber.
-   Plotly: visualisasi grafik.

## 2. Struktur folder penting

``` text
POSYANDU_AI_Colab/
|-- documents/
|   `-- Buku_KIA_2024.pdf
|-- embeddings/
|   |-- kia_embeddings.npy
|   `-- kia_metadata.json
|-- vector_database/
|   `-- kia_faiss.index
`-- source_code_clean/
    |-- app.py
    |-- database.py
    |-- requirements.txt
    |-- data/
    |   `-- posyandu.db
    `-- modules/
        |-- balita.py
        |-- chatbot.py
        `-- growth.py
```

Pertahankan struktur folder tersebut. `source_code_clean` harus tetap
berada di dalam folder utama proyek karena aplikasi mencari folder
`embeddings`, `vector_database`, dan PDF asli di `documents` berdasarkan
lokasi proyek.

## 3. Persyaratan

-   Windows 10/11 dan Python.
-   Ollama terpasang.
-   Model `qwen3:1.7b` tersedia di Ollama.
-   Koneksi internet saat memasang dependensi dan mengunduh model
    embedding pertama kali.

Periksa Python dan model:

``` cmd
py --version
ollama list
```

Jika model Qwen belum tersedia:

``` cmd
ollama pull qwen3:1.7b
```

## 4. Instalasi pertama kali

1.  Ekstrak seluruh paket proyek.
2.  Buka Command Prompt (CMD).
3.  Masuk ke folder utama proyek. Sesuaikan alamat dengan lokasi folder
    di komputer:

``` cmd
cd /d "C:\Users\Admin\Downloads\POSYANDU_AI_Colab"
```

4.  Pasang dependensi:

``` cmd
py -m pip install -r source_code_clean\requirements.txt
```

Jika muncul pesan pustaka belum ditemukan, pasang pustaka yang
disebutkan pada pesan error. Contoh pustaka inti:

``` cmd
py -m pip install streamlit plotly requests faiss-cpu sentence-transformers pymupdf
```

## 5. Menjalankan aplikasi

1.  Pastikan Ollama berjalan dan model `qwen3:1.7b` tersedia.
2.  Pastikan CMD berada di folder utama proyek.
3.  Jalankan:

``` cmd
py -m streamlit run source_code_clean\app.py
```

4.  Buka alamat lokal yang ditampilkan Streamlit, biasanya:

`http://localhost:8501`

Biarkan CMD tetap terbuka selama aplikasi digunakan. Untuk menghentikan
aplikasi, tekan `Ctrl + C` pada jendela CMD.

## 6. Panduan penggunaan

Nama menu dan tampilan dapat mengikuti versi aplikasi yang dibagikan.

### Akun pengguna

Aplikasi membuat akun demonstrasi berikut saat database belum memiliki
akun:

| Peran | Username | Password |
| --- | --- | --- |
| Kader | `kader_demo` | `KaderDemo!2026` |
| Orang tua | `ortu_demo` | `OrtuDemo!2026` |

Gunakan akun tersebut untuk demonstrasi lokal. Ganti kata sandi sebelum
aplikasi digunakan di luar demonstrasi. Jangan mengubah database secara
manual tanpa koordinasi.

### Data balita

Gunakan menu data balita untuk melihat atau mengelola data sesuai hak
akses akun. Data nyata hanya boleh dimasukkan setelah memperoleh izin
orang tua/wali. Orang tua dapat melengkapi nama orang tua/wali, hubungan
dengan anak, nomor HP/WhatsApp, dan alamat saat mendaftarkan balita, atau
memperbaruinya kemudian.

### Pemantauan pertumbuhan

Orang tua dapat memilih balita pada menu **Pertumbuhan**, lalu mengirim
satu laporan per bulan berisi tanggal ukur, berat badan, dan panjang/
tinggi badan. Lingkar kepala dan catatan bersifat opsional. Berat badan
akan muncul pada grafik BB/U. Panjang/tinggi badan dan lingkar kepala
tersimpan di riwayat pengukuran. Kader tetap dapat mencatat pengukuran
melalui menu yang sama. Grafik merupakan alat bantu pencatatan dan
edukasi, bukan pengganti penilaian tenaga kesehatan.

### Chatbot edukasi Buku KIA

1.  Buka menu **Chatbot AI**.
2.  Ketik pertanyaan seputar informasi ibu dan anak.
3.  Tunggu chatbot mencari bagian dokumen yang relevan dan menyusun
    jawaban.
4.  Periksa halaman sumber yang disebutkan, jika tersedia.

Pada jawaban dengan sumber Buku KIA, pilih tombol **Lihat halaman asli**
di bawah sumber untuk membuka gambar halaman PDF asli di pop-up. PDF
berisi halaman bentang; nomor yang ditampilkan adalah nomor halaman PDF
yang dipakai indeks pencarian.

Contoh pertanyaan: - Kapan bayi mulai diberikan MPASI? - Apa informasi
yang perlu diperhatikan dalam pemberian MPASI?

Chatbot menggunakan pencarian dokumen (RAG) melalui indeks FAISS dan
metadata Buku KIA, kemudian mengirim konteks yang ditemukan ke model
Qwen melalui Ollama. Jawaban AI dapat keliru atau tidak lengkap. Untuk
keluhan, tanda bahaya, diagnosis, atau keputusan medis, hubungi kader
atau tenaga kesehatan.

## 7. Berbagi aplikasi dengan rekan tim

### Menjalankan di komputer masing-masing

Bagikan seluruh folder proyek dalam satu berkas ZIP. Setiap anggota
memasang Python, dependensi, serta Ollama dan model yang diperlukan
sesuai panduan ini.

### Akses melalui jaringan lokal

Saat Streamlit berjalan, CMD dapat menampilkan `Network URL`. Rekan yang
berada di jaringan lokal yang sama dapat mencoba alamat tersebut selama
komputer host dan aplikasi tetap menyala serta firewall mengizinkan
koneksi.

`localhost` hanya dapat diakses dari komputer yang menjalankan aplikasi.
Untuk akses dari luar jaringan lokal, gunakan metode hosting/tunnel yang
disetujui tim. Jangan membuka database atau data pribadi tanpa
pengamanan.

## 8. Pemecahan masalah

| Pesan/kondisi | Langkah pemeriksaan |
| --- | --- |
| `No module named 'streamlit'` | Jalankan `py -m pip install -r source_code_clean\requirements.txt`. |
| `No module named 'plotly'` | Jalankan `py -m pip install plotly`. |
| `No module named 'faiss'` | Jalankan `py -m pip install faiss-cpu`. |
| `No module named 'sentence_transformers'` | Jalankan `py -m pip install sentence-transformers`. |
| `No module named 'pymupdf'` | Jalankan `py -m pip install pymupdf`. |
| Ollama tidak dapat dihubungi | Pastikan Ollama berjalan dan periksa `ollama list`. |
| Indeks FAISS atau metadata tidak ditemukan | Pastikan `vector_database\kia_faiss.index` dan `embeddings\kia_metadata.json` ada di folder utama proyek. |
| Halaman asli Buku KIA tidak tampil | Pastikan `documents\Buku_KIA_2024.pdf` tersedia dan PyMuPDF terpasang melalui `requirements.txt`. |
| Aplikasi tidak terbuka | Periksa pesan error di CMD dan pastikan server Streamlit masih berjalan. |

## 9. Catatan data dan keamanan

-   Buat salinan cadangan database sebelum perubahan besar.
-   Jangan menghapus `posyandu.db`, indeks FAISS, metadata, atau
    embeddings tanpa memahami dampaknya.
-   Gunakan data simulasi untuk demonstrasi. Data balita nyata hanya
    boleh digunakan dengan izin dan perlindungan yang sesuai.
-   Chatbot bukan alat diagnosis atau pengganti tenaga kesehatan.
-   Gunakan akun masing-masing dan jaga kerahasiaan kata sandi.

## 10. Informasi proyek

**Nama:** POSYANDU AI\
**Jenis:** Proyek kelompok / aplikasi web edukasi dan pencatatan
Posyandu\
**Pengguna sasaran:** Kader Posyandu dan orang tua

Perbarui README ini jika struktur folder, dependensi, atau fitur berubah
pada versi berikutnya.
