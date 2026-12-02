"""Baca, periksa, dan hitung rekap dari tabel pesanan (dipakai streamlit/app.py).

Terpisah dari app.py supaya bisa dites tanpa Streamlit: python streamlit/test_rekap_data.py
"""
from pathlib import Path

import pandas as pd

# Kolom yang dibaca per tabel. Nama tabel = nama file tanpa akhiran (orders.csv atau orders_dummy.csv).
KOLOM = {
    "orders": ["id", "status"],
    "deliveries": ["id", "order_id", "delivery_date", "shipping_fee"],
    "order_items": ["id", "order_id", "delivery_id", "qty", "unit_price"],
    "order_item_options": ["order_item_id", "extra_price"],
}
STATUS = {"menunggu_konfirmasi", "menunggu_pembayaran", "diproses", "selesai", "dibatalkan"}
MAKS_MB = 20


def baca(sumber, tabel: str) -> pd.DataFrame:
    """Baca satu tabel, hanya kolom KOLOM[tabel]. Melempar ValueError dengan pesan yang jelas."""
    try:
        df = pd.read_csv(sumber, usecols=lambda c: c in KOLOM[tabel])
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeDecodeError) as e:
        raise ValueError(f"{tabel}: file tidak bisa dibaca sebagai CSV ({type(e).__name__})") from e
    kurang = [c for c in KOLOM[tabel] if c not in df.columns]
    if kurang:
        raise ValueError(f"{tabel}: kolom wajib tidak ada: {', '.join(kurang)}")
    return df[KOLOM[tabel]]


def periksa(t: dict[str, pd.DataFrame]) -> list[str]:
    """Cek isi data unggahan. Mengembalikan daftar masalah (kosong = aman dipakai)."""
    masalah = []
    angka = {"deliveries": ["shipping_fee"], "order_items": ["qty", "unit_price"],
             "order_item_options": ["extra_price"]}
    for tabel, kolom in angka.items():
        for k in kolom:
            v = pd.to_numeric(t[tabel][k], errors="coerce")
            if v.isna().any() or (v < 0).any():
                masalah.append(f"{tabel}.{k} harus angka ≥ 0")
    if pd.to_datetime(t["deliveries"]["delivery_date"], format="ISO8601", errors="coerce").isna().any():
        masalah.append("deliveries.delivery_date harus tanggal (YYYY-MM-DD)")
    lain = set(t["orders"]["status"].dropna()) - STATUS
    if lain:
        masalah.append(f"orders.status tidak dikenal: {', '.join(sorted(map(str, lain)))[:120]}")
    # Relasi antartabel: item harus menunjuk pengiriman yang ada, pengiriman ke pesanan yang ada.
    if not t["deliveries"]["order_id"].isin(t["orders"]["id"]).all():
        masalah.append("ada deliveries.order_id yang tidak ada di orders")
    if not t["order_items"]["delivery_id"].isin(t["deliveries"]["id"]).all():
        masalah.append("ada order_items.delivery_id yang tidak ada di deliveries")
    if not t["order_item_options"]["order_item_id"].isin(t["order_items"]["id"]).all():
        masalah.append("ada order_item_options.order_item_id yang tidak ada di order_items")
    if t["deliveries"].empty:
        masalah.append("deliveries kosong")
    return masalah


def hitung_rekap(t: dict[str, pd.DataFrame]) -> pd.DataFrame:
    orders, deliveries, items, opts = (t[n].copy() for n in KOLOM)
    deliveries["delivery_date"] = pd.to_datetime(deliveries["delivery_date"], format="ISO8601")
    # Agregasi tabel anak dulu agar tidak terhitung ganda: opsi → item → pengiriman.
    opsi = opts.groupby("order_item_id")["extra_price"].sum()
    items["total_item"] = items["qty"] * (items["unit_price"] + items["id"].map(opsi).fillna(0))
    per_kirim = items.groupby("delivery_id")["total_item"].sum()

    kirim = deliveries.assign(omzet=deliveries["id"].map(per_kirim).fillna(0).astype(int))
    kirim["status"] = kirim["order_id"].map(orders.set_index("id")["status"])
    return kirim


def nama_tabel(nama_file: str) -> str | None:
    stem = Path(nama_file).stem.lower().removesuffix("_dummy")
    return stem if stem in KOLOM else None
