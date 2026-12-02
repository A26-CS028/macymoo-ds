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
| `streamlit/` | Dasbor lokal, tidak di-deploy |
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
jupyter notebook notebooks/02_pertanyaan_bisnis.ipynb   # omzet harian, mingguan, dan per menu (Q1)
streamlit run streamlit/app.py          # prototipe Rekap, lokal saja
python3 moolabel-dataset/validate.py    # periksa moolabel_v2.csv
```

## Temuan utama

Ringkasan dari `reports/temuan_rekomendasi.md` (1 Des 2026). Angka di bawah berasal dari data dummy, jadi hanya membuktikan rumus, bukan kondisi usaha.

- 11 invoice asli belum cukup untuk lima pertanyaan bisnis: 10 dari satu pelanggan tetap dan hanya berisi Wraphoria, tanpa tanggal kirim dan status bayar.
- Rumus kelima pertanyaan lolos cek ketepatan di data dummy. Omzet Rp27.973.000, Mackster terbesar (29,6%), Wraphoria terbanyak terjual. Menu teratas per minggu berganti-ganti: Wraphoria 5 minggu, Mackster 4, Nutrimac 3.
- Join tanpa agregasi tabel anak membuat omzet 64% lebih besar.
- Rumus "lewat batas bayar" di data dictionary bagian 18 perlu ditambah `status = 'menunggu_pembayaran'` agar sama dengan aplikasi.
- Berikutnya: jalankan ulang notebook 02 dan 03 dengan data aplikasi setelah pesanan asli masuk. Per 1 Des production baru berisi pesanan uji (L09 di `docs/data_limitation_log.md`).

## Repo terkait

- [macymoo-fs](https://github.com/A26-CS028/macymoo-fs): kontrak API ada di `docs/openapi.yaml`
- [macymoo-ai](https://github.com/A26-CS028/macymoo-ai)

## Aturan kerja

- `main` dilindungi: kerja di branch `feat/...`, `fix/...`, `docs/...`.
- Pull request harus di-review rekan satu path sebelum merge.
- Repo tidak menyimpan nama, nomor HP, alamat, atau invoice asli.
