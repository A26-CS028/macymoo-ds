# macymoo-ds

Repo Data Science proyek macymoo (UMKM macyourmoo), Capstone Asah 2026, Tim A26-CS028.
Isinya analisis data pesanan serta pembuat dataset MooLabel dan dataset sentimen ulasan.

## Isi repo

| Folder | Isi |
|---|---|
| `data/dummy/` | Pembuat data pesanan dummy (`generate_orders.py`) dan hasilnya |
| `data/raw/` | Data mentah: invoice asli dan `prdect-id.csv` (ulasan publik). Tidak di-commit (di-.gitignore); invoice asli disimpan di Drive tim |
| `data/processed/` | Data olahan. Tidak di-commit jika berasal dari invoice asli |
| `notebooks/` | `01_wrangling` (11 invoice asli), `02_pertanyaan_bisnis` (omzet harian dan mingguan, Q1 omzet per menu, pembanding Rekap aplikasi), `03_cek_ketepatan` (Q2 sampai Q5, masing-masing dengan cek ketepatan) |
| `moolabel-dataset/` | Template, pembuat, validator, dan sampel cek ulang dataset MooLabel |
| `sentimen-dataset/` | Penyiapan (`prepare.py`) dan validator dataset sentimen ulasan: data publik PRDECT-ID ditambah ulasan makanan sintetis (`sintetis_makanan.py`) |
| `streamlit/` | Dasbor Rekap lokal (`app.py`): data dummy atau CSV unggahan dari database aplikasi. Fungsi baca dan periksa data di `rekap_data.py`, tesnya `test_rekap_data.py` |
| `reports/` | `temuan_rekomendasi.md`, dan template Excel Rekap Penjualan Mingguan bergaya macyourmoo di `template_rekap/` (tabel kosong; dibuat ulang dengan `buat_template.py`). Unduhan Rekap di dasbor web sudah bertampilan sama; template dipakai untuk menggabungkan beberapa unduhan |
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

Dataset klasifikasi intent MooBot (data sintetis dari template) dibuat tim Gen AI langsung di macymoo-ai (`training/buat_data_intent.py`, `data/intent/`), bukan di repo ini.

## Dataset sentimen ulasan

Model sentimen ulasan (model tambahan tim Gen AI, tampil di halaman Moderasi Ulasan) dilatih dengan data publik karena aplikasi belum punya ulasan asli (L09, L10).

| Hal | Isi |
|---|---|
| Sumber | PRDECT-ID: Sutoyo, R. dkk. (2022). *PRDECT-ID: Indonesian Product Reviews Dataset for Emotions Classification Tasks*. Mendeley Data, V1. https://doi.org/10.17632/574v66hf2v.1 |
| Artikel | Data in Brief 44 (2022) 108554, https://doi.org/10.1016/j.dib.2022.108554 |
| Lisensi | CC BY 4.0 (tertera di halaman Mendeley). Artikel menyebut data dibuka "for academic and research purposes"; proyek ini capstone akademik |
| Isi asli | 5.400 ulasan produk Tokopedia dari 29 kategori (200 di antaranya Food and Drink), 2.579 positif dan 2.821 negatif, dilabeli tiga anotator |
| File mentah | `PRDECT-ID Dataset.csv`, 1.262.177 byte, sha256 `1dfdde6b...fd92bde` (dicek `prepare.py`). Tidak di-commit; simpan di `data/raw/prdect-id.csv` |
| Data pribadi | Menurut penulis data sudah dianonimkan: tidak ada nama pengguna, dan nama toko serta link produk tidak dibagikan. `validate.py` memeriksa ulang dan menemukan 0 nomor HP, email, @mention, dan URL |

`sentimen-dataset/prepare.py` mengubah data asli seperti berikut (dicatat sesuai syarat atribusi CC BY 4.0):

1. Hanya kolom `Customer Review`, `Sentiment`, dan `Category` yang dipakai. Nama produk, lokasi toko, harga, rating, dan jumlah terjual dibuang.
2. Label `Positive` dan `Negative` menjadi `positif` dan `negatif`.
3. 112 ulasan kembar dibuang (semuanya berlabel sama), sisa 5.288 ulasan.
4. Dibagi train/test 80/20, bertingkat per kombinasi label dan kategori (seed 42): train 4.226 (2.031 positif, 2.195 negatif), test 1.062 (511 positif, 551 negatif). Food and Drink: 157 train, 39 test.

### Tambahan ulasan makanan sintetis

Model yang hanya dilatih dengan PRDECT-ID salah membaca dua kalimat uji coba khas makanan pesan-antar: "Pengiriman telat sejam lebih, udah dingin pas sampe" terbaca positif, dan "Ga nyesel beli nutrimac, sampe rumah masih anget" terbaca negatif. Ulasan produk e-commerce jarang berisi keluhan makanan seperti itu atau negasi seperti "ga nyesel". Karena itu `sintetis_makanan.py` menambah 500 ulasan makanan sintetis buatan tim (8,6% dari total), ditandai `source = sintetis` dan `category = Makanan (sintetis)`.

Kata sentimen diambil dari bank frasa per kelas. Template hanya mengatur susunan kalimat dan dipakai di kedua kelas, sehingga model tidak bisa menebak kelas dari susunan kalimatnya. Train berisi 400 ulasan (200 per kelas, 10 template). Test berisi 100 ulasan (50 per kelas) dari 5 template lain, dengan susunan kalimat dan frasa yang tidak ada di train, termasuk negasi seperti "ga kecewa" dan "nggak rugi". README macymoo-ai melaporkan skor test data publik dan skor uji sintetis secara terpisah. Dua kalimat uji coba di atas tidak ada di dataset.

**Tambahan v2 (5 Des 2026).** Saat demo ke advisor, ulasan "gokil rasanya" terbaca negatif. `buat_tambahan()` menambah 280 ulasan sintetis ke train saja: pujian berbentuk negasi dan slang ("tidak mengecewakan", "enak parah", "gokil"), beserta keluhan dengan slang yang sama ("gokil lamanya") supaya slang tidak otomatis dianggap pujian. Data uji sama persis dengan v1. Total sintetis menjadi 780 (12,9%).

Hasilnya `sentimen-dataset/output/sentimen_v2.csv` (kolom `review_id, text, label, category, source, split`; total 6.068 ulasan), yang disalin ke `data/sentimen/` di [macymoo-ai](https://github.com/A26-CS028/macymoo-ai). `sentimen_v1.csv` tetap disimpan.

Keterbatasan: data publiknya ulasan produk e-commerce umum, dan ulasan makanannya buatan tim, jadi skor uji sintetis mengukur pola yang dibuat tim sendiri. Model hanya mengenal dua kelas, sehingga ulasan campuran atau netral tetap dipaksa menjadi positif atau negatif.

## Menjalankan

```bash
pip install -r requirements.txt
python3 data/dummy/generate_orders.py   # buat ulang data/dummy/*_dummy.csv (DATA DUMMY, seed 42)
jupyter notebook notebooks/01_wrangling.ipynb           # wrangling 11 invoice asli (butuh data/raw/ dari Drive tim)
jupyter notebook notebooks/02_pertanyaan_bisnis.ipynb   # omzet harian, mingguan, dan per menu (Q1)
jupyter notebook notebooks/03_cek_ketepatan.ipynb       # pertanyaan bisnis Q2-Q5 dan cek ketepatan
streamlit run streamlit/app.py          # dasbor Rekap lokal (data dummy atau CSV unggahan)
python3 streamlit/test_rekap_data.py    # tes baca dan periksa data dasbor
python3 reports/template_rekap/buat_template.py   # buat ulang template Excel Rekap Mingguan
python3 moolabel-dataset/validate.py    # periksa moolabel_v2.csv
python3 sentimen-dataset/prepare.py     # dari data/raw/prdect-id.csv (unduh dulu, lihat Dataset sentimen ulasan)
python3 sentimen-dataset/validate.py    # periksa sentimen_v2.csv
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
di-deploy dan hanya bisa dibuka dari komputer itu (`localhost`). Sumber datanya dipilih di sidebar:

- **Data dummy (bawaan):** `data/dummy/*_dummy.csv`.
- **Unggah CSV:** empat file `orders.csv`, `deliveries.csv`, `order_items.csv`, dan
  `order_item_options.csv`. Nama file harus sama dengan nama tabel (akhiran `_dummy` juga diterima).
  Dasbor hanya membaca kolom yang dibutuhkan; kolom lain, termasuk nama, HP, alamat, dan token, dibuang
  saat dibaca. Sebelum dipakai, data dicek: kolom wajib, angka tidak negatif, format tanggal, status
  pesanan yang dikenal, dan relasi antartabel. Kalau ada yang salah, dasbor menampilkan daftar masalahnya
  dan tidak menghitung apa pun. File maksimal 20 MB per tabel (juga diatur di `.streamlit/config.toml`). Data hanya diproses di memori, tidak ditulis ke disk; hasil bacaan terakhir ditahan di memori paling lama 10 menit untuk mempercepat tampilan.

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

- [macymoo-fs](https://github.com/A26-CS028/macymoo-fs): kontrak API ada di `docs/openapi.yaml`, bisa dibaca dan dicoba lewat Swagger UI di https://macymoo-api.vercel.app/api-docs
- [macymoo-ai](https://github.com/A26-CS028/macymoo-ai)

## Aturan kerja

- `main` dilindungi: kerja di branch `feat/...`, `fix/...`, `docs/...`.
- Pull request harus di-review rekan satu path sebelum merge.
- Repo tidak menyimpan nama, nomor HP, alamat, atau invoice asli.
