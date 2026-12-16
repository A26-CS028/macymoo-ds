"""Prototipe Rekap omzet macyMOO (lokal saja, tidak di-deploy).

Jalankan dari root repository:  streamlit run streamlit/app.py
Sumber data: data/dummy/*_dummy.csv (DATA DUMMY, bawaan) atau 4 file CSV yang diunggah di sidebar
(ekspor tabel orders, deliveries, order_items, order_item_options dari database aplikasi, lihat README).
Aturan omzet sama dengan notebooks/02_pertanyaan_bisnis.ipynb: tanpa ongkir, hanya pesanan diproses
dan selesai, minggu Senin–Minggu dari deliveries.delivery_date. Tidak menampilkan data pribadi:
hanya kolom di KOLOM yang dibaca, kolom lain di file unggahan (nama, HP, alamat, token) dibuang.
"""
import sys
from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))  # streamlit run maupun AppTest
from rekap_data import KOLOM, MAKS_MB, baca, hitung_rekap, nama_tabel, periksa  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data" / "dummy"

@st.cache_data
def tabel_dummy() -> dict[str, pd.DataFrame]:
    return {n: baca(DATA / f"{n}_dummy.csv", n) for n in KOLOM}


@st.cache_data(max_entries=1, ttl=600)
def tabel_unggahan(isi: tuple[tuple[str, bytes], ...]) -> dict[str, pd.DataFrame]:
    return {n: baca(BytesIO(b), n) for n, b in isi}


st.set_page_config(page_title="Rekap macyMOO", layout="wide")
st.title("Rekap omzet macyMOO")

with st.sidebar:
    pilihan = st.radio("Sumber data", ["Data dummy (bawaan)", "Unggah CSV"])
    unggahan = []
    if pilihan == "Unggah CSV":
        unggahan = st.file_uploader(
            "4 file CSV: orders, deliveries, order_items, order_item_options",
            type="csv", accept_multiple_files=True,
            help="Nama file harus sama dengan nama tabel, misalnya orders.csv. Kolom lain di file diabaikan.",
        )

if pilihan == "Unggah CSV":
    if not unggahan:
        st.info("Unggah 4 file CSV di sidebar. Cara mengekspornya ada di README (bagian Dasbor Streamlit).")
        st.stop()
    per_tabel, salah = {}, []
    for f in unggahan:
        n = nama_tabel(f.name)
        if n is None:
            salah.append(f"{f.name}: nama file bukan salah satu dari {', '.join(KOLOM)}")
        elif f.size > MAKS_MB * 1024 * 1024:
            salah.append(f"{f.name}: lebih dari {MAKS_MB} MB")
        else:
            per_tabel[n] = f.getvalue()
    kurang = [n for n in KOLOM if n not in per_tabel]
    if kurang:
        salah.append(f"file belum diunggah: {', '.join(kurang)}")
    if salah:
        st.error("Data unggahan belum bisa dipakai:\n\n" + "\n".join(f"- {s}" for s in salah))
        st.stop()
    try:
        tabel = tabel_unggahan(tuple(sorted(per_tabel.items())))
    except ValueError as e:
        st.error(f"Data unggahan belum bisa dipakai: {e}")
        st.stop()
    masalah = periksa(tabel)
    if masalah:
        st.error("Data unggahan belum bisa dipakai:\n\n" + "\n".join(f"- {m}" for m in masalah))
        st.stop()
    label = "unggahan"
    st.success(f"**DATA UNGGAHAN**: {len(tabel['orders'])} pesanan, {len(tabel['deliveries'])} pengiriman. "
               "Data hanya diproses di komputer ini dan tidak ditulis ke disk; hasil bacaan ditahan di memori paling lama 10 menit.")
else:
    tabel = tabel_dummy()
    label = "dummy"
    st.warning("**DATA DUMMY**: bukan pesanan asli. Prototipe lokal, tidak di-deploy.")

kirim = hitung_rekap(tabel)
valid = kirim[kirim["status"].isin(["diproses", "selesai"])]

lo, hi = kirim["delivery_date"].min().date(), kirim["delivery_date"].max().date()
with st.sidebar:
    rentang = st.date_input("Tanggal kirim", (lo, hi), min_value=lo, max_value=hi)
    periode = st.radio("Periode", ["Harian", "Mingguan (Senin–Minggu)"])
if len(rentang) != 2:
    st.stop()  # tanggal akhir belum dipilih
mulai, akhir = map(pd.Timestamp, rentang)
dalam = lambda df: df[df["delivery_date"].between(mulai, akhir)]
valid, semua = dalam(valid), dalam(kirim)

kunci = valid["delivery_date"]
if periode.startswith("Mingguan"):
    kunci = kunci - pd.to_timedelta(kunci.dt.day_of_week, unit="D")
rekap = (valid.groupby(kunci)
         .agg(omzet=("omzet", "sum"), ongkir=("shipping_fee", "sum"), pesanan=("order_id", "nunique"))
         .rename_axis("tanggal" if periode == "Harian" else "minggu_mulai")
         .reset_index())

c1, c2, c3, c4 = st.columns(4)
rp = lambda v: f"Rp{v:,.0f}".replace(",", ".")
c1.metric("Omzet (tanpa ongkir)", rp(valid["omzet"].sum()))
c2.metric("Pesanan dihitung", valid["order_id"].nunique())
c3.metric("Ongkir (info, bukan omzet)", rp(valid["shipping_fee"].sum()))
c4.metric("Pesanan dibatalkan", semua.loc[semua["status"] == "dibatalkan", "order_id"].nunique())

st.bar_chart(rekap, x=rekap.columns[0], y="omzet", y_label="Omzet (Rp)")
st.dataframe(rekap, hide_index=True, width="stretch")
st.download_button("Unduh CSV", rekap.to_csv(index=False).encode("utf-8"),
                   file_name=f"rekap_{periode.split()[0].lower()}_{label}.csv", mime="text/csv")
st.caption("Panel pertanyaan bisnis Q1–Q5 dengan data aplikasi asli ada di dasbor admin web: menu Rekap Keuangan.")
