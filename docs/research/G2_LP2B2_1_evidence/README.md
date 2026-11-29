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
