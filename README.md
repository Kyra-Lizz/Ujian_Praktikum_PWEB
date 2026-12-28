# Personal Finance (Flask + MySQL)

## Cara menjalankan (Windows)
1. Ekstrak ZIP ke `C:\Projects`, sehingga ada folder `C:\Projects\personal_finance`.
2. Buka XAMPP, klik Start pada Apache dan MySQL.
3. Buka http://localhost/phpmyadmin, pilih tab Import, pilih `database.sql`, klik Import/Go.
4. Buka folder di VS Code, lalu Terminal > New Terminal, ketik satu per satu:

       python -m venv .venv
       .venv\Scripts\python -m pip install -r requirements.txt
       .venv\Scripts\python app.py

5. Buka http://127.0.0.1:5000. Hentikan server dengan Ctrl+C.

## Struktur
- app.py: semua halaman, CRUD, dan perhitungan
- config.py: pengaturan database
- database.sql: tabel dan kategori awal
- templates/: halaman HTML
- static/: CSS dan JavaScript

## Fitur
Dashboard dan grafik, CRUD transaksi dan kategori, pencarian, filter, laporan per tanggal.

Catatan: debug=True hanya untuk belajar di komputer sendiri. Grafik dan font butuh internet.
