# HARDWARE LEARN AI — starter project

Aplikasi pembelajaran web untuk materi Pengenalan Perangkat Keras Komputer kelas VII.

## Menjalankan aplikasi
1. Install Python 3.10 atau lebih baru.
2. Buka folder ini di VS Code.
3. Buat virtual environment (opsional tetapi disarankan):
   - Windows: `py -m venv .venv`
   - Windows: `.venv\\Scripts\\activate`
4. Install dependensi: `pip install -r requirements.txt`
5. Jalankan: `python app.py`
6. Buka `http://127.0.0.1:5000` di browser.

Database SQLite `hardware_learn.db` dibuat otomatis saat aplikasi dijalankan.

## Fitur yang sudah tersedia
- Registrasi, login, logout.
- Dashboard siswa.
- Materi perangkat input, proses, output, dan penyimpanan.
- Pretest dan posttest 10 soal.
- Penyimpanan nilai dan riwayat.
- Halaman hasil dan rekomendasi.

## Catatan penting tentang AI
Klasifikasi pada halaman hasil saat ini masih berupa **simulasi berbasis ambang nilai**, bukan model Machine Learning Tugas 4. Setelah model Tugas 4 tersedia, bagian fungsi prediksi pada route `/result` harus diganti dengan pemanggilan model yang sebenarnya. Jangan menyebut simulasi ini sebagai prediksi AI final.

## Catatan keamanan
Ini adalah starter untuk pengembangan tugas. Sebelum dipakai secara publik, ganti `app.secret_key`, matikan `debug=True`, gunakan HTTPS, dan tambah validasi serta perlindungan keamanan yang sesuai.
