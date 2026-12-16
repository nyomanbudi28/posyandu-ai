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
-   Plotly: visualisasi grafik.

## 2. Struktur folder penting

``` text
POSYANDU_AI_Colab/
├── embeddings/
│   ├── kia_embeddings.npy
│   └── kia_metadata.json
├── vector_database/
│   └── kia_faiss.index
└── source_code_clean/
    ├── app.py
    ├── database.py
    ├── requirements.txt
    ├── data/
    │   └── posyandu.db
    └── modules/
        ├── balita.py
        ├── chatbot.py
        └── growth.py
```

Pertahankan struktur folder tersebut. `source_code_clean` harus tetap
berada di dalam folder utama proyek karena aplikasi mencari folder
`embeddings` dan `vector_database` berdasarkan lokasi proyek.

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
py -m pip install streamlit plotly requests faiss-cpu sentence-transformers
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

Aplikasi dirancang membedakan peran kader dan orang tua. Gunakan akun
yang disediakan pengelola/demo proyek. Jika memerlukan akun tambahan
atau lupa kredensial, hubungi anggota tim yang mengelola database.
Jangan mengubah database secara manual tanpa koordinasi.

### Data balita

Gunakan menu data balita untuk melihat atau mengelola data sesuai hak
akses akun. Data nyata hanya boleh dimasukkan setelah memperoleh izin
orang tua/wali.

### Pemantauan pertumbuhan

Gunakan menu pemantauan pertumbuhan untuk melihat data dan visualisasi
yang tersedia. Hasil aplikasi merupakan alat bantu pencatatan dan
edukasi, bukan pengganti penilaian tenaga kesehatan.

### Chatbot edukasi Buku KIA

1.  Buka menu chatbot.
2.  Ketik pertanyaan seputar informasi ibu dan anak.
3.  Tunggu chatbot mencari bagian dokumen yang relevan dan menyusun
    jawaban.
4.  Periksa halaman sumber yang disebutkan, jika tersedia.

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

  ----------------------------------------------------------------------------------------
  Pesan/kondisi                               Langkah pemeriksaan
  ------------------------------------------- --------------------------------------------
  `No module named 'streamlit'`               `py -m pip install streamlit` atau instal
                                              `requirements.txt`.

  `No module named 'plotly'`                  `py -m pip install plotly`.

  `No module named 'faiss'`                   `py -m pip install faiss-cpu`.

  `No module named 'sentence_transformers'`   `py -m pip install sentence-transformers`.

  Ollama tidak dapat dihubungi                Pastikan Ollama berjalan dan periksa
                                              `ollama list`.

  Index FAISS atau metadata tidak ditemukan   Periksa `vector_database\kia_faiss.index`
                                              dan `embeddings\kia_metadata.json` pada
                                              folder utama proyek.

  Aplikasi tidak terbuka                      Periksa pesan error di CMD dan pastikan
                                              server Streamlit masih berjalan.
  ----------------------------------------------------------------------------------------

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
