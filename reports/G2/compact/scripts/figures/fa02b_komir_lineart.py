"""FA02B: text-free line art of figure 4 (LP2A2_4_komir_UA.pdf) for re-lettering.

The mesh of figure 4 was generated inside lp2a2_figures.m (g2_lp2a2_join on the soft2 S9 predictor polyline) and
was never saved; regenerating it would be a new mesh generation, which FA02B does not authorize. The original
vector graphic is therefore kept: every vector path (mesh edges, core, collar, exterior, bank nodes, frames, ticks)
is left untouched, only the text objects are removed, and fig source src/LP2A2_4_komir_UA.tex sets new Ukrainian
lettering in STIX Two at the original tick positions.

Input : the original PDF at git 9c3c58f0 (reports/G2/compact/figures/LP2A2_4_komir_UA.pdf, SHA-256 recorded),
        byte-identical to docs/research/G2_LP2A2_evidence/figures/LP2A2_4_komir_UA.pdf of PR #72.
Output: data/LP2A2_4_komir_lineart.pdf and data/KOMIR_LINEART_CHECK.json (drawing-by-drawing identity check,
        removed text spans and their positions, axis frames and tick calibration).
Usage : python -P fa02b_komir_lineart.py        (needs PyMuPDF)
"""
import hashlib
import json
import re
from pathlib import Path
import subprocess

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
COMMIT = "9c3c58f0ed27e2a65d790c07b709d02e8468b389"
PATH = "reports/G2/compact/figures/LP2A2_4_komir_UA.pdf"


def drawings(page):
    out = []
    for d in page.get_drawings():
        items = []
        for it in d["items"]:
            items.append([it[0]] + [[round(c, 6) for c in (v.x, v.y)] if hasattr(v, "x") and not hasattr(v, "x0")
                                    else ([round(c, 6) for c in (v.x0, v.y0, v.x1, v.y1)] if hasattr(v, "x0") else v)
                                    for v in it[1:]])
        out.append({"items": items, "color": d.get("color"), "fill": d.get("fill"), "width": d.get("width")})
    return out


def main():
    raw = subprocess.check_output(["git", "show", f"{COMMIT}:{PATH}"], cwd=ROOT)
    src = pymupdf.open(stream=raw, filetype="pdf")
    page = src[0]
    before = drawings(page)
    spans = []
    for b in page.get_text("dict")["blocks"]:
        for line in b.get("lines", []):
            for s in line["spans"]:
                spans.append({"text": s["text"], "bbox": [round(v, 3) for v in s["bbox"]], "size": s["size"],
                              "font": s["font"], "dir": [round(v, 6) for v in line["dir"]]})
    # Remove only the text objects (BT ... ET; this exporter writes hex strings only, so the markers cannot occur
    # inside a string). Every other byte of the content stream - all vector paths - is kept unchanged.
    (xref,) = page.get_contents()
    stream = src.xref_stream(xref)
    blocks = re.findall(rb"\nBT\n.*?\nET\n", stream, flags=re.S)
    assert len(blocks) == len(spans) == 30 and all(re.fullmatch(rb"\nBT\n(?:[^()]*?)\nET\n", b, flags=re.S) for b in blocks)
    stripped = re.sub(rb"\nBT\n.*?\nET\n", b"\n", stream, flags=re.S)
    # the font-selection operators (text state only, no graphical effect) and the then unused font resource
    stripped = re.sub(rb"\n/F\d+ [0-9.]+ Tf(?=\n)", b"", stripped)
    assert b" Tf" not in stripped and b"BT" not in stripped.split(b"\n")
    src.update_stream(xref, stripped)
    res = src.xref_get_key(page.xref, "Resources")
    if res[0] == "xref":
        src.xref_set_key(int(res[1].split()[0]), "Font", "null")
    else:
        src.xref_set_key(page.xref, "Resources/Font", "null")
    out = HERE / "data" / "LP2A2_4_komir_lineart.pdf"
    src.save(out, garbage=3, deflate=True, no_new_id=True)
    kept = pymupdf.open(out).xref_stream(xref)
    assert kept == stripped
    chk = pymupdf.open(out)
    after = drawings(chk[0])
    remaining = chk[0].get_text().strip()
    assert remaining == "", remaining
    assert before == after, "vector paths changed"
    rec = {"schema": "NewMetacomp.G2.FA02B.KomirLineArt.v1", "sourceCommit": COMMIT, "sourcePath": PATH,
           "sourceSHA256": hashlib.sha256(raw).hexdigest(), "pageSize_pt": [page.rect.width, page.rect.height],
           "drawings": len(before), "drawingsIdenticalAfterTextRemoval": True, "textRemaining": remaining,
           "lineartSHA256": hashlib.sha256(out.read_bytes()).hexdigest(), "removedSpans": spans,
           "axisFrames_pt": {"a": [19.61, 7.98, 216.41, 204.78], "b": [250.61, 7.98, 447.41, 204.78]},
           "note": "frames from the drawn axis boxes; tick label centres of the original give 16.4 pt/mm (a) and "
                   "164 pt/mm (b), equal in x and y"}
    (HERE / "data" / "KOMIR_LINEART_CHECK.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: rec[k] for k in ("sourceSHA256", "drawings", "drawingsIdenticalAfterTextRemoval", "lineartSHA256")}, indent=1))


if __name__ == "__main__":
    main()
