# FUN GAME – Rental PS3 & Warung (Django)

## Menjalankan di VS Code (Windows)
Buka terminal pada folder yang berisi `manage.py`, lalu:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py manage.py makemigrations usaha
py manage.py migrate
py manage.py isi_tarif
py manage.py createsuperuser
py manage.py runserver
```

Buka http://127.0.0.1:8000/ . Admin Django ada di `/admin/` dan tautannya tampil sebagai **Login Admin** untuk pengguna staff/superuser.

## Perubahan tampilan
- Tema latar oranye hangat.
- Navigasi atas memakai tombol berbingkai.
- Tombol riwayat dan kelola barang/harga tidak ditampilkan pada dashboard.
- Angka rupiah ditampilkan dengan pemisah ribuan titik.
- Dashboard memiliki grafik pendapatan 7 hari dan 6 bulan terakhir.
- Halaman `/laporan/` menampilkan ringkasan keuangan harian dan bulanan (khusus admin).

Grafik memakai Chart.js dari CDN sehingga perlu koneksi internet saat halaman dashboard dibuka.

Catatan: angka selisih pada laporan merupakan pendapatan dikurangi pembelian stok pada periode yang sama, belum laba akuntansi final karena belum menghitung HPP barang terjual dan biaya operasional lain.
