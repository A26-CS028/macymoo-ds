"""Tes rekap_data.py (tanpa Streamlit). Jalankan dari root repo: python streamlit/test_rekap_data.py"""
from io import BytesIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rekap_data import KOLOM, baca, hitung_rekap, nama_tabel, periksa  # noqa: E402

DATA = Path(__file__).resolve().parent.parent / "data" / "dummy"
csv = lambda teks: BytesIO(teks.encode("utf-8"))


def dummy():
    return {n: baca(DATA / f"{n}_dummy.csv", n) for n in KOLOM}


def test_dummy_omzet_sama_dengan_notebook_02():
    kirim = hitung_rekap(dummy())
    valid = kirim[kirim["status"].isin(["diproses", "selesai"])]
    assert valid["omzet"].sum() == 27_973_000
    assert valid["order_id"].nunique() == 150
    assert periksa(dummy()) == []


def test_kolom_pribadi_dibuang():
    df = baca(csv("id,order_code,customer_name,phone,status\n1,MYM-AAAAA,Budi,0812,selesai\n"), "orders")
    assert list(df.columns) == ["id", "status"]


def test_kolom_wajib_kurang_ditolak():
    try:
        baca(csv("id,order_id,delivery_date\n1,1,2026-11-02\n"), "deliveries")
    except ValueError as e:
        assert "shipping_fee" in str(e)
    else:
        raise AssertionError("harus ditolak")


def test_file_bukan_csv_ditolak():
    for isi in ["", "\x00\x01\x02"]:
        try:
            baca(csv(isi), "orders")
        except ValueError:
            pass
        else:
            raise AssertionError(f"harus ditolak: {isi!r}")


def test_periksa_isi_dan_relasi():
    t = {
        "orders": baca(csv("id,status\n1,selesai\n2,hilang\n"), "orders"),
        "deliveries": baca(csv("id,order_id,delivery_date,shipping_fee\n10,1,bukan-tanggal,-5\n11,9,2026-11-02,0\n"), "deliveries"),
        "order_items": baca(csv("id,order_id,delivery_id,qty,unit_price\n100,1,10,2,x\n101,1,99,1,1000\n"), "order_items"),
        "order_item_options": baca(csv("order_item_id,extra_price\n555,3000\n"), "order_item_options"),
    }
    m = " | ".join(periksa(t))
    for harap in ["shipping_fee", "unit_price", "delivery_date", "status tidak dikenal: hilang",
                  "deliveries.order_id", "order_items.delivery_id", "order_item_options.order_item_id"]:
        assert harap in m, (harap, m)


def test_rekap_kecil_dihitung_benar():
    t = {
        "orders": baca(csv("id,status\n1,selesai\n2,dibatalkan\n"), "orders"),
        "deliveries": baca(csv("id,order_id,delivery_date,shipping_fee\n10,1,2026-11-02,10000\n11,2,2026-11-02,0\n"), "deliveries"),
        "order_items": baca(csv("id,order_id,delivery_id,qty,unit_price\n100,1,10,2,35000\n101,2,11,1,27000\n"), "order_items"),
        "order_item_options": baca(csv("order_item_id,extra_price\n100,3000\n"), "order_item_options"),
    }
    assert periksa(t) == []
    kirim = hitung_rekap(t).set_index("id")
    assert kirim.loc[10, "omzet"] == 2 * (35000 + 3000)  # ongkir tidak ikut
    assert kirim.loc[11, "status"] == "dibatalkan"


def test_nama_file():
    assert nama_tabel("orders.csv") == "orders"
    assert nama_tabel("ORDER_ITEMS_dummy.csv") == "order_items"
    assert nama_tabel("payments.csv") is None


if __name__ == "__main__":
    tes = [f for n, f in sorted(globals().items()) if n.startswith("test_")]
    for f in tes:
        f()
    print(f"OK: {len(tes)} tes lulus")
