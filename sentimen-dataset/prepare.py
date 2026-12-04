"""Siapkan dataset sentimen ulasan v2 dari PRDECT-ID (data publik, CC BY 4.0).

Sumber: Sutoyo, R. dkk. (2022). PRDECT-ID: Indonesian Product Reviews Dataset for Emotions
Classification Tasks. Mendeley Data, V1. https://doi.org/10.17632/574v66hf2v.1 (lisensi CC BY 4.0).
Artikel: Data in Brief 44 (2022) 108554, https://doi.org/10.1016/j.dib.2022.108554

File mentah tidak disimpan di repo. Unduh "PRDECT-ID Dataset.csv" dari halaman Mendeley di atas ke
data/raw/prdect-id.csv (folder itu di-.gitignore), lalu jalankan dari root repository:

    python3 sentimen-dataset/prepare.py

Perubahan dari data asli (dicatat sesuai syarat atribusi CC BY 4.0):
- Hanya kolom Customer Review, Sentiment, dan Category yang dipakai. Nama produk, lokasi toko, harga,
  rating, dan jumlah terjual dibuang.
- Label diterjemahkan: Positive -> positif, Negative -> negatif.
- Ulasan kembar (setelah huruf kecil dan spasi dirapikan) dibuang, yang pertama disimpan.
- Dibagi train/test 80/20 bertingkat per kombinasi label dan kategori (seed 42).

Ditambah ulasan makanan SINTETIS buatan tim (sintetis_makanan.py, kolom source = "sintetis") untuk keluhan
khas makanan pesan-antar dan negasi yang jarang ada di PRDECT-ID. Baris sintetis dibagi train/test per
template di file itu sendiri dan dilaporkan terpisah dari data publik.
"""
import csv
import hashlib
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # juga saat dijalankan dengan python -I
from sintetis_makanan import buat as buat_sintetis, buat_tambahan  # noqa: E402

ROOT = Path(__file__).resolve().parent
RAW = ROOT.parent / "data" / "raw" / "prdect-id.csv"
OUT = ROOT / "output" / "sentimen_v2.csv"
# sha256 file "PRDECT-ID Dataset.csv" menurut API Mendeley (dicek 4 Des 2026)
SHA256 = "1dfdde6bb169ad57aab4211ecf45a75a4111b774ab43932f6d39c349bfd92bde"
LABEL = {"Positive": "positif", "Negative": "negatif"}
SEED, PORSI_TEST = 42, 0.2


def main():
    if not RAW.exists():
        sys.exit(f"{RAW} belum ada. Unduh dari https://doi.org/10.17632/574v66hf2v.1 (lihat docstring).")
    isi = RAW.read_bytes()
    if hashlib.sha256(isi).hexdigest() != SHA256:
        sys.exit("sha256 file mentah tidak sama dengan versi Mendeley V1; jangan dipakai.")
    rows = list(csv.DictReader(isi.decode("utf-8").splitlines()))

    seen, bersih = set(), []
    for r in rows:
        teks = " ".join(r["Customer Review"].split())
        kunci = teks.lower()
        if not teks or kunci in seen:
            continue
        seen.add(kunci)
        bersih.append({"text": teks, "label": LABEL[r["Sentiment"]], "category": r["Category"], "source": "prdect-id"})

    rng = random.Random(SEED)
    per_grup = defaultdict(list)
    for r in bersih:
        per_grup[(r["label"], r["category"])].append(r)
    for grup in sorted(per_grup):
        anggota = per_grup[grup]
        rng.shuffle(anggota)
        n_test = round(len(anggota) * PORSI_TEST)
        for i, r in enumerate(anggota):
            r["split"] = "test" if i < n_test else "train"

    sintetis = buat_sintetis()
    sudah = seen | {r["text"].lower() for r in sintetis}
    sintetis += [r for r in buat_tambahan() if r["text"].lower() not in sudah]
    sintetis = [r for r in sintetis if r["text"].lower() not in seen]
    hasil = sorted(bersih + sintetis, key=lambda r: (r["split"] != "train", r["source"], r["category"], r["label"], r["text"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["review_id", "text", "label", "category", "source", "split"])
        for i, r in enumerate(hasil, 1):
            w.writerow([i, r["text"], r["label"], r["category"], r["source"], r["split"]])
    print(f"PRDECT-ID: {len(rows)} baris mentah, {len(rows) - len(bersih)} kembar dibuang; "
          f"sintetis makanan: {len(sintetis)}; total {len(hasil)} ditulis ke {OUT}")


if __name__ == "__main__":
    main()
