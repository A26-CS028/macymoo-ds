# Temuan dan Rekomendasi macyMOO

**Status:** 1 Desember 2026, sudah disetujui DS 1 dan DS 2.
**Sumber:** 11 invoice asli Agustus–Oktober 2026 (`docs/invoice_review_notes.md`) dan data dummy `data/dummy/*_dummy.csv` (seed 42, dipotong 15 Nov 2026 20.00 WIB) lewat `notebooks/02_pertanyaan_bisnis.ipynb` dan `notebooks/03_cek_ketepatan.ipynb`.
**Aturan hitung:** data dictionary bagian 18 dan `docs/data_limitation_log.md` (D01–D05).

> **Angka dari data dummy hanya membuktikan alur dan rumus, bukan kondisi usaha macyMOO.**
> Peluang di `generate_orders.py` (misalnya 10% jadwal ulang) menentukan hasilnya. Jawaban sebenarnya menunggu data aplikasi.

## Ringkasan

1. 11 invoice asli belum cukup untuk menjawab lima pertanyaan bisnis: 10 invoice dari satu pelanggan tetap dan hanya berisi Wraphoria, tanpa tanggal kirim dan tanpa status bayar.
2. Rumus kelima pertanyaan sudah berjalan di data dummy dan lolos semua cek ketepatan (`assert` di notebook 02 dan 03).
3. Menggabungkan tabel item, opsi, dan pengiriman tanpa agregasi dulu membuat omzet terhitung 64% lebih besar. Rekap di aplikasi dan analisis wajib mengagregasi tabel anak dulu.
4. Rumus awal "lewat batas bayar" di data dictionary v1.4 sempat menandai pesanan yang sudah dibatalkan; pada v1.5 sudah disamakan dengan aplikasi (`isOverdue` di macymoo-fs) dengan menambahkan `status = 'menunggu_pembayaran'` dan menghapus syarat `pembayaran bersih = 0`.
5. Langkah terpenting berikutnya: jalankan ulang notebook dengan data aplikasi setelah pesanan nyata mulai masuk.

## Temuan dari 11 invoice asli

| Temuan | Akibat untuk analisis |
|---|---|
| 10 dari 11 invoice untuk satu kafe pelanggan tetap, isinya Wraphoria 5 atau 10 pcs | Ranking menu (Q1) belum bermakna |
| Hanya 1 invoice yang mencatat tanggal kirim; tanggal kirim pertamanya lebih awal dari tanggal invoice | Tanggal masak (Q2) tidak bisa dihitung; minggu memakai tanggal invoice (A01) |
| Hanya 1 invoice yang mencatat status bayar | Q3 dan Q4 (batas bayar, tagihan terbuka) tidak bisa dijawab |
| Tidak ada catatan kustom dan tidak ada field diskon | Q5 tidak bisa dijawab dari invoice |
| 5 invoice merekap 2 pengiriman (3 tertulis per baris, 2 tersirat dari ongkir Rp40.000) | Skema aplikasi benar memisahkan `deliveries` per tanggal kirim |
| Ada bundling, bonus Rp0, item "Nutrimac Small", dan produk kolaborasi minuman | Aplikasi perlu `item_type` selain `menu` (sudah ada: bundling, bonus, item_bebas, kolaborasi) |
| Aritmetika 11 invoice cocok: subtotal Rp2.561.000 + ongkir Rp300.000 = Rp2.861.000 | Angka kontrol pembacaan, bukan omzet |

## Temuan dari data dummy

Data: 180 pesanan, 199 pengiriman, 413 item, 663 opsi. Yang dihitung omzet dan porsi hanya pesanan `diproses` dan `selesai` (150 pesanan, 168 pengiriman).

### Q1. Menu penyumbang omzet terbesar per minggu

Omzet = `qty × (unit_price + Σ extra_price opsi)`, tanpa ongkir dan diskon. Item selain `menu` dikelompokkan "Lainnya".

| Menu | Omzet | Share | Qty |
|---|---:|---:|---:|
| Mackster | Rp8.288.000 | 29,6% | 232 |
| Wraphoria | Rp7.396.000 | 26,4% | 261 |
| Nutrimac | Rp7.214.000 | 25,8% | 189 |
| Mac Bites | Rp3.440.000 | 12,3% | 130 |
| Lainnya | Rp1.635.000 | 5,8% | 78 |
| **Total** | **Rp27.973.000** | | |

Dari 12 minggu, menu teratas berganti-ganti: Wraphoria 5 minggu, Mackster 4, Nutrimac 3. Wraphoria paling banyak terjual (qty), tetapi Mackster paling besar omzetnya karena harganya lebih tinggi. Total sama dengan omzet di notebook 02. Tabel per menu dan per minggu ada di notebook 02 bagian 7.

### Q2. Porsi per tanggal masak dan hari terpadat

- 863 porsi (menu 812, bonus 26, bundling 16, item bebas 9; minuman kolaborasi tidak dihitung).
- Rata-rata 11,7 porsi per tanggal masak (74 tanggal); 8 hari dalam rentang 2 Sep–22 Nov tanpa masak.
- Tanggal terpadat 18 Okt 2026 (Minggu), 31 porsi.
- Hari rata-rata terpadat: Kamis, 16,6 porsi per tanggal masak. Hari paling sepi: Sabtu, 8,6 porsi.
- Notebook 03 merata-rata per hari kalender (hari tanpa masak = 0 porsi), jadi angkanya lebih kecil: 10,5 porsi per hari, Kamis 15,2, Sabtu 7,9. Urutan hari terpadat sama.

### Q3. Diundur, dibatalkan, dan lewat batas bayar

| Kejadian | Jumlah | Alasan terbanyak |
|---|---|---|
| Diundur | 9 dari 180 (5,0%) | Jadwal masak bentrok (6), bahan belum tersedia (3) |
| Dibatalkan | 27 dari 180 (15,0%) | Lewat batas bayar (9), pelanggan minta batal (7), minta refund (6) |
| Pernah lewat batas bayar | 14 dari 129 pesanan bayar di muka yang ditagih (10,9%) | 9 tidak dibayar lalu dibatalkan; 5 tetap dibayar setelah batas |

Rumus awal v1.4 bagian 18 (`pay_timing = 'di_muka'`, batas lewat, pembayaran bersih = 0) menandai 20 pesanan, semuanya sudah dibatalkan; 11 di antaranya tidak pernah lewat batas (batal sebelum batas, atau sudah bayar lalu di-refund). Pada v1.5 rumus ini sudah diperbarui.

### Q4. Tagihan terkirim tetapi belum dibayar

- 12 tagihan terbuka, sisa Rp2.052.000: 8 bayar setelah kirim yang belum dibayar (Rp1.832.000) dan 4 bayar di muka yang baru DP (Rp220.000).
- Umur tagihan: 2 di bawah 1 hari, 4 antara 1–3 hari, 1 antara 3–7 hari, 5 lebih dari 7 hari (Rp383.000).
- Angka sama dengan `outstanding` di pembanding `GET /admin/recap` (notebook 02 bagian 6).
- Tagihan yang belum dikirim tidak masuk Q4, tetapi tampil terpisah sebagai Belum Ditagih (`unbilled`): Rp689.000, yaitu 2 pesanan bayar setelah kirim yang masih diproses (Rp512.000) dan 1 pesanan menunggu pembayaran yang tagihannya belum dikirim (Rp177.000).

### Q5. Opsi kustom paling sering

- Per porsi: ayam paha 197, tambah keju 178, ayam dada 171, tanpa brokoli 20, tanpa makaroni 20.
- Mac Bites paling sering dikustom (82% item), lalu Wraphoria (73,3%) dan Nutrimac (72,2%); Mackster 25,6% karena opsinya hanya tambah keju.
- Sebaran tingkat pedas merata (30–37% per tingkat di setiap menu).

## Cek ketepatan

Semua cek di notebook 02 dan 03 lolos:

- Omzet harian = mingguan = hitungan langsung dari item; total per menu (Q1) juga Rp27.973.000.
- Join mentah tanpa agregasi tabel anak menghasilkan Rp45.827.000 (lebih 64%).
- Total porsi per tanggal = Σ `qty` langsung; rata-rata × jumlah tanggal = total.
- Satu pembatalan = satu event `cancelled`; setiap jadwal ulang memundurkan tanggal.
- `pay_status` sama dengan status yang dihitung ulang dari `payments`; sisa tagihan pesanan Lunas tepat 0.
- Setiap opsi milik menu itemnya; setiap item menu punya tepat satu tingkat pedas.
- Rekap aplikasi dicek langsung (28 Nov): `GET /admin/recap` dijalankan di Postgres lokal dengan skema macymoo-fs dan data dummy. Omzet, ongkir, diskon, dibayar bersih, jumlah pesanan, dan tagihan belum terbayar (setelah FS #80) sama dengan pembanding notebook 02. Perubahan data dummy di DS #27 tidak mengubah angka-angka itu (item bonus tetap Rp0, DUMMY-0180 berstatus dibatalkan), jadi hasil ini tetap berlaku.

## Rekomendasi

### Untuk pemilik UMKM

1. **Catat semua pesanan lewat aplikasi**, termasuk pesanan pelanggan tetap dan kolaborasi lewat MacLab. Invoice lama tidak menyimpan tanggal kirim dan status bayar, jadi tanpa data aplikasi kelima pertanyaan tetap tidak terjawab.
2. **Pakai tanda lewat batas bayar dan daftar tagihan terbuka** di dasbor untuk menagih. Di data dummy, 5 dari 12 tagihan terbuka berumur lebih dari 7 hari; pola seperti ini baru terlihat kalau tagihan dikirim dari aplikasi.
3. **Setelah 4–6 minggu data nyata**, lihat porsi per hari (Q2) untuk menentukan tanggal tutup dan kapasitas masak, dan omzet per menu (Q1) untuk memilih menu yang dipromosikan.

### Untuk tim

1. **Rumus "lewat batas bayar" di data dictionary bagian 18 sudah disamakan dengan aplikasi** pada v1.5 (`pay_timing = 'di_muka'`, `status = 'menunggu_pembayaran'`, `invoice_sent_at + 4 jam < now()`, sama dengan `isOverdue` di `backend/src/services/paymentDeadline.js` macymoo-fs).
2. **Pertahankan agregasi tabel anak sebelum join** di setiap query rekap baru; selisihnya 64% di data dummy.
3. **Jalankan ulang notebook 02 dan 03 dengan ekspor data aplikasi** setelah demo 4 Des, lalu perbarui laporan ini dengan angka nyata. Kolom PII (bagian 20) tidak ikut diekspor.

## Keterbatasan

- Semua angka Q1–Q5 berasal dari data dummy; proporsinya mengikuti peluang di `generate_orders.py`.
- Diskon tidak dibagi ke menu karena tercatat per pesanan; omzet per menu adalah omzet kotor.
- Bundling dihitung satu porsi per paket karena aplikasi menyimpannya satu baris tanpa komponen.
- 11 invoice hanya dipakai untuk memahami struktur data, bukan untuk angka bisnis.
- Cek ketepatan dengan data aplikasi belum bisa dijalankan: per 1 Des production hanya berisi pesanan uji (`docs/data_limitation_log.md` L09). Notebook 02 dan 03 dijalankan ulang setelah pesanan asli masuk.
