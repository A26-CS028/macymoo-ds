"""Ulasan makanan SINTETIS buatan tim untuk melengkapi PRDECT-ID (dipakai oleh prepare.py).

PRDECT-ID berisi ulasan produk e-commerce umum. Keluhan khas makanan pesan-antar ("udah dingin pas
sampe", "sausnya tumpah") dan negasi ("ga nyesel") jarang ada di sana, sehingga model salah membacanya.
Data di sini mengisi celah itu. Semua barisnya diberi source = "sintetis" dan dilaporkan terpisah.

- Template = susunan kalimat (dipakai di kedua kelas); kata sentimen diambil dari bank frasa per kelas,
  jadi kata sentimen tidak menempel ke satu template.
- Split per template: template train dan test tidak sama. Template test memakai susunan kalimat baru dan
  frasa yang tidak ada di train, termasuk negasi yang berbeda ("ga kecewa", "nggak rugi"), supaya uji
  domain mengukur kemampuan menangkap pola, bukan hafalan.
"""
import random

SEED = 7
BARIS = {"train": 20, "test": 10}  # baris per template

SLOTS = {
    "menu": ["mackster", "nutrimac", "wraphoria", "mac bites", "mac and cheese nya", "makaroninya", "pesanannya"],
    "kak": ["kak", "ka", "min", "", "kakak"],
    "orang": ["anak saya", "adik", "temen kantor", "keluarga", "pacar", "anak kos", "ibu"],
    "tanda": ["", "!", "!!", "."],
}

FRASA = {
    ("positif", "train"): [
        "enak banget", "mantap", "rasanya juara", "kejunya lumer", "saus kejunya melimpah", "creamy banget",
        "porsinya pas", "ngenyangin", "harganya sesuai", "worth it", "masih anget pas sampe",
        "pengiriman cepet", "packingnya rapi", "adminnya ramah", "sesuai pesanan", "tepat waktu", "nagih",
        "puas banget", "suka banget", "ga nyesel", "ga ada kurangnya", "ga bikin eneg", "datengnya on time",
    ],
    ("negatif", "train"): [
        "ga enak", "rasanya aneh", "keasinan", "terlalu asin", "hambar", "eneg", "kejunya dikit banget",
        "udah dingin pas sampe", "makaroninya keras", "porsinya kecil", "kemahalan", "pengiriman telat",
        "nunggu lama banget", "kemasannya bocor", "sausnya tumpah", "pesanan salah", "adminnya lama bales",
        "kecewa banget", "basi", "baunya asem", "kurang enak", "nyesel beli", "ga sesuai pesanan",
    ],
    ("positif", "test"): [
        "ga kecewa sama sekali", "nggak rugi beli", "lezat pol", "anget dan wangi", "bikin ketagihan",
        "kejunya tebel", "sampe dalam keadaan hangat", "endul",
    ],
    ("negatif", "test"): [
        "ga sebanding sama harganya", "lembek banget", "molor dua jam", "isinya penyok", "kurang fresh",
        "nggak bakal beli lagi", "rasanya biasa aja", "sampe udah ga anget",
    ],
}
PENUTUP = {
    "positif": ["bakal order lagi", "makasih ya", "sukses terus", "pasti repeat"],
    "negatif": ["tolong diperbaiki", "ga bakal order lagi", "sayang banget", "semoga ke depan lebih baik"],
}
POLA = {
    "train": [
        "{f} {kak}{tanda}", "{menu} {f}{tanda}", "{f}, {f2}{tanda}", "pesan {menu} kemarin, {f}{tanda}",
        "overall {f}{tanda}", "{f} sih, {tutup}{tanda}", "{orang} bilang {f}{tanda}",
        "{menu} nya {f}, {tutup}{tanda}", "jujur {f}{tanda}", "{f} dan {f2} {kak}{tanda}",
    ],
    "test": [
        "beli buat {orang}, katanya {f}{tanda}", "pertama kali coba {menu}: {f}{tanda}",
        "{tutup}, soalnya {f}{tanda}", "intinya {f}, {f2}{tanda}", "review jujur ya {kak}, {f}{tanda}",
    ],
}
LABELS = ["positif", "negatif"]

# Tambahan v2 (hanya train): pujian berbentuk negasi dan slang yang dibaca negatif oleh model v1, misalnya
# "gokil rasanya" (temuan demo 5 Des 2026). Kata slang yang sama dipakai juga di keluhan, supaya model
# tidak menganggap "gokil" atau "parah" selalu positif.
TAMBAHAN = {
    "positif": [
        "gokil", "gokil enaknya", "gokil sih rasanya", "enak parah", "parah enaknya", "gila enak banget",
        "ga ada obat", "ga ada lawan", "mantul", "pecah rasanya", "maknyus", "endes banget", "nampol",
        "tidak mengecewakan", "ga mengecewakan", "ga pernah ngecewain", "ga pernah gagal", "gak bikin kecewa",
        "sausnya banyak", "sausnya melimpah", "pedasnya pas", "pas di lidah", "cocok banget di lidah",
        "ga nyangka enaknya", "bikin doyan", "kejunya kerasa", "porsinya banyak",
    ],
    "negatif": [
        "gokil lamanya", "gokil mahalnya", "parah dinginnya", "parah sih lamanya", "gila asin banget",
        "mengecewakan", "sangat mengecewakan", "sering gagal", "bikin kecewa", "sausnya dikit", "sausnya pelit",
        "pedasnya kebangetan", "ga pas di lidah", "ga cocok di lidah", "ga nyangka seburuk ini",
        "ga ada rasanya", "kejunya ga kerasa", "porsinya dikit", "zonk", "ga nampol",
    ],
}
PER_FRASA = 6  # variasi susunan kalimat per frasa


def buat() -> list[dict]:
    """Baris {text, label, category, source, split}; template_id dipakai untuk memisah split."""
    rng = random.Random(SEED)
    rows, seen = [], set()
    for split in ("train", "test"):
        for label in LABELS:
            bank = FRASA[(label, "train")] + (FRASA[(label, "test")] if split == "test" else [])
            for pola in POLA[split]:
                dapat = 0
                for _ in range(BARIS[split] * 300):
                    if dapat == BARIS[split]:
                        break
                    f, f2 = rng.sample(bank, 2)
                    isi = {k: rng.choice(v) for k, v in SLOTS.items()} | {
                        "f": f, "f2": f2, "tutup": rng.choice(PENUTUP[label])}
                    teks = " ".join(pola.format(**isi).split()).replace(" ,", ",").replace(" !", "!").replace(" .", ".")
                    if rng.random() < 0.4:
                        teks = teks[0].upper() + teks[1:]
                    kunci = teks.lower()
                    if kunci in seen:
                        continue
                    seen.add(kunci)
                    rows.append({"text": teks, "label": label, "category": "Makanan (sintetis)",
                                 "source": "sintetis", "split": split})
                    dapat += 1
                if dapat < BARIS[split]:
                    raise SystemExit(f"pola '{pola}' ({label}, {split}) hanya {dapat} baris unik")
    return rows


def buat_tambahan() -> list[dict]:
    """Baris v2, train saja. Acak sendiri, jadi baris dan data uji v1 tidak berubah."""
    rng = random.Random(SEED + 1)
    pola = ["{f}", "{f} {menu}{tanda}", "{menu} {f}{tanda}", "{f} {kak}{tanda}", "jujur {f}{tanda}",
            "pesan {menu} kemarin, {f}{tanda}", "{f}, {tutup}{tanda}", "{orang} bilang {f}{tanda}", "rasanya {f}{tanda}"]
    rows, seen = [], set()
    for label in LABELS:
        for f in TAMBAHAN[label]:
            for p in ["{f}"] + rng.sample(pola[1:], PER_FRASA - 1):
                isi = {k: rng.choice(v) for k, v in SLOTS.items()} | {"f": f, "tutup": rng.choice(PENUTUP[label])}
                teks = " ".join(p.format(**isi).split()).replace(" !", "!").replace(" .", ".")
                if teks.lower() not in seen:
                    seen.add(teks.lower())
                    rows.append({"text": teks, "label": label, "category": "Makanan (sintetis)",
                                 "source": "sintetis", "split": "train"})
    return rows
