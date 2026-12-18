# POSYANDU AI

## Panduan Instalasi dan Penggunaan

POSYANDU AI adalah aplikasi web proyek kelompok untuk mendukung
pencatatan data balita, pemantauan pertumbuhan, dan akses informasi
edukasi ibu dan anak. Pengguna sasaran aplikasi adalah kader Posyandu
dan orang tua.

## 1. Teknologi

-   Python 3.12 dan Streamlit: menjalankan aplikasi web.
-   SQLite: penyimpanan data lokal.
-   Ollama dengan model `qwen3:1.7b`: chatbot lokal.
-   Requests: komunikasi dengan Ollama.
-   Pandas dan Plotly: pengolahan data serta grafik.
-   FAISS dan Sentence Transformers: pencarian informasi Buku KIA (RAG).
-   PyMuPDF: merender halaman asli dari PDF Buku KIA di pop-up sumber.

## 2. Versi aktif dan struktur proyek

``` text
posyandu-ai/
|-- README.md                 # satu-satunya panduan proyek
|-- documents/Buku_KIA_2024.pdf
|-- embeddings/kia_embeddings.npy, kia_metadata.json
|-- vector_database/kia_faiss.index
|-- source_code_clean/
|   |-- app.py                 # entry point aplikasi aktif
|   |-- database.py            # SQLite dan migrasi skema
|   |-- requirements.txt
|   |-- data/posyandu.db       # dibuat/digunakan lokal; jangan dibagikan
|   `-- modules/               # modul fitur aktif
`-- source_code/               # salinan starter lama, bukan entry point aktif
```

Jalankan dan kembangkan aplikasi dari `source_code_clean`. Jangan
menambahkan fitur baru ke salinan lama di `source_code/`. Aplikasi aktif
mencari PDF dan indeks di folder utama proyek, sehingga jangan memindahkan
`documents`, `embeddings`, atau `vector_database` ke dalam `source_code_clean`.
Folder `processed_documents` berisi hasil ekstraksi/visualisasi kerja dan
tidak dibaca langsung oleh aplikasi saat berjalan.

## 3. Persyaratan

-   Windows 10/11 dan Python 3.12.
-   Ollama terpasang.
-   Model `qwen3:1.7b` tersedia di Ollama.
-   Koneksi internet saat memasang dependensi dan mengunduh model
    embedding pertama kali.

Periksa Python dan Ollama:

``` cmd
py -3.12 --version
ollama list
```

Jika model Qwen belum tersedia:

``` cmd
ollama pull qwen3:1.7b
```

## 4. Instalasi pertama kali

1.  Clone atau ekstrak proyek.
2.  Buka Command Prompt (CMD) dan masuk ke folder utama proyek. Sesuaikan
    alamat dengan lokasi folder di komputer:

``` cmd
cd /d "C:\lokasi\folder\posyandu-ai"
```

3.  Buat dan aktifkan virtual environment:

``` cmd
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
```

Jika `.venv` sudah ada, aktifkan dan periksa `python --version`. Jika
versinya bukan 3.12, buat environment terpisah agar environment yang
lama tidak tertimpa:

``` cmd
py -3.12 -m venv .venv-py312
.venv-py312\Scripts\activate.bat
```

Setelah environment Python 3.12 aktif, pasang dependensi:

``` cmd
python -m pip install --upgrade pip
python -m pip install -r source_code_clean\requirements.txt
```

## 5. Menjalankan aplikasi

1.  Pastikan Ollama berjalan dan model `qwen3:1.7b` tersedia.
2.  Pastikan CMD berada di folder utama proyek.
3.  Jalankan:

``` cmd
python -m streamlit run source_code_clean\app.py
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

Gunakan akun tersebut hanya untuk demonstrasi lokal. Aplikasi belum
menyediakan pendaftaran akun, penggantian kata sandi, atau reset kata
sandi; jangan gunakan kredensial demo untuk penggunaan non-demonstrasi.
Jangan mengubah database secara manual tanpa koordinasi.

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
melalui menu yang sama. Warna garis grafik mengikuti jenis kelamin
(biru untuk laki-laki, pink untuk perempuan). Tabel pemantauan menandai
tren berat badan, tetapi tidak menyatakan anak sehat/tidak sehat atau
menghitung status N/T resmi KMS. Grafik merupakan alat bantu pencatatan
dan edukasi, bukan pengganti penilaian tenaga kesehatan.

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

Contoh pertanyaan:

-   Kapan bayi mulai diberikan MPASI?
-   Apa informasi yang perlu diperhatikan dalam pemberian MPASI?

Chatbot menggunakan pencarian dokumen (RAG) melalui indeks FAISS dan
metadata Buku KIA, kemudian mengirim konteks yang ditemukan ke model
Qwen melalui Ollama. Jawaban AI dapat keliru atau tidak lengkap. Untuk
keluhan, tanda bahaya, diagnosis, atau keputusan medis, hubungi kader
atau tenaga kesehatan.

## 7. Menambahkan modul/fitur

-   Letakkan modul fitur aktif di `source_code_clean/modules/`.
-   Buat fungsi render pada modul tersebut, lalu impor dan hubungkan ke
    navigasi/tampilan dari `source_code_clean/app.py`.
-   Untuk perubahan tabel SQLite, tambahkan migrasi yang aman dan dapat
    dijalankan ulang di `database.init_db()` pada `database.py`. Jangan
    mengedit file database secara manual.
-   Tambahkan dependensi baru ke `source_code_clean/requirements.txt` dan
    perbarui dokumentasi jika cara instalasi atau penggunaan berubah.
-   Fitur chatbot bergantung pada PDF, metadata, embedding, dan indeks
    FAISS yang sudah tersedia. Mengubah dokumen sumber memerlukan
    pembuatan ulang metadata, embedding, dan indeks agar tetap selaras.
    Jadwal imunisasi terstruktur di `modules/chatbot.py` juga perlu
    dicocokkan kembali dengan PDF bila sumber Buku KIA berubah.
-   Belum ada rangkaian automated test pada proyek ini. Sebelum
    membagikan perubahan, jalankan aplikasi lokal dan periksa alur fitur
    sesuai peran pengguna.

## 8. Berbagi aplikasi dengan rekan tim

### Menjalankan di komputer masing-masing

Jangan mengarsipkan seluruh folder kerja karena berisi database lokal,
virtual environment, cache, dan arsip lama. Paket untuk rekan cukup
memuat `README.md`, `documents/`, `embeddings/`, `vector_database/`, serta
kode `source_code_clean/` termasuk `requirements.txt`. Jangan sertakan
file `*.db`, `.venv*`, `__pycache__/`, `source_code/`, atau
`source_backup/`. Saat pertama dijalankan, aplikasi membuat database
lokal dan akun demonstrasi jika database belum berisi pengguna. Setiap
anggota memasang Python, dependensi, Ollama, dan model sesuai panduan ini.

### Akses melalui jaringan lokal

Saat Streamlit berjalan, CMD dapat menampilkan `Network URL`. Rekan yang
berada di jaringan lokal yang sama dapat mencoba alamat tersebut selama
komputer host dan aplikasi tetap menyala serta firewall mengizinkan
koneksi.

`localhost` hanya dapat diakses dari komputer yang menjalankan aplikasi.
Untuk akses dari luar jaringan lokal, gunakan metode hosting/tunnel yang
disetujui tim. Jangan membuka database atau data pribadi tanpa
pengamanan.

## 9. Pemecahan masalah

| Pesan/kondisi | Langkah pemeriksaan |
| --- | --- |
| `No module named 'streamlit'` | Aktifkan `.venv`, lalu jalankan `python -m pip install -r source_code_clean\requirements.txt`. |
| `No module named 'plotly'` | Aktifkan `.venv`, lalu pasang dependensi dari `source_code_clean\requirements.txt`. |
| `No module named 'faiss'` | Aktifkan `.venv`, lalu pasang dependensi dari `source_code_clean\requirements.txt`. |
| `No module named 'sentence_transformers'` | Aktifkan `.venv`, lalu pasang dependensi dari `source_code_clean\requirements.txt`. |
| `No module named 'pymupdf'` | Aktifkan `.venv`, lalu pasang dependensi dari `source_code_clean\requirements.txt`. |
| Ollama tidak dapat dihubungi | Pastikan Ollama berjalan dan periksa `ollama list`. |
| Indeks FAISS atau metadata tidak ditemukan | Pastikan `vector_database\kia_faiss.index` dan `embeddings\kia_metadata.json` ada di folder utama proyek. |
| Halaman asli Buku KIA tidak tampil | Pastikan `documents\Buku_KIA_2024.pdf` tersedia dan PyMuPDF terpasang melalui `requirements.txt`. |
| Aplikasi tidak terbuka | Periksa pesan error di CMD dan pastikan server Streamlit masih berjalan. |

## 10. Catatan data dan keamanan

-   Buat salinan cadangan database sebelum perubahan besar.
-   Database lokal, cache Python, dan virtual environment tidak boleh
    dikirim ke GitHub. Database saat ini dibuat otomatis saat aplikasi
    pertama kali berjalan; gunakan data demonstrasi lokal.
-   Jangan menghapus indeks FAISS, metadata, atau embeddings tanpa
    memahami dampaknya.
-   Gunakan data simulasi untuk demonstrasi. Data balita nyata hanya
    boleh digunakan dengan izin dan perlindungan yang sesuai.
-   Gunakan sumber resmi dan terverifikasi untuk dokumen pengetahuan
    chatbot. Jangan masukkan identitas pasien atau data pribadi ke indeks
    RAG.
-   Chatbot bukan alat diagnosis atau pengganti tenaga kesehatan.
-   Jangan bagikan kredensial akun demonstrasi. Pengelolaan akun pribadi
    belum tersedia pada prototipe ini.

## 11. Informasi proyek

**Nama:** POSYANDU AI\
**Jenis:** Proyek kelompok / aplikasi web edukasi dan pencatatan
Posyandu\
**Pengguna sasaran:** Kader Posyandu dan orang tua

Perbarui README ini jika struktur folder, dependensi, atau fitur berubah
pada versi berikutnya.
