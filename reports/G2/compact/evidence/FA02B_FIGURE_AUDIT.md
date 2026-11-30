# G2-SR-FA02B: figure harmonization audit

Scope: the 16 numbered figures of the compact Ukrainian G2 report (`reports/G2/compact`, starting commit
`9c3c58f0ed27e2a65d790c07b709d02e8468b389`). The figures were harmonized for typography, terminology, notation,
palette and readability. **No numerical result was changed.** No FEM solution, trajectory increment or mesh
generation was run, and no historical calculation record was modified. Every plotted number comes from committed
evidence or from saved meshes and saved displacement fields. Values were never read off plotted curves.

Companion files:
- `FA02B_FIGURE_PROVENANCE.csv`: one row per figure file, with the original and revised programs, inputs, method,
  SHA-256 before and after, and the data-equivalence result.
- `FA02B_FIGURE_CHECKS.json`: MATLAB-table counts and fonts and text sizes of every revised PDF.
- `FA02B_CONTACT_SHEET.pdf`: before and after, one page per figure, vector.
- `fa02b_originals/`: the 15 original PDFs and the TikZ originals.

## 1. Method

| Method | Figures | Meaning |
| --- | --- | --- |
| regenerated | 1, 3, 5, 6, 8, 9, 10, 11, 12, 13(а), 14, 15, 16 | New XeLaTeX + pgfplots source drawing the original data: committed evidence, saved meshes or saved fields, read by a pinned data script. |
| reconstructed | 13(б, в) | The original MATLAB program (`s11_figures.m`) needs the campaign state tree, which this package does not carry. The panels were rebuilt from the verified S0–S11 histories, which hold the same quantities. |
| re-lettered | 4 | The vector line art is kept byte for byte and only the lettering is new (see 3.1). |
| edited | 2, 7 | TikZ sources compiled with the report, edited in place. |

Every regenerated figure is a standalone document compiled at its final printed width (`\makebox` of the include
width: 157,70 / 156,04 / 144,42 mm), so the LaTeX scale is 1 and the font sizes in the PDF are the sizes on the page.

## 2. Integrity checks (plotting arrays against authoritative data)

| Fig. | Check | Result |
| --- | --- | --- |
| 1 | Coordinates and dimensions against `g2_prelim_fig_common.m` (PR #72) | identical constants |
| 3 | Zone radii and COD window against `g2_prelim_figures_b.m` F03 | identical constants |
| 4 | Vector drawings of the original PDF before and after removal of the 30 text objects (PyMuPDF, coordinates to 1e-6 pt) | 4350 of 4350 identical; content stream identical apart from the text blocks |
| 5 | Saved meshes (SHA-256 recorded): h₁ and T3 count against the values printed by the original figure | 0,04167/29 063; 0,02577/29 837; 0,01594/30 611; 0,00986/31 385, all equal; table edge counts equal the export record |
| 6 | `A1_ANALYSIS.json`: max \|F_G(m=9) − F_G(m=0)\| | 5,083·10⁻⁶ (text: 5,08·10⁻⁶) |
| 7 | TikZ coordinates | unchanged (font and wording edits only) |
| 8 | M4.B `cases_16_logical.csv`: 8 values each of F_G and F_θ; labels with the original rounding rule | equal |
| 9 | `g1_field_analysis.m` (PR #72, unchanged) re-run on the saved displacements; the reproduced `G1_FIELD_EVIDENCE.json` compared with the committed file | byte-identical (SHA-256 24dd4663…; 7216 numbers, 0 differences); 1042 + 526 glyphs and 6 field-line branches as recorded |
| 10 | `G1_FIELD_EVIDENCE.json`: first-order comparisons, signs, and ring energies at S4 | 21 comparisons, signs agree in 21; +26,34 / −18,99 / +9,19 % |
| 11 | `M5X6_ANALYSIS.json` decomposition against Table 3 of chapter 6 | equal to the 4 decimals of the table |
| 12–16 | `fa02b_path_data.py` re-reads the 48 states from the pinned histories and compares them with `data/paths_S0_S11.csv` and with the S11 audit evolution | max relative difference 1,9·10⁻¹⁶ (2 fields in the last digit); F_G and per-step change identical (difference 0); 33 transitions checked; 11 transitions per history in 13(в); S11: +12,543 %, −12,236 %, −0,142 % |

The data scripts write their own check records (`scripts/figures/data/*_CHECK.json`, `MATLAB_DATA_INFO.json`).

## 3. Figure by figure

### Figure 1: geometry (`F02_geometriia_zadachi.pdf`)
- **Before:** Times New Roman. Small dimension text, 8,2–9,3 pt on the page.
- **After:** redrawn to true scale from the original constants in STIX Two, with dimension text at 10,95 pt. The upright subscripts are R_о and R_к. The crack label was moved clear of the plate edge.

### Figure 2: configurations (`initial_architectures.tex`)
- **Before:** the case names were set in typewriter type, and the labels were `\scriptsize`.
- **After:** labels are `\small` and the case names are in the text font. The geometry and material colours are unchanged.

### Figure 3: near-tip zones (`F03_zony_bilia_vershyny.pdf`)
- **Before:** Times New Roman at 7,1–9,0 pt.
- **After:** redrawn to scale in STIX Two. The panels are (а) and (б), and the key is a two-column table.
- **Wording:** «вікно COD», «область q», «напрямна область» and «комір» follow the methods chapter.

### Figure 4: core, collar and bank entry (`LP2A2_4_komir_UA.pdf`)
- **Before:** the mesh was generated inside `lp2a2_figures.m` and never saved. The labels were in Arial at 6,6–7,8 pt. The internal identifier p010 appeared in the panel heading.
- **Blocker (documented):** regenerating the figure would require a new mesh generation, which FA02B does not authorize.
- **Correction:**
  - `fa02b_komir_lineart.py` removes only the BT…ET text objects, the Tf operators and the font resource. Every vector path is left untouched (4350 identical drawings).
  - New lettering is set at the original tick positions. Those positions come from a calibration of the original tick-label centres: 16,4 pt/mm in panel (а) and 164 pt/mm in panel (б), equal in x and y. The calibration is recorded in `KOMIR_LINEART_CHECK.json`.
  - The panel headings are meaningful and have no internal identifiers, and the numbers use decimal commas.
  - Panel (б) was moved sideways to give its tick labels room. The magnification and equal scaling are unchanged.

### Figure 5: tip mesh levels (`A1_tip_mesh_levels_compact_UA.pdf`)
- **Before:** MATLAB Arial. The working copy's title had been removed editorially (VERIFICATION_UA.md), and the axis labels said «(уздовж дотичної)».
- **After:**
  - The meshes are drawn from the saved T3 meshes in the local tip frame, with the same triangle selection as the original program (centroid within 1,05 × 0,6 mm).
  - There are four equal-scale ±0,6 mm panels, (а)–(г). Each heading reads «m = k: h₁ = … мм / трикутників T3: N».
  - The figure has no A1/B0/B3/B6/B9 labels.

### Figure 6: A1 contrasts and sensitivity (`A1_F5_FG_robustness_UA.pdf`)
- **Before:** Arial at 6,8–9,1 pt. The case labels read «жорсткі {1,3}» and «м’яке {2}».
- **After:**
  - The cases are named stiff13, soft2 and soft1. Levels m = 0, 3, 6, 9 keep their grey shades, and every count and value is kept.
  - The axis label is «Перший радіальний крок h₁, мм». The m labels sit at their h₁ positions.

### Figure 7: contrasts on the common path (`M2_UA_contrast.tex`)
- The local S2alt correction («Ромби: альтернативна сітка S2») is preserved.
- **Edits:**
  - 13 × `\scriptsize` became `\small`.
  - «М’які кільця» became «податливі кільця», and «Жорсткі кільця» became «жорсткі кільця».
  - The axis label is `\normalsize`.
- ±U_cons is described only as a bar («відрізки»), never as a confidence interval.

### Figure 8: single-ring and combined effects (`F06_1_vnesky_kilets.pdf`)
- **After:**
  - Times New Roman was replaced by STIX Two, and «м’які кільця» by «податливі кільця (λ = 0,5)».
  - The panel headings are «енергетичний контраст F_G» and «напрямний ефект F_θ».
  - Value labels are explicit nodes with the original rounding: 2 decimals, and no sign when a value rounds to zero.

### Figure 9: σ₂ directions (`G1_1_napriamy_stysku_UA.pdf`)
- **Before:**
  - `G1_FIGDATA.mat` is not preserved.
  - The annotation «Джерело: M4.B CASE_none (… сітка 9269be43…)» appeared, and the labels were in Arial at 6,1–9,0 pt.
  - The legend used the symbol ξ, which the text does not define.
- **After:**
  - The field is the one reconstructed by the unchanged PR #72 program from the saved displacements; its evidence is byte-identical to the committed record. The selection and the 3 mm glyph half-length are those of `g1_figures.m`.
  - The annotation is removed; the caption already says «однорідна пластина S2». The plate window and scale match Figure 12(а).
  - The legend defines σ₂ and gives the seed distances in words («70, 150 і 230 мм від опори»).
  - Ring numbers are placed clear of the field lines. A white label box covers at most a few glyphs.

### Figure 10: first-order sensitivity (`G1_5_energii_kilets_UA.pdf`)
- **Before:**
  - «LP1 H» and «M4.B» appeared in the panel titles, and the labels were Arial at 5,9–8,1 pt.
  - **Discrepancy:** the original plotted **15** points (family M4B only: 6 single-ring and 9 architecture points). The text cites **21** comparisons.
- **After:**
  - The 6 single-ring comparisons on the alternative exterior mesh (family R1), from the same committed JSON, are added. All 21 are plotted.
  - The key separates single-ring S2 cases on the main and alternative exterior meshes (circle, plus, square, cross) from the architectures on their own trajectories (triangles and diamonds). S0 points are filled; S2 and S4 points are open, since those include geometric effects.
  - The diagonal is kept and labelled. The left panel is titled «однорідна пластина на власній траєкторії», and the notation is 𝒲_H, 𝒲_k^H, λ_k and η_k.
  - The figure does not call the 21 comparisons independent validations.

### Figure 11: decomposition at S4 (`F07_1_rozklad_S4.pdf`)
- **Terms:** «матеріальний внесок» F_m, «геометричний внесок» F_p, «взаємодія» F_i and «повний ефект» F_tot.
- **Units:** the y-labels distinguish «Внески в F_G, %» from «Внески в F_θ, град».
- Value labels are vertical with the original rounding, and the values agree with Table 3.

### Figure 12: paths (`paths_S11.pdf`)
- **After:**
  - Both panels have exactly equal x and y scales. The full initial cut is drawn from the mouth (101,6; 0), followed by the 12 accepted tips S0–S11 and nothing beyond S11.
  - Panel (б) is an enlarged view of ring 1, and its markers show the accepted tips.

### Figure 13: energy (`energy_S11.pdf` and `LP2B1S11_F_G_ua.pdf`)
- **Before:**
  - Panel (а) was Matplotlib (Libertinus and DejaVu).
  - Panels (б) and (в) were the MATLAB S11 campaign export. They had Arial bold titles, decimal points («+12.543 %»), E_к/E_м notation, and a separate marker «soft1 S11 (новий розв’язок, 0.40 мм)».
- **After:**
  - The three panels show G; F_G with end labels +12,543 % and −12,236 % and legend notation λ_i; and the per-step change in percentage points at the step midpoints.
  - The soft1 S11 state is an ordinary point of its series.
  - Each history has 12 states and 11 transitions, 48 states in total.

### Figure 14: SIF (`sif_S11.pdf`)
- Values are signed, with upright indices K_I and K_II and the unit «10⁻³ МПа√мм».
- Each panel has its own vertical scale.

### Figure 15: offset and angle (`offset_mts_S11.pdf`)
- **Labels:** «Бічне зміщення відносно H, мм» and «Локальний кут приросту θ, град», on the shared axis «Довжина тріщини s, мм».
- **Data:** offsets cover S0–S11 and angles S1–S11 only; the S0 angles are given in the text.
- H, the reference with offset 0 by definition, is drawn in its standard style, so the legend matches panel (б).

### Figure 16: distances (`distances_S11.pdf`)
- **(а)** Distance to the nominal contour of ring 1. **(б)** Distance to the nearest active interface: ring 1 for stiff13 and soft1, ring 2 for soft2, as noted in the panel.
- H has no active interface and appears only in (а).
- No forecast is drawn.

## 4. Harmonization rules applied

- **Language and terms:**
  - All lettering is Ukrainian, with «податливі» instead of «м’які».
  - The identifiers kept are H, stiff13, soft2, soft1, S0–S11, T3, T6, COD and EDI.
  - All campaign identifiers and hashes were removed from the figures: M4.B, LP1, CASE_none, p010, 9269be43, A1/B-levels and «новий розв’язок».
- **Fonts:**
  - Every revised PDF embeds only STIX Two Text and STIX Two Math, the report fonts, checked by `fa02b_provenance.py`.
  - Axis labels are 12 pt; tick labels, keys and value labels 10,95 pt.
  - The only smaller glyphs are math sub- and superscripts. Every span below 10,9 pt is an index of at most three characters, as checked.
  - Before FA02B, effective text sizes on the page went down to 5,9 pt (Figure 10), 6,1 pt (Figure 9) and 6,6 pt (Figure 4).
- **Notation:** variables are italic and descriptive indices upright (R_о, R_к, K_I, K_II, 𝒲_H, G_H). Numbers use decimal commas and the true minus sign.
- **Palette:**
  - Each architecture has one colour, line style and marker in Figures 12–16: H black, solid, circle; stiff13 red, dashed, triangle; soft2 blue, dash-dot, square; soft1 green, dotted, diamond.
  - Stiff is red and compliant blue, matching the material colours of Figures 2, 7 and 8 and the PR #72 convention.
  - The previous Figures 12–16 had stiff13 blue and soft1 red, the reverse.
  - Line style and marker keep the curves distinguishable in greyscale.
- **Panel labels:** (а), (б), (в), (г), placed outside the data area.

## 5. Limitations and open points

1. **Figure 4** is not a regeneration. Its line art is the original vector graphic, because the mesh was never saved and regenerating it would require mesh generation. The lettering is new.
2. **Figure 13(б, в)** is reconstructed from the verified histories, not produced by the original campaign program, because the campaign state tree is not in the package. The plotted values are the audited ones (difference 0).
3. **Figure 10** shows 21 comparisons where the original figure showed 15. The six added points were already in the committed evidence and in the text.
4. **Figures 5 and 9** need, for regeneration of their tables, the saved meshes and displacement records of the execution clone (`outputs/`) and MATLAB R2023a. The tables themselves are committed, so building the figures needs only XeLaTeX.
5. The chapter text, which is investigator text and outside FA02B, still uses «м’яких»/«м’якого» in four places in section 5.2. The figures use «податливі». This is left to the editor.
6. `scripts/prepare-path-figures.py` from the previous edition now writes its Matplotlib drawings to `build/legacy_figures/`, so it can no longer overwrite the FA02B figures. Its CSV output is unchanged.
7. Captions were not edited, except where an investigator edit already existed. The figure content was checked against every caption.
