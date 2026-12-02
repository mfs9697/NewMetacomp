"""FA02B: before/after contact sheet of the 16 report figures (vector, one figure per A4 landscape page).

Before: the original figure PDFs of git 9c3c58f0 (evidence/fa02b_originals/); for the two TikZ figures (2 and 7)
        the figure area of the report compiled from the preserved working copy before FA02B (argument 1).
After : the revised figure PDFs in figures/; for figures 2 and 7 the figure area of build/main.pdf.
Usage : python -P fa02b_contact_sheet.py <main_before_FA02B.pdf>      (needs PyMuPDF; run after Build-Report.ps1)
Output: evidence/FA02B_CONTACT_SHEET.pdf
"""
import csv
import subprocess
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]
ORIG = PKG / "evidence" / "fa02b_originals"
FIG = PKG / "figures"
W, H = 842, 595
FONT = subprocess.check_output(["kpsewhich", "STIXTwoText-Regular.otf"], text=True).strip()


def figure_area(doc, n):
    """clip rectangle of figure n in a compiled report: drawings directly above the caption 'Рис. n.'"""
    for p in doc:
        hits = p.search_for(f"Рис. {n}.")
        if not hits:
            continue
        cap = hits[0]
        dr = sorted((d["rect"] for d in p.get_drawings() if d["rect"].y1 <= cap.y0 + 1), key=lambda r: -r.y1)
        top = cap.y0
        for r in dr:
            if r.y1 < top - 50:
                break
            top = min(top, r.y0)
        return p.number, pymupdf.Rect(56, top - 20, p.rect.width - 56, cap.y0 - 3)
    raise SystemExit(f"figure {n} not found")


def place(page, box, src, pno=0, clip=None):
    r = clip or src[pno].rect
    s = min(box.width / r.width, box.height / r.height)
    w, h = r.width * s, r.height * s
    tgt = pymupdf.Rect(box.x0 + (box.width - w) / 2, box.y0, box.x0 + (box.width + w) / 2, box.y0 + h)
    page.show_pdf_page(tgt, src, pno, clip=clip)
    page.draw_rect(tgt, color=(.75, .75, .75), width=.4)


def main(before_pdf):
    prov = list(csv.DictReader((PKG / "evidence" / "FA02B_FIGURE_PROVENANCE.csv").open(encoding="utf-8")))
    before, after = pymupdf.open(before_pdf), pymupdf.open(PKG / "build" / "main.pdf")
    out = pymupdf.open()
    method_ua = {"regenerated": "відтворено з даних", "reconstructed": "реконструйовано з даних",
                 "re-lettered": "збережено векторну графіку, нові написи", "edited": "TikZ відредаговано"}
    for row in prov:
        n, name = int(row["figure"]), Path(row["file"]).name
        page = out.new_page(width=W, height=H)
        page.insert_font(fontname="stix", fontfile=FONT)
        page.insert_text((36, 34), f"Рис. {n}: {name} — {method_ua[row['method']]}", fontname="stix", fontsize=13)
        page.insert_text((36, 60), "До (9c3c58f0 / робоча копія до FA02B)", fontname="stix", fontsize=11)
        page.insert_text((434, 60), "Після (FA02B)", fontname="stix", fontsize=11)
        page.insert_text((36, H - 22), f"SHA-256 до {row['original_sha256'][:16]}…   після {row['revised_sha256'][:16]}…",
                         fontname="stix", fontsize=8.5)
        lb, rb = pymupdf.Rect(36, 70, 408, H - 40), pymupdf.Rect(434, 70, W - 36, H - 40)
        if name.endswith(".tex"):
            pb, cb = figure_area(before, n)
            pa, ca = figure_area(after, n)
            place(page, lb, before, pb, cb)
            place(page, rb, after, pa, ca)
        else:
            o, r = pymupdf.open(ORIG / name), pymupdf.open(FIG / name)
            place(page, lb, o)
            place(page, rb, r)
    dst = PKG / "evidence" / "FA02B_CONTACT_SHEET.pdf"
    out.save(dst, garbage=3, deflate=True)
    print(dst, out.page_count, "pages")


if __name__ == "__main__":
    main(sys.argv[1])
