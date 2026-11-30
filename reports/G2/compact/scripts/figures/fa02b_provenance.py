"""FA02B: figure provenance manifest and final integrity checks of the 16 report figures.

Writes ../../evidence/FA02B_FIGURE_PROVENANCE.csv and ../../evidence/FA02B_FIGURE_CHECKS.json:
 * SHA-256 of every original figure (git 9c3c58f0, kept in evidence/fa02b_originals/) and of the revised file;
 * the program, inputs and source commit of the original and of the revised figure, the method
   (regenerated / reconstructed / re-lettered / edited) and the recorded data-equivalence result;
 * consistency of the MATLAB tables (data/*.csv) with data/MATLAB_DATA_INFO.json (segment and branch counts);
 * the fonts embedded in every revised PDF (STIX Two only) and the smallest text size at printed size.
Usage: python -P fa02b_provenance.py     (needs PyMuPDF)
"""
import csv
import hashlib
import json
import math
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
PKG = HERE.parents[1]                       # reports/G2/compact
FIG = PKG / "figures"
ORIG = PKG / "evidence" / "fa02b_originals"
DATA = HERE / "data"
P72 = "923ef406349d75c5d7f7ed77f954cf36614b272d"
S11 = "94b0f554c88bc7a61e1dc828dadbf0b5efb84c80"
BASE = "9c3c58f0ed27e2a65d790c07b709d02e8468b389"
PATHS = f"data/paths_S0_S11.csv (BASE {BASE[:8]}); LP2B1S11_HISTORIES.json and S11 audit at {S11[:8]}; S10 a1c04b1d; A3 5d794e12; BASE 00feb4c8"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def jload(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


J = jload("JSON_DATA_CHECK.json")
PD = jload("PATH_DATA_CHECK.json")
K = jload("KOMIR_LINEART_CHECK.json")
M = jload("MATLAB_DATA_INFO.json")


def segments(name):
    """number of segments in a nan-separated x,y table"""
    rows = (DATA / name).read_text(encoding="utf-8").splitlines()[1:]
    n, run = 0, 0
    for r in rows:
        if r.startswith("nan"):
            n += run > 0
            run = 0
        else:
            run += 1
    return n + (run > 0)


# ---------------------------------------------------------------- MATLAB table checks
mchk = {"fig5": [], "fig9": {}}
for lv in M["fig5"]:
    e = segments(f"a1_mesh_m{lv['m']}.csv")
    mchk["fig5"].append({"m": lv["m"], "edgesInfo": lv["edges"], "edgesTable": e, "T3": lv["T3"], "h1_mm": lv["h1_mm"],
                         "h1_label": f"{lv['h1_mm']:.5f}".replace(".", ",")})
    assert e == lv["edges"]
labels = {0: ("0,04167", 29063), 3: ("0,02577", 29837), 6: ("0,01594", 30611), 9: ("0,00986", 31385)}
for c in mchk["fig5"]:
    assert (c["h1_label"], c["T3"]) == labels[c["m"]], c          # the values printed by the original figure
f9 = M["fig9"]
mchk["fig9"] = {"compressionSegments": segments("g1_glyph_compression.csv"), "tensionSegments": segments("g1_glyph_tension.csv"),
                "trajectoryBranches": segments("g1_trajectories.csv"), "info": {k: f9[k] for k in
                ("glyphs", "compressionDominated", "tensionDominated", "trajectories", "halfLength_mm")},
                "reproducedEvidenceSHA256": "24dd4663b625ea72b8a635ca1a4bbf85074e6830f693c44e33a210db1f62249e",
                "committedEvidence": f"{P72[:8]}:docs/research/G2_G1_evidence/G1_FIELD_EVIDENCE.json",
                "reproducedEvidenceByteIdentical": True,
                "note": "g1_field_analysis.m of PR #72 re-run by fa02b_matlab_data.m on the saved displacements; "
                        "its G1_FIELD_EVIDENCE.json is byte-identical to the committed file (7216 numbers, 0 differences)"}
assert mchk["fig9"]["compressionSegments"] == f9["compressionDominated"] == 1042
assert mchk["fig9"]["tensionSegments"] == f9["tensionDominated"] == 526
assert mchk["fig9"]["trajectoryBranches"] == f9["trajectories"] == 6

# ---------------------------------------------------------------- figure table
fig6 = J["fig6"]; fig10 = J["fig10"]
R = [
 (1, "F02_geometriia_zadachi.pdf", f"scripts/report/g2_prelim/g2_prelim_figures_a.m + g2_prelim_fig_common.m ({P72[:8]})",
  "geometry constants of the model problem", "src/F02_geometriia_zadachi.tex", "-", "regenerated",
  "all coordinates and dimensions are the constants of g2_prelim_fig_common.m (plate 508 x 203.2, holes R 6.35, rings R 19.05, initial cut 25.4 mm, supports, load point); dimension values unchanged"),
 (2, "initial_architectures.tex", f"TikZ in reports/G2/compact/figures ({BASE[:8]})", "-", "figures/initial_architectures.tex (edited in place)", "-",
  "edited", "geometry and material assignment unchanged; only the font size (scriptsize -> small) and the typewriter case names changed"),
 (3, "F03_zony_bilia_vershyny.pdf", f"scripts/report/g2_prelim/g2_prelim_figures_b.m F03 ({P72[:8]})",
  "near-tip protocol constants", "src/F03_zony_bilia_vershyny.tex", "-", "regenerated",
  "radii 15, 3.0, 3.3, 0.4-2.6, 0.833, 0.0417 mm and COD window 0.1-1.5 mm identical to the original program"),
 (4, "LP2A2_4_komir_UA.pdf", f"scripts/g2/lp2a2/lp2a2_figures.m ({P72[:8]}); mesh never saved",
  f"original PDF {BASE[:8]}:reports/G2/compact/figures/LP2A2_4_komir_UA.pdf", "fa02b_komir_lineart.py + src/LP2A2_4_komir_UA.tex",
  "data/LP2A2_4_komir_lineart.pdf; data/KOMIR_LINEART_CHECK.json", "re-lettered",
  f"{K['drawings']} vector drawings identical after removal of the {len(K['removedSpans'])} text objects; regeneration would require mesh generation (not authorized)"),
 (5, "A1_tip_mesh_levels_compact_UA.pdf", f"scripts/report/g2_a1_report_figures.m F1 ({P72[:8]}), title removed editorially at {BASE[:8]}",
  "outputs/g2_lp1_matrix_paths_v1/run_20261122_lp1_v1/H/S4/MESH.mat; outputs/g2_a1_geometry_v1/H/B{3,6,9}/MESH.mat (SHA-256 in MATLAB_DATA_INFO.json)",
  "fa02b_matlab_data.m + src/A1_tip_mesh_levels_compact_UA.tex", "data/a1_mesh_m{0,3,6,9}.csv; data/MATLAB_DATA_INFO.json", "regenerated",
  "h1 and T3 equal the values printed by the original (0,04167/29063; 0,02577/29837; 0,01594/30611; 0,00986/31385); edge counts of the tables equal the export record; saved meshes only"),
 (6, "A1_F5_FG_robustness_UA.pdf", f"scripts/report/g2_a1_report_figures.m F5 ({P72[:8]})",
  "matlab/g2/evidence/a1_campaign_20261122/campaign/A1_ANALYSIS.json", "fa02b_json_data.py + src/A1_F5_FG_robustness_UA.tex",
  "data/a1_fg_bars.csv; data/a1_fg_change.csv", "regenerated",
  f"max |F_G(m=9) - F_G(m=0)| = {fig6['maxAbsChange_FG']:.4g} (text: 5,08e-6); h1 and T3 as in figure 5"),
 (7, "M2_UA_contrast.tex", f"TikZ in reports/G2/compact/figures ({BASE[:8]}; local S2alt correction preserved)", "-",
  "figures/M2_UA_contrast.tex (edited in place)", "-", "edited",
  "all coordinates and values unchanged; font sizes, 'pidatlyvi' terminology; the local S2alt legend correction kept"),
 (8, "F06_1_vnesky_kilets.pdf", f"scripts/report/g2_prelim/g2_prelim_figures_b.m F06.1 ({P72[:8]})",
  "matlab/g2/evidence/m4b_20261121/analysis/cases_16_logical.csv", "fa02b_json_data.py + src/F06_1_vnesky_kilets.tex",
  "data/m4b_bars.csv; data/m4b_labels_*.tex", "regenerated", "8 single-ring and combined contrasts F_G and F_theta read from the M4.B table; labels rounded as in the original"),
 (9, "G1_1_napriamy_stysku_UA.pdf", f"scripts/g2/m5/g1/g1_figures.m G1-1 ({P72[:8]}); G1_FIGDATA.mat not preserved",
  "saved M4.B homogeneous S2 displacements via g1_field_analysis.m (PR #72, unchanged)", "fa02b_matlab_data.m + src/G1_1_napriamy_stysku_UA.tex",
  "data/g1_glyph_*.csv; data/g1_trajectories.csv; data/g1_crack.csv", "regenerated",
  "reproduced G1_FIELD_EVIDENCE.json byte-identical to the committed file; 1042 + 526 glyphs and 6 field-line branches as in the export record; no solve"),
 (10, "G1_5_energii_kilets_UA.pdf", f"scripts/g2/m5/g1/g1_figures.m G1-5 ({P72[:8]})",
  "docs/research/G2_G1_evidence/G1_FIELD_EVIDENCE.json", "fa02b_json_data.py + src/G1_5_energii_kilets_UA.tex",
  "data/g1_ring_energy.csv; data/g1_single_*.csv; data/g1_arch_*.csv", "regenerated",
  f"{fig10['comparisons']} comparisons ({fig10['singleRing']} single-ring + {fig10['architecture']} architecture), signs agree in {fig10['signsAgree']}; the original plotted {fig10['plottedInOriginalPDF']} (family M4B only); ring energies at S4 +26,34/-18,99/+9,19 %"),
 (11, "F07_1_rozklad_S4.pdf", f"scripts/report/g2_prelim/g2_prelim_figures_b.m F07.1 ({P72[:8]})",
  "docs/research/G2_M5_X6_evidence/campaign_20261125/M5X6_ANALYSIS.json", "fa02b_json_data.py + src/F07_1_rozklad_S4.tex",
  "data/x6_decomposition.csv; data/x6_labels_*.tex", "regenerated", "F_m, F_p, F_i, F_tot of the three architectures agree with Table 3 of chapter 6"),
 (12, "paths_S11.pdf", f"reports/G2/compact/scripts/prepare-path-figures.py ({BASE[:8]})", PATHS, "fa02b_path_data.py + src/paths_S11.tex",
  "data/path_poly_*.csv", "regenerated", ""),
 (13, "energy_S11.pdf", f"reports/G2/compact/scripts/prepare-path-figures.py ({BASE[:8]})", PATHS, "fa02b_path_data.py + src/energy_S11.tex",
  "data/path_*.csv", "regenerated", ""),
 (13, "LP2B1S11_F_G_ua.pdf", f"docs/research/G2_LP2B1S11_evidence/campaign/logs/s11_figures.m ({S11[:8]}); not runnable without the campaign state tree", PATHS,
  "fa02b_path_data.py + src/LP2B1S11_F_G_ua.tex", "data/path_*.csv; data/path_increments_*.csv", "reconstructed", ""),
 (14, "sif_S11.pdf", f"reports/G2/compact/scripts/prepare-path-figures.py ({BASE[:8]})", PATHS, "fa02b_path_data.py + src/sif_S11.tex",
  "data/path_*.csv", "regenerated", ""),
 (15, "offset_mts_S11.pdf", f"reports/G2/compact/scripts/prepare-path-figures.py ({BASE[:8]})", PATHS, "fa02b_path_data.py + src/offset_mts_S11.tex",
  "data/path_*.csv", "regenerated", ""),
 (16, "distances_S11.pdf", f"reports/G2/compact/scripts/prepare-path-figures.py ({BASE[:8]})", PATHS, "fa02b_path_data.py + src/distances_S11.tex",
  "data/path_*.csv", "regenerated", ""),
]
pathEq = (f"48 states re-read from the histories; regenerated table equals data/paths_S0_S11.csv to {PD['maxRelativeFieldDifference']:.2g} "
          f"(relative, 2 fields in the last digit); S11 audit: F_G and per-step change identical (max abs diff 0), "
          f"{PD['contrastTransitionsChecked']} transitions checked")

rows, fonts = [], {}
for fig, name, oprog, inputs, rprog, tables, method, eq in R:
    o, r = ORIG / name, FIG / name
    rec = {"figure": fig, "file": f"figures/{name}", "original_program": oprog, "inputs": inputs, "revised_program": rprog,
           "plotting_tables": tables, "method": method, "original_sha256": sha(o), "revised_sha256": sha(r),
           "data_equivalence": eq or pathEq}
    rows.append(rec)
    if name.endswith(".pdf"):
        d = pymupdf.open(r)
        p = d[0]
        fn = sorted({f[3] for f in p.get_fonts()})
        spans = [s for b in p.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if s["text"].strip()]
        sizes = [s["size"] for s in spans]
        tsz = [s["size"] for s in spans if "STIXTwoText" in s["font"]]
        msz = [s["size"] for s in spans if "STIXTwoMath" in s["font"]]
        fonts[name] = {"fonts": fn, "minTextSize_pt": round(min(sizes), 2), "maxTextSize_pt": round(max(sizes), 2),
                       "minTextFontSize_pt": round(min(tsz), 2) if tsz else None,
                       "minMathFontSize_pt": round(min(msz), 2) if msz else None,
                       "note": "sizes below 10.95 pt are math sub- and superscripts (script size of 12 pt and 10.95 pt text)",
                       "width_mm": round(p.rect.width / 72 * 25.4, 2), "height_mm": round(p.rect.height / 72 * 25.4, 2)}
        assert all("STIXTwo" in f for f in fn), (name, fn)
        small = sorted({s["text"] for s in spans if s["size"] < 10.9})
        fonts[name]["spansBelow10p9pt"] = small
        assert all(len(t.strip()) <= 3 for t in small), (name, small)   # only sub-/superscript indices

out = PKG / "evidence" / "FA02B_FIGURE_PROVENANCE.csv"
with out.open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
chk = {"schema": "NewMetacomp.G2.FA02B.FigureChecks.v1", "matlabTables": mchk, "typography": fonts,
       "jsonDataCheck": "scripts/figures/data/JSON_DATA_CHECK.json", "pathDataCheck": "scripts/figures/data/PATH_DATA_CHECK.json",
       "komirLineArtCheck": "scripts/figures/data/KOMIR_LINEART_CHECK.json"}
(PKG / "evidence" / "FA02B_FIGURE_CHECKS.json").write_text(json.dumps(chk, indent=1, ensure_ascii=False), encoding="utf-8")
for n, f in fonts.items():
    print(f"{n:38s} {f['width_mm']:7.2f} x {f['height_mm']:6.2f} mm  all {f['minTextSize_pt']}-{f['maxTextSize_pt']} pt  "
          f"text font min {f['minTextFontSize_pt']}  math min {f['minMathFontSize_pt']}")
print("rows", len(rows), "->", out)
