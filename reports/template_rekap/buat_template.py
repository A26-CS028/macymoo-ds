"""Template Excel Rekap Penjualan Mingguan bergaya macyourmoo.

Kolom sama dengan unduhan Rekap di dasbor admin (GET /admin/recap/export.xlsx, period=weekly).
Warna dari frontend/tailwind.config.js macymoo-fs, logo dari frontend/src/assets/landing/logo.webp.
Tabel dibiarkan kosong: data usaha asli tidak disimpan di repo.

    python3 reports/template_rekap/buat_template.py
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

DIR = Path(__file__).resolve().parent
OUT = DIR / 'Rekap_Mingguan_macyourmoo.xlsx'

UNGU, UNGU_GELAP, KUNING, KUNING_TUA = '4D00C9', '1E054D', 'F9B822', 'C98A0B'
KREM, KREM_FIELD, ABU, LABEL = 'FAF6EE', 'F5F2EB', '6E6787', 'CBC1E8'
HIJAU_MUDA, HIJAU_TUA = 'E7F5EC', '1B6B3A'
MERAH_MUDA, MERAH_TUA = 'FDE8EC', '9B1C31'
KUNING_MUDA = 'FFF3D1'
F = 'Arial'
RP = '"Rp"#,##0'
TGL = '[$-421]d mmm yyyy'  # bulan bahasa Indonesia (Nov, Des)

JUDUL = ['Periode mulai', 'Periode selesai', 'Jumlah pesanan', 'Omzet (subtotal)', 'Ongkir', 'Diskon',
         'Dibayar bersih', 'Tagihan belum terbayar', 'Belum ditagih']
BARIS = 6  # cukup untuk rentang sekitar satu bulan
HDR, AWAL = 5, 6
AKHIR = AWAL + BARIS - 1
TOT = AKHIR + 1

fill = lambda c: PatternFill('solid', start_color=c)
tipis = Side(style='thin', color=LABEL)
kotak = Border(left=tipis, right=tipis, top=tipis, bottom=tipis)


def buat():
    wb = Workbook()
    ws = wb.active
    ws.title = 'Rekap Mingguan'
    ws.sheet_view.showGridLines = False
    for col, w in zip('ABCDEFGHI', [16, 16, 12, 18, 14, 14, 18, 20, 18]):
        ws.column_dimensions[col].width = w

    # Kop: krem, logo, judul, garis kuning
    for r in (1, 2, 3):
        for c in range(1, 10):
            ws.cell(r, c).fill = fill(KREM)
    ws.row_dimensions[1].height = 12
    ws.row_dimensions[2].height = 34
    ws.row_dimensions[3].height = 26
    logo = XLImage(str(DIR / 'logo.png'))
    logo.width, logo.height = 72, 58
    ws.add_image(logo, 'A1')
    ws['B2'] = 'Rekap Penjualan Mingguan'
    ws['B2'].font = Font(name=F, size=20, bold=True, color=UNGU_GELAP)
    ws['B2'].alignment = Alignment(vertical='bottom')
    # Unduhan Rekap menyimpan tanggal sebagai teks "YYYY-MM-DD"; --sel mengubah teks maupun tanggal menjadi angka tanggal.
    # Periode = tanggal mulai baris pertama sampai tanggal selesai baris terakhir yang terisi.
    rng_a, rng_b = f'A{AWAL}:A{AKHIR}', f'B{AWAL}:B{AKHIR}'
    ws['B3'] = (f'=IF(COUNTA({rng_a})=0,"Periode: isi tabel di bawah",'
                f'"Periode  "&TEXT(--A{AWAL},"{TGL}")&" – "&TEXT(--INDEX({rng_b},COUNTA({rng_b})),"{TGL}"))')
    ws['B3'].font = Font(name=F, size=11, bold=True, color=UNGU)
    ws['I2'] = 'Macyourmoo'
    ws['I2'].font = Font(name=F, size=10, bold=True, color=UNGU)
    ws['I2'].alignment = Alignment(horizontal='right', vertical='bottom')
    ws.row_dimensions[4].height = 5
    for c in range(1, 10):
        ws.cell(4, c).fill = fill(KUNING)

    # Judul kolom
    ws.row_dimensions[HDR].height = 34
    for c, t in enumerate(JUDUL, 1):
        x = ws.cell(HDR, c, t)
        x.font = Font(name=F, bold=True, color='FFFFFF')
        x.fill = fill(UNGU)
        x.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        x.border = kotak

    # Baris isian (kosong)
    tint = {7: HIJAU_MUDA, 8: MERAH_MUDA, 9: KUNING_MUDA}
    for i in range(BARIS):
        r = AWAL + i
        ws.row_dimensions[r].height = 22
        for c in range(1, 10):
            x = ws.cell(r, c)
            x.font = Font(name=F, color='000000')
            x.border = kotak
            x.fill = fill(tint.get(c, 'FFFFFF' if i % 2 == 0 else KREM_FIELD))
            if c <= 2:
                x.number_format = 'yyyy-mm-dd'
                x.alignment = Alignment(horizontal='center', vertical='center')
            elif c == 3:
                x.number_format = '0'
                x.alignment = Alignment(horizontal='center', vertical='center')
            else:
                x.number_format = RP
                x.alignment = Alignment(horizontal='right', vertical='center', indent=1)

    # Total
    ws.row_dimensions[TOT].height = 28
    ws.merge_cells(start_row=TOT, start_column=1, end_row=TOT, end_column=2)
    ws.cell(TOT, 1, 'Total')
    tot_fill = {7: HIJAU_TUA, 8: MERAH_TUA, 9: KUNING_TUA}
    for c in range(1, 10):
        x = ws.cell(TOT, c)
        x.fill = fill(tot_fill.get(c, UNGU_GELAP))
        x.font = Font(name=F, bold=True, size=12, color='FFFFFF')
        x.border = kotak
        if c >= 3:
            L = x.column_letter
            x.value = f'=SUM({L}{AWAL}:{L}{AKHIR})'
            x.number_format = '0' if c == 3 else RP
            x.alignment = Alignment(horizontal='center' if c == 3 else 'right', vertical='center', indent=0 if c == 3 else 1)
        else:
            x.alignment = Alignment(horizontal='center', vertical='center')

    # Ringkasan
    r0 = TOT + 2
    ws.cell(r0, 1, 'Ringkasan').font = Font(name=F, bold=True, size=12, color=UNGU_GELAP)
    ws.cell(r0, 1).fill = fill(KUNING)
    ws.cell(r0, 1).alignment = Alignment(horizontal='center', vertical='center')
    ring = [
        ('Total pesanan', f'=C{TOT}', '0', KREM),
        ('Total omzet (subtotal)', f'=D{TOT}', RP, KREM),
        ('Total dibayar bersih', f'=G{TOT}', RP, HIJAU_MUDA),
        ('Total tagihan belum terbayar', f'=H{TOT}', RP, MERAH_MUDA),
        ('Total belum ditagih', f'=I{TOT}', RP, KUNING_MUDA),
    ]
    for i, (lab, f, fmt, t) in enumerate(ring):
        r = r0 + i
        ws.row_dimensions[r].height = 22
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        ws.cell(r, 2, lab).font = Font(name=F, color=UNGU_GELAP)
        ws.cell(r, 2).alignment = Alignment(vertical='center', indent=1)
        v = ws.cell(r, 4, f)
        v.number_format = fmt
        v.font = Font(name=F, bold=True, color=UNGU_GELAP)
        v.alignment = Alignment(horizontal='right', vertical='center', indent=1)
        for c in (2, 3, 4):
            ws.cell(r, c).border = kotak
            ws.cell(r, c).fill = fill(t)

    # Cara pakai
    ws.cell(r0, 6, 'Cara pakai').font = Font(name=F, bold=True, color=UNGU)
    catatan = [
        '1. Unduhan Rekap sudah bergaya ini. Template untuk menggabungkan beberapa unduhan.',
        f'2. Salin baris datanya saja (tanpa kop, Total, Ringkasan) ke baris {AWAL}–{AKHIR}, kolom A–I.',
        '3. Total, ringkasan, dan periode di kop terisi otomatis.',
        f'4. Lebih dari {BARIS} minggu: sisipkan baris di antara baris {AWAL} dan {AKHIR} supaya rumus ikut melebar.',
        'Contoh satu baris (angka contoh, bukan data asli):',
        '2026-11-30 | 2026-12-06 | 12 | 1450000 | 80000 | 0 | 1200000 | 180000 | 150000',
    ]
    for i, t in enumerate(catatan, 1):
        ws.cell(r0 + i, 6, t).font = Font(name=F, size=9, color=ABU, italic=i >= 5)

    ws.freeze_panes = ws.cell(AWAL, 1)
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_options.horizontalCentered = True
    ws.print_area = f'A1:I{r0 + len(catatan)}'
    wb.properties.creator = 'macyMOO DS'
    wb.save(OUT)
    return OUT


if __name__ == '__main__':
    print('ok', buat())
