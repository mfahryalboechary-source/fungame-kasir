# FUN GAME — Rental PS3 & Warung

Aplikasi kasir berbasis Django untuk rental PS3 dan penjualan produk warung. Proyek ini dapat dijalankan lokal dan disiapkan untuk deployment ke Vercel.

## Struktur yang harus diunggah ke GitHub

Jadikan folder `fun_game_django` sebagai root repository GitHub sekaligus **Root Directory** di Vercel. Folder ini adalah folder yang berisi `manage.py` dan `requirements.txt`. Vercel mendeteksi proyek Django secara otomatis; file konfigurasi routing Vercel khusus tidak diperlukan.

## Menjalankan secara lokal (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py isi_tarif
python manage.py createsuperuser
python manage.py runserver
```

Buka `http://127.0.0.1:8000/`. Halaman admin tersedia di `http://127.0.0.1:8000/admin/`.

## Deploy ke Vercel

**Penting:** Vercel menggunakan filesystem sementara. Jangan gunakan SQLite untuk data transaksi produksi. Hubungkan PostgreSQL (misalnya Neon atau Supabase) dan simpan connection string-nya sebagai `DATABASE_URL`.

1. Buat database PostgreSQL dan salin connection string PostgreSQL lengkap.
2. Push isi folder `fun_game_django` ke repository GitHub.
3. Import repository tersebut ke Vercel.
4. Di Vercel → Project → Settings → General, set **Root Directory** ke folder yang berisi `manage.py` (jika repository langsung berisi `manage.py`, gunakan `.`).
5. Sebelum deployment pertama, di Settings → Environment Variables, tambahkan:
   - `SECRET_KEY`: string acak yang panjang dan rahasia.
   - `DATABASE_URL`: connection string PostgreSQL dari penyedia database.
   - `DEBUG`: `False`.
   - `ALLOWED_HOSTS`: `.vercel.app` (tambahkan domain sendiri jika ada).
6. Deploy. Vercel mendeteksi Django, menjalankan `collectstatic`, dan menyajikan aset statis melalui CDN. WhiteNoise tetap tersedia sebagai middleware aplikasi.

### Siapkan tabel dan akun admin database produksi

Jalankan dari terminal lokal dengan environment `DATABASE_URL` dan `SECRET_KEY` yang sama seperti Vercel:

```powershell
$env:DATABASE_URL="postgresql://..."
$env:SECRET_KEY="isi-dengan-secret-yang-sama"
python manage.py migrate
python manage.py isi_tarif
python manage.py createsuperuser
```

Jangan menambahkan file `.env`, `db.sqlite3`, password, atau secret ke GitHub. Database SQLite awal sengaja tidak disertakan karena berisi data lokal dan akun pengguna. Setelah deploy pertama, buat akun admin baru melalui `createsuperuser`.

## Pemeriksaan sebelum push

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py collectstatic --noinput
```

## Fitur

- Login kasir dan admin.
- Input transaksi multi-item dengan hitung total otomatis.
- Pengurangan stok produk secara transaksional.
- Riwayat transaksi dan laporan pendapatan.
- Pengelolaan tarif, produk, dan pembelian melalui Django Admin.
