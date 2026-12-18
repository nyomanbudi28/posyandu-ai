# POSYANDU AI

Dokumentasi instalasi, menjalankan aplikasi, dan catatan penggunaan
untuk proyek POSYANDU AI.

> **Status:** prototipe pengembangan. Periksa kembali konfigurasi dan
> dependensi pada folder proyek sebelum digunakan pada komputer lain
> atau dipublikasikan.

## 1. Persyaratan

-   Windows 10/11.
-   Python yang kompatibel dengan seluruh paket di `requirements.txt`.
-   Ollama sudah terpasang dan dapat dijalankan.
-   Model Ollama `qwen3:1.7b` sudah diunduh.
-   Folder proyek memiliki file `app.py`, `requirements.txt`, dan PDF
    `documents/Buku_KIA_2024.pdf` di folder utamanya.

Periksa versi Python:

``` cmd
python --version
```

Periksa apakah Ollama tersedia:

``` cmd
ollama --version
```

## 2. Buka terminal di folder utama proyek

Buka Command Prompt atau PowerShell, lalu pindah ke folder utama POSYANDU AI.
Folder ini berisi `.venv` dan subfolder `source_code_clean`:

``` powershell
cd "C:\lokasi\folder\POSYANDU_AI"
```

File `app.py` dan `requirements.txt` berada di dalam `source_code_clean`.
Aktifkan virtual environment dari folder utama. Untuk PowerShell:

``` powershell
.\.venv\Scripts\Activate.ps1
```

Untuk Command Prompt (CMD):

``` cmd
.venv\Scripts\activate.bat
```

Jika aktivasi PowerShell ditolak karena kebijakan skrip, jalankan sesi
PowerShell berikut dengan izin sementara, lalu aktifkan kembali:

``` powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 3. Siapkan virtual environment

Jika `.venv` belum ada, buat virtual environment dari folder utama
(cukup dilakukan satu kali):

``` powershell
python -m venv .venv
```

Jika berhasil, prompt terminal biasanya diawali dengan `(.venv)`. Tetap
berada di folder utama proyek untuk menjalankan perintah berikut.

Perbarui pip dan pasang dependensi. Jalankan perintah berikut dari
folder utama proyek (folder yang berisi `source_code_clean`):

``` powershell
python -m pip install --upgrade pip
python -m pip install -r .\source_code_clean\requirements.txt
```

Jika virtual environment sudah tersedia, tidak perlu membuatnya lagi.
Cukup aktifkan dari folder utama dan jalankan perintah instalasi di atas.

## 4. Pastikan model Ollama tersedia

Periksa daftar model:

``` cmd
ollama list
```

Pastikan `qwen3:1.7b` tercantum. Jika belum ada, unduh:

``` cmd
ollama pull qwen3:1.7b
```

Ollama biasanya berjalan sebagai aplikasi latar belakang di Windows.
Jika belum berjalan, buka aplikasi Ollama dari Start Menu.
Alternatifnya, jalankan di jendela CMD tersendiri:

``` cmd
ollama serve
```

Jika muncul pesan bahwa alamat/port sudah digunakan, kemungkinan layanan
Ollama sudah berjalan. Jangan menjalankan beberapa server Ollama
sekaligus.

## 5. Jalankan POSYANDU AI

Di terminal yang berada di folder utama proyek dan virtual environment-nya
aktif, jalankan:

``` powershell
python -m streamlit run .\source_code_clean\app.py
```

Tunggu sampai Streamlit menampilkan alamat aplikasi. Buka alamat lokal
berikut di browser:

``` text
http://localhost:8501
```

Biarkan jendela CMD tetap terbuka selama aplikasi digunakan. Untuk
menghentikan aplikasi, tekan `Ctrl + C` pada jendela CMD tersebut.

## 6. Menjalankan ulang pada hari berikutnya

Jika aplikasi dan virtual environment sudah pernah disiapkan, urutannya
cukup:

``` cmd
cd /d "C:\lokasi\folder\POSYANDU_AI"
.venv\Scripts\activate.bat
ollama list
python -m streamlit run source_code_clean\app.py
```

Pastikan Ollama aktif dan model yang diperlukan tersedia sebelum menguji
fitur chatbot.

## 7. Akses dari perangkat lain

### Akses dalam satu jaringan lokal (LAN)

Untuk uji coba dari perangkat lain yang terhubung ke jaringan Wi-Fi/LAN
yang sama, jalankan Streamlit dengan alamat server `0.0.0.0`:

``` cmd
python -m streamlit run source_code_clean\app.py --server.address 0.0.0.0 --server.port 8501
```

Cari alamat IPv4 komputer yang menjalankan aplikasi:

``` cmd
ipconfig
```

Dari perangkat lain pada jaringan yang sama, buka:

``` text
http://ALAMAT-IP-KOMPUTER:8501
```

Ganti `ALAMAT-IP-KOMPUTER` dengan IPv4 komputer server, misalnya
`192.168.1.10` (contoh saja). Jika tidak dapat diakses, periksa apakah
kedua perangkat berada di jaringan yang sama dan apakah Windows Firewall
mengizinkan koneksi yang diperlukan.

### Akses lintas jaringan / internet

Perintah LAN di atas **tidak otomatis membuat aplikasi dapat diakses
melalui internet**. Akses lintas jaringan memerlukan solusi hosting atau
jaringan privat/tunnel yang dikonfigurasi dengan benar. Sebelum membuka
akses publik, siapkan setidaknya autentikasi yang kuat, HTTPS,
pembatasan akses, pengamanan database, backup, dan pengelolaan data
pribadi. Jangan mengekspos port aplikasi langsung ke internet untuk
penggunaan dengan data balita.

## 8. Akun demonstrasi

Akun yang tercantum pada dokumentasi awal proyek:

  Peran       Username       Password
  ----------- -------------- ------------------
  Kader       `kader_demo`   `KaderDemo!2026`
  Orang tua   `ortu_demo`    `OrtuDemo!2026`

Akun tersebut hanya untuk demonstrasi. Ganti password sebelum aplikasi
digunakan oleh pengguna lain. Jika kredensial pada kode aplikasi sudah
berubah, gunakan kredensial yang saat ini dikonfigurasi di aplikasi.

## 9. Fitur prototipe yang tercatat

-   Login dengan peran kader dan orang tua.
-   Orang tua dapat mengirim satu laporan pertumbuhan per bulan untuk
    balita miliknya, berisi berat badan dan panjang/tinggi; lingkar
    kepala serta catatan bersifat opsional.
-   Data balita menyimpan nama orang tua/wali, hubungan, nomor
    HP/WhatsApp, dan alamat; orang tua dapat memperbaruinya.
-   Kader dapat mencatat pengukuran melalui menu pemantauan pertumbuhan.
-   Grafik BB/U menampilkan berat badan; panjang/tinggi badan tersimpan
    di riwayat pengukuran.
-   Chatbot RAG mencari konteks Buku KIA melalui FAISS dan Sentence
    Transformers, lalu meminta jawaban dari Qwen3 melalui Ollama.
-   Tombol sumber membuka gambar halaman PDF asli Buku KIA di pop-up
    (memerlukan PyMuPDF dan berkas PDF di folder `documents`).

Fitur yang benar-benar tersedia mengikuti versi kode aplikasi yang
sedang dijalankan.

## 10. Batasan dan keamanan

Catatan pada dokumentasi proyek sebelumnya menyebutkan:

-   Aplikasi masih berupa prototipe lokal dan belum dinyatakan siap
    untuk deployment publik.
-   Database SQLite belum dienkripsi.
-   HTTPS, reset password, audit log, backup otomatis, dan dokumentasi
    persetujuan wali belum tersedia pada versi yang didokumentasikan.
-   Grafik belum melakukan klasifikasi status gizi atau menghitung
    z-score WHO.

Karena aplikasi dapat memproses data anak, gunakan data simulasi saat
demonstrasi. Jangan memasukkan data balita nyata sebelum dasar
pemrosesan dan persetujuan yang sesuai, kontrol akses, keamanan
penyimpanan, pencadangan, serta prosedur penghapusan data disiapkan dan
diuji.

## 11. Pemecahan masalah

### `streamlit` tidak dikenali

Jalankan melalui Python:

``` cmd
python -m streamlit run source_code_clean\app.py
```

Jika modul Streamlit belum terpasang, aktifkan `.venv` lalu pasang
dependensi:

``` cmd
python -m pip install -r .\source_code_clean\requirements.txt
```

### `requirements.txt` tidak ditemukan

Pastikan CMD berada di folder proyek yang benar:

``` cmd
dir
```

Pindah ke folder yang berisi `requirements.txt`.

### `app.py` tidak ditemukan

Pastikan nama file dan lokasi entry point sesuai dengan struktur proyek.
Dokumentasi ini mengasumsikan file utama bernama `app.py`.

### Model tidak ditemukan oleh Ollama

Periksa:

``` cmd
ollama list
```

Unduh model yang tercatat pada dokumentasi:

``` cmd
ollama pull qwen3:1.7b
```

### Chatbot tidak terhubung ke Ollama

Pastikan aplikasi Ollama berjalan. Uji dari CMD:

``` cmd
ollama run qwen3:1.7b
```

Jika prompt model terbuka, ketik pertanyaan uji. Keluar dari sesi Ollama
dengan `/bye`. Periksa juga pesan error pada terminal Streamlit.

### Port 8501 sedang digunakan

Jalankan aplikasi pada port lain:

``` cmd
python -m streamlit run source_code_clean\app.py --server.port 8502
```

Lalu buka `http://localhost:8502`.

------------------------------------------------------------------------

## 12. Catatan pemeliharaan README

README ini disusun berdasarkan README awal yang tersedia dan langkah
menjalankan aplikasi yang telah dibahas. Nama entry point `app.py`, file
`requirements.txt`, model `qwen3:1.7b`, dan akun demonstrasi mengikuti
dokumentasi awal. Sebelum rilis, cocokkan kembali setiap informasi
dengan kode, konfigurasi, dan versi dependensi yang benar-benar ada di
repositori.
