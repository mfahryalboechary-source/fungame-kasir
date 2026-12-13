# FUN GAME — Rental PS3 & Warung (Django)

Versi perbaikan untuk dijalankan lokal melalui VS Code di Windows.

## 1. Persiapan
- Install Python 3.10 atau lebih baru.
- Ekstrak folder `fungame-kasir`.
- Buka folder `fun_game_django` di VS Code (folder yang berisi `manage.py`).

## 2. Instalasi (Windows PowerShell)
Jalankan perintah berikut satu per satu di terminal VS Code:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py isi_tarif
python manage.py createsuperuser
python manage.py runserver
```

Jika PowerShell menolak aktivasi environment, jalankan sementara:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Buka aplikasi: http://127.0.0.1:8000/

Halaman admin: http://127.0.0.1:8000/admin/
Masuk menggunakan username dan password superuser yang dibuat pada langkah `createsuperuser`.

## 3. Perbaikan yang dilakukan
- Memperbaiki konfigurasi `ALLOWED_HOSTS` agar bisa diatur melalui environment variable.
- Menambahkan folder `templates` global ke konfigurasi Django.
- Merapikan panel admin: pencarian, filter, pengurutan, format rupiah, dan label panel FUN GAME.
- Memperbaiki alur input pembelian dari admin agar pengguna yang sedang login otomatis tercatat sebagai pembuat pembelian.
- Membatasi perubahan transaksi dari admin agar rincian transaksi dan stok tetap dikelola melalui halaman kasir.
- Memperbaiki `TransaksiForm` yang sebelumnya merujuk field yang tidak ada pada model `Transaksi`.
- Database SQLite bawaan tetap disertakan agar data proyek awal tidak hilang.

## 4. Catatan penting
- Jangan menghapus `db.sqlite3` jika ingin mempertahankan data lokal yang sudah ada.
- Jika ini pertama kali dijalankan, `migrate` akan menyiapkan tabel database.
- Jika akun admin belum ada, jalankan `python manage.py createsuperuser`.
- Untuk memberi akses admin kepada akun yang sudah ada, buka Django Admin → Users → pilih pengguna → aktifkan **Staff status**. Untuk akses penuh, aktifkan juga **Superuser status**.
- Jalankan `python manage.py check` untuk pemeriksaan konfigurasi setelah dependency terpasang.
- Koneksi internet diperlukan untuk grafik dashboard yang memakai Chart.js dari CDN.

## 5. Menjalankan lagi setelah instalasi
```powershell
.venv\Scripts\Activate.ps1
python manage.py runserver
```


## Perbaikan tampilan Admin di Vercel

Django Admin membutuhkan file CSS dan JavaScript statis. Proyek ini memakai WhiteNoise untuk menyajikan file statis dan menjalankan `collectstatic` saat proses build Vercel.

**Pengaturan Vercel:**
1. Buka Project Settings → General → Root Directory. Pilih folder `fun_game_django` (folder yang berisi `manage.py` dan `vercel.json`).
2. Pastikan Install Command menggunakan `pip install -r requirements.txt` atau biarkan otomatis.
3. Redeploy dari Deployments → Redeploy setelah perubahan ini diunggah ke GitHub.
4. Setelah deploy selesai, buka `/admin/` dan tekan Ctrl+F5.

Jangan mengubah Root Directory menjadi folder `usaha` atau folder `config`.
