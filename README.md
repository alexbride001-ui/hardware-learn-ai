# HARDWARE LEARN AI

**Prototipe Sistem Pembelajaran Adaptif Berbasis Kecerdasan Buatan pada Materi Pengenalan Perangkat Keras Komputer untuk Siswa SMP Kelas VII.**

HARDWARE LEARN AI merupakan aplikasi pembelajaran berbasis web yang dirancang untuk membantu siswa memahami materi pengenalan perangkat keras komputer melalui pembelajaran adaptif dengan dukungan model Machine Learning.

## Fitur Aplikasi

- Registrasi, login, dan logout pengguna.
- Dashboard pembelajaran.
- Materi perangkat input, proses, output, dan penyimpanan.
- Pretest dan posttest yang masing-masing terdiri dari 10 soal.
- Penyimpanan nilai dan riwayat pengerjaan.
- Prediksi tingkat pemahaman belajar menggunakan model Machine Learning.
- Rekomendasi pembelajaran berdasarkan hasil prediksi.

## Teknologi yang Digunakan

- Python
- Flask
- HTML, CSS, dan JavaScript
- SQLite
- Scikit-learn
- Random Forest Classifier

## Cara Menjalankan Aplikasi

**1. Persiapkan perangkat**

Pastikan Python sudah terinstal di komputer.

**2. Unduh repository**

Klik tombol `Code` pada repository GitHub, kemudian pilih `Download ZIP`. Ekstrak file ZIP ke komputer.

**3. Buka folder proyek**

Buka folder proyek menggunakan Visual Studio Code atau Command Prompt.

**4. Instal dependensi**

Jalankan perintah:

```bash
py -m pip install -r requirements.txt
```

**5. Jalankan aplikasi**

```bash
py app.py
```

**6. Buka aplikasi**

Akses alamat berikut melalui browser:

```text
http://127.0.0.1:5000
```

## Model Machine Learning

Aplikasi menggunakan algoritma **Random Forest Classifier** untuk mengklasifikasikan tingkat pemahaman belajar siswa ke dalam tiga kategori:

- Rendah
- Sedang
- Tinggi

Model menggunakan beberapa fitur, yaitu nilai pretest, nilai latihan, waktu belajar, jumlah percobaan kuis, dan tingkat penyelesaian materi.

Dataset yang digunakan pada tahap pengembangan merupakan **dataset simulasi sebanyak 300 data**, bukan data hasil pengumpulan siswa secara langsung.

Berdasarkan pengujian pada data simulasi yang dipisahkan dari data pelatihan, model memperoleh akurasi sebesar **75%**. Nilai tersebut merupakan hasil evaluasi pada dataset simulasi dan belum dapat dianggap sebagai tingkat akurasi pada siswa sebenarnya.

## Mekanisme Pembelajaran Adaptif

Hasil prediksi digunakan untuk memberikan rekomendasi pembelajaran:

- **Rendah:** siswa diarahkan untuk mempelajari kembali materi dasar.
- **Sedang:** siswa diberikan latihan tambahan untuk memperkuat pemahaman.
- **Tinggi:** siswa diarahkan untuk mempelajari materi lanjutan dan tantangan tambahan.

## Struktur Utama Proyek

- `app.py` — kode utama aplikasi Flask.
- `requirements.txt` — daftar dependensi Python.
- `dataset_simulasi_hardware_learn_ai.csv` — dataset simulasi.
- `train_model_hardware_learn_ai.py` — script pelatihan model.
- `model_hardware_learn_ai.pkl` — model Machine Learning yang telah dilatih.
- `templates/` — file tampilan HTML.
- `static/` — file CSS, JavaScript, dan aset aplikasi.

## Catatan

Aplikasi ini dikembangkan sebagai prototipe untuk keperluan proyek akhir perkuliahan. Model Machine Learning masih menggunakan dataset simulasi sehingga perlu pengujian lebih lanjut menggunakan data pembelajaran nyata sebelum diterapkan secara luas.

## Repository

Source code proyek tersedia di:

https://github.com/alexbride001-ui/hardware-learn-ai
