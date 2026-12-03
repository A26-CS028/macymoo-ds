# macymoo-ds

Repo Data Science proyek macymoo (UMKM macyourmoo), Capstone Asah 2026, Tim A26-CS028.
Isinya analisis data pesanan dan pembuat dataset MooLabel.

## Isi repo

| Folder | Isi |
|---|---|
| `data/dummy/` | Pembuat data pesanan dummy (`generate_orders.py`) dan hasilnya |
| `data/raw/` | Invoice asli. Tidak di-commit (di-.gitignore), disimpan di Drive tim |
| `data/processed/` | Data olahan. Tidak di-commit jika berasal dari invoice asli |
| `notebooks/` | `01_wrangling` (11 invoice asli), `02_pertanyaan_bisnis` (omzet harian dan mingguan, Q1 omzet per menu, pembanding Rekap aplikasi), `03_cek_ketepatan` (Q2 sampai Q5, masing-masing dengan cek ketepatan) |
| `moolabel-dataset/` | Template, pembuat, validator, dan sampel cek ulang dataset MooLabel |
| `streamlit/` | Dasbor Rekap lokal (`app.py`): data dummy atau CSV unggahan dari database aplikasi. Fungsi baca dan periksa data di `rekap_data.py`, tesnya `test_rekap_data.py` |
| `reports/` | `temuan_rekomendasi.md` |
| `docs/` | Kamus data (`data_dictionary.md`), aturan dan keterbatasan data termasuk definisi omzet D01/D02 (`data_limitation_log.md`), pertanyaan bisnis, pemetaan kebutuhan data, kesepakatan label MooLabel, review ERD dan invoice, serta dokumentasi minggu 1 (docx dan PDF) |

## Dataset MooLabel

Seluruh catatan di dataset ini sintetis, buatan tim. Alurnya di `moolabel-dataset/`:

1. `templates.csv` berisi `template_id, split, labels, pattern`. Catatan tulisan anggota ada di `member_notes.csv` dan selalu masuk split test.
2. `generate.py` membuat parafrase dari template dengan random seed 42.
3. `validate.py` memeriksa kebocoran train/test, kecocokan label dan split tiap catatan dengan `templates.csv`, dan jumlah contoh positif per label.
4. `recheck_sample.py` mengambil 20 baris acak dari v2 untuk dicek ulang manual (`recheck_20_v2.csv`).
5. Hasil ada di `output/moolabel_v2.csv` (540 catatan, kolom `split`), dengan ekspor `moolabel_v2_train.csv` dan `moolabel_v2_test.csv`. File v1 tetap disimpan.

Versi baru dibuat sebagai file baru (`v2`, `v3`), jangan menimpa versi lama.
Dataset lalu disalin ke [macymoo-ai](https://github.com/A26-CS028/macymoo-ai), dan README AI mencatat versi serta commit asalnya.

Kamus data: `moolabel-dataset/data_dictionary.md`. Aturan label: `docs/moolabel_label_agreement.md`.

## Menjalankan

```bash
pip install -r requirements.txt
python3 data/dummy/generate_orders.py   # buat ulang data/dummy/*_dummy.csv (DATA DUMMY, seed 42)
jupyter notebook notebooks/01_wrangling.ipynb           # wrangling 11 invoice asli (butuh data/raw/ dari Drive tim)
jupyter notebook notebooks/02_pertanyaan_bisnis.ipynb   # omzet harian, mingguan, dan per menu (Q1)
jupyter notebook notebooks/03_cek_ketepatan.ipynb       # pertanyaan bisnis Q2-Q5 dan cek ketepatan
streamlit run streamlit/app.py          # dasbor Rekap lokal (data dummy atau CSV unggahan)
python3 streamlit/test_rekap_data.py    # tes baca dan periksa data dasbor
python3 moolabel-dataset/validate.py    # periksa moolabel_v2.csv
```

## Dasbor

Hasil analisis DS dipakai di dua tempat.

### Di aplikasi web (terintegrasi bersama Full-Stack)

Lima pertanyaan bisnis di `docs/business_questions.md` tampil sebagai panel **DS Q1 sampai DS Q5**
di dasbor admin macymoo-web, menu **Rekap Keuangan** (`/dapur/rekap`), dengan data pesanan asli
dari database aplikasi dan filter rentang tanggal kirim:

| Panel | Isi |
|---|---|
| DS Q1 | Omzet per menu (Rp dan %), item tanpa menu sebagai "Lainnya" |
| DS Q2 | Rata-rata porsi per hari kirim (Senin sampai Minggu), hari terpadat, tanggal puncak |
| DS Q3 | Pesanan diundur, dibatalkan, dan lewat batas bayar, dengan alasan teratas |
| DS Q4 | Tagihan terkirim yang belum dibayar, dikelompokkan menurut umur tagihan |
| DS Q5 | Opsi kustom yang paling sering diminta dan sebaran tingkat pedas |

Rumusnya sama dengan notebook 02 (Q1) dan 03 (Q2 sampai Q5), termasuk aturan D01 sampai D05.
Angkanya dihitung backend lewat `GET /api/v1/admin/recap/insights` (macymoo-fs PR #111,
`backend/src/services/insights.js`). Saat dibuat, endpoint itu dijalankan dengan data dummy repo ini di
PostgreSQL lokal, dan hasilnya sama dengan output notebook (omzet Rp27.973.000, 863 porsi, 27 dari 180
pesanan dibatalkan, tagihan terbuka Rp2.052.000). Satu-satunya beda adalah pembulatan rata-rata Kamis:
183 porsi / 12 hari = 15,25 tampil 15,3 di web dan 15,2 di pandas.

### Streamlit (lokal)

`streamlit/app.py` menampilkan omzet harian atau mingguan, jumlah pesanan, ongkir, dan pesanan batal,
dengan filter tanggal kirim dan unduh CSV. Dasbor ini hanya dijalankan di komputer anggota tim dan tidak
di-deploy. Sumber datanya dipilih di sidebar:

- **Data dummy (bawaan):** `data/dummy/*_dummy.csv`.
- **Unggah CSV:** empat file `orders.csv`, `deliveries.csv`, `order_items.csv`, dan
  `order_item_options.csv`. Nama file harus sama dengan nama tabel (akhiran `_dummy` juga diterima).
  Dasbor hanya membaca kolom yang dibutuhkan; kolom lain, termasuk nama, HP, alamat, dan token, dibuang
  saat dibaca. Sebelum dipakai, data dicek: kolom wajib, angka tidak negatif, format tanggal, status
  pesanan yang dikenal, dan relasi antartabel. Kalau ada yang salah, dasbor menampilkan daftar masalahnya
  dan tidak menghitung apa pun. File maksimal 20 MB per tabel dan hanya diproses di memori, tidak disimpan.

Ekspor dari database aplikasi (hanya kolom yang dipakai, tanpa data pribadi):

```bash
psql "$DATABASE_URL" -c "\copy (SELECT id, status FROM orders) TO 'orders.csv' CSV HEADER"
psql "$DATABASE_URL" -c "\copy (SELECT id, order_id, delivery_date, shipping_fee FROM deliveries) TO 'deliveries.csv' CSV HEADER"
psql "$DATABASE_URL" -c "\copy (SELECT id, order_id, delivery_id, qty, unit_price FROM order_items) TO 'order_items.csv' CSV HEADER"
psql "$DATABASE_URL" -c "\copy (SELECT order_item_id, extra_price FROM order_item_options) TO 'order_item_options.csv' CSV HEADER"
```

File hasil ekspor berisi data usaha asli: jangan di-commit, simpan di Drive tim seperti `data/raw/`.

## Temuan utama

Ringkasan dari `reports/temuan_rekomendasi.md` (1 Des 2026). Angka di bawah berasal dari data dummy, jadi hanya membuktikan rumus, bukan kondisi usaha.

- 11 invoice asli belum cukup untuk lima pertanyaan bisnis: 10 dari satu pelanggan tetap dan hanya berisi Wraphoria, tanpa tanggal kirim dan status bayar.
- Rumus kelima pertanyaan lolos cek ketepatan di data dummy. Omzet Rp27.973.000, Mackster terbesar (29,6%), Wraphoria terbanyak terjual. Menu teratas per minggu berganti-ganti: Wraphoria 5 minggu, Mackster 4, Nutrimac 3.
- Join tanpa agregasi tabel anak membuat omzet 64% lebih besar.
- Rumus "lewat batas bayar" di data dictionary bagian 18 sudah disamakan dengan aplikasi pada v1.5 dengan menambahkan `status = 'menunggu_pembayaran'` dan menghapus syarat `pembayaran bersih = 0`.
- Berikutnya: jalankan ulang notebook 02 dan 03 dengan data aplikasi setelah pesanan asli masuk. Per 1 Des production baru berisi pesanan uji (L09 di `docs/data_limitation_log.md`).

## Repo terkait

- [macymoo-fs](https://github.com/A26-CS028/macymoo-fs): kontrak API ada di `docs/openapi.yaml`
- [macymoo-ai](https://github.com/A26-CS028/macymoo-ai)

## Aturan kerja

- `main` dilindungi: kerja di branch `feat/...`, `fix/...`, `docs/...`.
- Pull request harus di-review rekan satu path sebelum merge.
- Repo tidak menyimpan nama, nomor HP, alamat, atau invoice asli.
