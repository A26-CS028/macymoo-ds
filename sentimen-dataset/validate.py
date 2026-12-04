"""Periksa dataset sentimen v2: label, sumber, kebocoran train/test, keseimbangan, data pribadi.

Jalankan dari root repository:  python3 sentimen-dataset/validate.py
Keluar dengan kode 1 bila ada yang GAGAL.
"""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent / "output" / "sentimen_v2.csv"
with open(DATA, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

gagal = []


def cek(ok, pesan):
    print(("OK    " if ok else "GAGAL ") + pesan)
    if not ok:
        gagal.append(pesan)


cek(all(r["label"] in ("positif", "negatif") for r in rows), "semua label positif atau negatif")
cek(all(r["split"] in ("train", "test") for r in rows), "semua baris punya split train atau test")
cek(all(r["source"] in ("prdect-id", "sintetis") for r in rows), "semua baris punya source prdect-id atau sintetis")
cek(all(r["text"].strip() for r in rows), "tidak ada ulasan kosong")
kunci = Counter(r["text"].lower() for r in rows)
cek(max(kunci.values()) == 1, "tidak ada ulasan kembar, jadi tidak ada teks yang sama di train dan test")

pola = {"nomor HP": r"(?:\+62|62|0)8\d{7,11}", "email": r"[\w.+-]+@[\w-]+\.\w+", "@mention": r"(?<!\w)@\w{3,}",
        "URL": r"https?://"}
for nama, p in pola.items():
    n = sum(bool(re.search(p, r["text"])) for r in rows)
    cek(n == 0, f"tidak ada {nama} di teks ulasan ({n} ditemukan)")

print("\nJumlah per sumber, split, dan label:")
for src in ("prdect-id", "sintetis"):
    for s in ("train", "test"):
        n = Counter(r["label"] for r in rows if r["source"] == src and r["split"] == s)
        print(f"  {src:9} {s:5}: {dict(n)}")
sintetis = sum(r["source"] == "sintetis" for r in rows) / len(rows)
cek(sintetis <= 0.15, f"baris sintetis maksimal 15% dari total ({sintetis:.1%})")
for s in ("train", "test"):
    n = Counter(r["label"] for r in rows if r["split"] == s)
    cek(abs(n["positif"] - n["negatif"]) / max(1, sum(n.values())) < 0.1, f"{s}: selisih kelas di bawah 10% {dict(n)}")
publik = [r for r in rows if r["source"] == "prdect-id"]
porsi = sum(r["split"] == "test" for r in publik) / len(publik)
cek(0.18 <= porsi <= 0.22, f"porsi test data publik sekitar 20% ({porsi:.1%})")
makanan = Counter(r["split"] for r in publik if r["category"] == "Food and Drink")
print(f"  PRDECT-ID kategori Food and Drink: {dict(makanan)}")

print(f"\n{len(rows)} ulasan, {len(gagal)} GAGAL")
sys.exit(1 if gagal else 0)
