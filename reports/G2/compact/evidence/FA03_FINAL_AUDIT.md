# G2-SR-FA03: final editorial closure audit

Scope: final editorial closure of the compact Ukrainian G2 report (`reports/G2/compact`). The starting commit is
`939276470229c4a906d65be40bfbd59aef5877b1`, the FA02B package that was scientifically accepted.

Constraints observed:
- No FEM solution, mesh generation, trajectory extension or new literature.
- No historical numerical record and no recorded classification was modified.
- No figure was redesigned or regenerated.

## FA03-01. Terminology and scope

| Item | Location | Before | After |
| --- | --- | --- | --- |
| 1 | 5.1 | «Для м’яких кілець він змінюється …» | «Для податливих кілець …» |
| 1 | 5.2 | «… м’якого кільця 2 та м’якого кільця 1.» | «… податливого кільця~2 та податливого кільця~1.» (non-breaking spaces stop a lone "1" on the last line) |
| 1 | 5.2 | «Для м’яких кілець енергетичні парні члени …» | «Для податливих кілець …» |
| 1 | 5.2 | «… для м’яких і жорстких кілець відповідно.» | «… для податливих і жорстких кілець …» |
| 2 | 6.3 | «домінування прямого матеріального внеску (П1) та …» | «(П1)» removed |
| 3 | Introduction, last paragraph | «характеристики опору руйнуванню матриці та межі» | «характеристики опору руйнуванню матриці, матеріалу кільцевої області та міжфазної межі» |
| 4 | Conclusion 1 | «не більше ніж на $5{,}08\cdot10^{-6}$» | «приблизно на $5{,}08\cdot10^{-6}$». The recorded maximum is 5.083156825014257e−6 (`A1_ANALYSIS.json`, PR #72). |

The identifiers soft1 and soft2 are unchanged. The process noun «пом’якшення» (softening) appears twice: once in the abstract and once in 5.2, at «Пом’якшення кільця 1 збільшує G …». It describes the operation of lowering the modulus, not the ring category, so it was left as is. No form of «м’які кільця» remains in the scientific text or in the figures.

## FA03-02. Mathematical definition of the numerical indicators

**Authority:** `matlab/g2/g2_m4b_attribution.m` at `923ef406349d75c5d7f7ed77f954cf36614b272d`. Each requested formula was checked against the code:

| Report formula | Implementation |
| --- | --- |
| Paired estimator variants | Columns of `Gv` and `THv`. The same combination `a` is evaluated with each variant in every case (`Qe = a*V`, lines 9–11 and 47). |
| $U_{\mathrm{prim}}(Q)=\max_{p\ne p_0}\lvert Q^{(p)}-Q^{(p_0)}\rvert$ | `U = max(abs(Qe(:,2:end)-Q),[],2)`. Column 1 is EDI 6×6 with q 0.4–2.6 mm (line 7). |
| Primary criterion $\lvert Q\rvert>2U_{\mathrm{prim}}$, signs of COD and EDI agree | `resP = abs(Q)>2*U & sign(Qcod)==sign(Q)` |
| $r_k=G_k/G_{\mathrm H}$, $d_k=\lvert G_k^{\mathrm{COD}}-G_k\rvert/G_k$ | `r = V(:,1)` with `V = Gv./Gv(1,:)`; `d = abs(raw(:,1)-raw(:,nE))./raw(:,1)` |
| $U_{\mathrm{cons}}(Q_G)=\sum_{k\ne\mathrm H}\lvert a_k\rvert r_kd_k+\lvert\sum_{k\ne\mathrm H}a_kr_k\rvert d_{\mathrm H}$, with sign agreement | `Uc = abs(a(:,nz))*(r(nz).*d(nz)) + abs(a(:,nz)*r(nz))*d(1)`; `resC = abs(Q)>Uc & sign(Qcod)==sign(Q)` |
| $U_{\mathrm{cons}}(Q_\theta)=\sum_k\lvert a_k\rvert\,\lvert\theta_k^{\mathrm{COD}}-\theta_k\rvert$, no sign condition | `Uc = abs(a)*abs(V(:,nE)-V(:,1))`; `resC = abs(Q)>Uc` |

**Placement:**
- **Section 4 (4.3):**
  - $Q$, $Q^{(p)}$ and $p_0$ are defined. The main estimator is EDI with the 6×6 Gauss rule and the main integration region $r_{\mathrm{in}}=0{,}4$ mm, $r_{\mathrm{out}}=2{,}6$ mm, citing subsection 3.4, where both are defined. The pairing of variants across configurations is stated.
  - The existing conservative formula for the single energy contrast is kept unchanged, now written $U_{\mathrm{cons}}(F_G)$, and the criteria are written with the argument.
  - A sentence states that some calculation series used additional series-specific safeguards, including the inherited lower bound on the primary indicator, and that the reported classifications follow the rules fixed for each series. The bound is the M3 floor of 1·10⁻⁵ on $U_{\mathrm{prim}}(F_G)$, applied in `run_g2_lp1_report_batch.m`.
  - Neither indicator is presented as a discretization-error bound or a confidence interval; the existing sentence saying so is kept.
- **Section 5.2:**
  - The block on linear combinations $Q_G$ and $Q_\theta$, $d_k$, both conservative indicators and both criteria was inserted after the definition of $I_{ij}$, $I_{123}$ and $\Phi_i$ (eq. 33), and before the first classified interaction values.
  - $U_{\mathrm{prim}}$ is not redefined; the criteria refer to the Section 4 definition.
  - One sentence notes that for a single contrast ($a_X=1$, $a_{\mathrm H}=-1$) the first expression reduces to the Section 4 formula. That is an algebraic identity, not a new claim.
- **Notation:** $a_k$, $r_k$ and $d_k$ are used only in this block. The radius $r$ elsewhere carries no index $k$, so there is no clash.

**Classifications:** no recorded classification was changed. The only numeric token removed from the scientific text is the "1" of «(П1)». The numbers added are the definitional constants 6×6, 0,4 mm, 2,6 mm, $p_0$, $a_X=1$, $a_{\mathrm H}=-1$, and the factor 2 in $2U_{\mathrm{prim}}$.

## FA03-03. Consistency checks

| Check | Result |
| --- | --- |
| Bibliography | 29 entries, 29 unique keys, all 29 cited; no citation without an entry. |
| Cross-references | 74 labels, none duplicated; 45 `\ref`/`\eqref`, none undefined; the final log reports no undefined references or citations. Table 4 (`tab:path-energy`) was the only table or figure never referenced; a reference was added in 7.2 at the sentence quoting its S11 value «−12,2363 %». |
| Notation | $U_{\mathrm{prim}}(\cdot)$ and $U_{\mathrm{cons}}(\cdot)$ now carry their argument in Sections 4 and 5.2. COD and EDI superscripts follow the existing $G^{\mathrm{COD}}$ form; indices are upright and variables italic. |
| Internal identifiers | A scan of main, notation, chapters and the TikZ figures for campaign IDs, PR or Issue numbers, hashes, «(П1)» and similar found nothing visible. The only hits are figure file names inside `\includegraphics`, which do not appear in the PDF. |
| Abstract, objective, results, conclusions | Consistent: 12 states from 25,4 to 69,4 mm; −12,24 % (stiff13) and +12,54 % (soft1) at S11; soft2 contrast near zero (−0,1419 %); compensation 2,6–5,4 % and 7–11 % at S4. |
| 48 states S0–S11 | `data/paths_S0_S11.csv`, all figure PDFs, figure data tables and the chapter 7 tables are unchanged. |
| FA02B conclusions | Unchanged. No figure, caption or number was modified. |
| Figure PDFs | The 15 standalone figure PDFs are byte-identical to `93927647` (SHA-256 compared). `figures/`, `data/`, `scripts/`, `references.bib` and `preamble.tex` have no diff. |

## FA03-04. Compilation and page inspection

**Build:** `Build-Report.ps1` (MiKTeX XeTeX 4.18, Biber 2.22) produced **45 pages A4**. The final log has no overfull boxes and no undefined references or citations. It has 5 mild underfull-box warnings, all present before FA03 (6 before).

**Typography:** STIX Two and `\setstretch{1.232}` are unchanged. The page count rose from 44 to 45 because of the added mathematics; the bibliography now ends on page 45.

**Inspection:** every page was rendered and inspected.
- Pages 20, 23 and 24, which hold the new Section 4 and 5.2 mathematics, were checked at higher resolution.
- The contents (pages 2–3) match the section numbering.
- Figures 1–16 sit next to their first references and were viewed at near-print resolution.
- The conclusions (pages 40–42) read correctly.
- The bibliography (pages 43–45) has 29 numbered entries with intact DOIs.
- The only defect found, a lone "1" on page 23, was fixed with non-breaking spaces.

## FA03-05. Publication

- One report-only commit on `report/g2-compact-20261129`, limited to `reports/G2/compact/`. The unrelated repository-root files were not included.
- New versioned release with `G2_compact_report_S11_UA_FINAL.pdf` and `G2_compact_report_S11_UA_FINAL_source.zip`. The earlier pre-release `g2-compact-report-s11-20261130` and its assets were kept.
- The commit SHA, the SHA-256 of the final PDF and ZIP, the release links and the result of the independent build from the ZIP are recorded in the PR #88 description and the release notes. A commit cannot contain the hashes of files derived from itself.

Stop status: **REVIEW_STOP_G2_SR_FINAL_ACCEPTANCE_READY**.
