# G2-LP2-B2.1 evidence (geometry only; HOLD_LP2B2_1_DESIGN; no S12 CAD, no mesh, no FEM)

Text evidence is sanitized: absolute local paths are replaced by placeholders, as recorded in each folder's `SANITIZATION.json`. Binary records (`.mat`, `.f64`) are only in the archive `NewMetacomp_G2_LP2B2_1_Design_20261129.zip` (two verified copies; record in `wp1/`).

| Folder | Content |
|---|---|
| `wp0/` | supplementary S11 closure archive record and its binding record; 16 archives on both devices; protected records (974 = 945 + 16 + 13; attempt 1 with a too-broad GO scan preserved); the frozen S12 candidates (`S12_CANDIDATES.json`) and their independent check; reduced records of Issue #85 and of the acceptance review |
| `wp1/` | analytic design records of the four targets (`DESIGN_RECORDS.json`: D13 fails for all four), their independent check with the tip-radius sweep, the geometry-only controls (v2 16/18 with two harness defects preserved; v3 18/18), the draft run of the independent check (uncommitted script, superseded) |
| `logs/` | every MATLAB script and log, pre-start checks (two refusals preserved), the design probe, the derivation, figure and publication scripts |
| `post/` | archive record (`c3e71e87…`, 94 members, two copies), final protected check (union 1001; attempt 1 preserved), final recheck of all 17 archives |
| `figures/` | Ukrainian figures: the four envelopes, the degenerate bank crossing at the polyline vertex, the tip-radius sweep |

Reading order:
1. The memo `docs/research/G2_LP2B2_1_DESIGN_MEMO_UA.md`.
2. The design record `matlab/g2/lp2b2/G2_LP2B2_1_PREREG_v1.json`.
3. `wp1/DESIGN_RECORDS.json` and `wp1/LP2B2_DESIGN_INDEPENDENT.json`.
4. `wp1/LP2B2_TESTS_v3.json`.
5. `wp0/`.

## v2 (LP2-B2.1-A1, asymmetric envelope; Issue #87)

| Folder | Content |
|---|---|
| `v2/controls/` | 19/19 controls (no S12 geometry, no mesh): asymmetric geometry and buffer validation, actual seeding (symmetric b = 1 mm fails, asymmetric passes) and CAD-only insertion on the S11 geometry, phase contract on the accepted soft1 and H S11 meshes with fixtures and fault injections. Run 1 crashed before writing (its empty folder `outputs/g2_lp2b2_1_v2/controls_v1` is preserved in the execution clone; empty folders cannot be ZIP members) |
| `v2/analysis/` | four-candidate analytic verification under preregistration v2a (`V2_ANALYSIS.json`: V2_DESIGN_READY) and its independent Python check (agreement <= 2.3e-12 mm). Attempt 1 crashed before any result (empty folder `analysis_v1` preserved in the execution clone), which led to amendment v2a |
| `v2/logs/` | scripts, MATLAB logs (attempt-1 logs preserved), pre-start checks, publisher |
| `v2/post/` | protected-record checks (attempt 1 with D: unplugged preserved; final union 1053), archive record (`NewMetacomp_G2_LP2B2_1_V2Design_20261129.zip` `5d70ab01…`, 16 members, two verified copies), recheck of all 18 archives |

Reading order: `docs/research/G2_LP2B2_1_V2_DESIGN_ADDENDUM_UA.md`, `matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2.json` and `..._v2a.json`, `v2/analysis/`, `v2/controls/`, `matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json` (pilot not released).
