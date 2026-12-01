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

## v2pilot (LP2-B2.1-WP2 geometry pilot; HOLD_LP2B2_1_V2_PILOT_H_EXCEPTION)

`v2pilot/` holds the release assignment, the execution manifest and amendment 1, the preflight, the H attempt and its calls (`H_PILOT_CALLS.json`: 0 generateMesh), the HOLD record, the HOLD archive record (`6dc23833…`, 45 members), the protected and archive checks, and the sanitized drivers and logs. Read it with `docs/research/G2_LP2B2_1_V2_PILOT_HOLD_UA.md`.

## v2b (LP2-B2.1-WP2-R1 initialization recovery; REVIEW_STOP_LP2B2_1_V2B_RECOVERY_READY; pilot not released)

| Path | Content |
|---|---|
| `v2b/RECOVERY_ASSIGNMENT.md` | the investigator assignment, verbatim |
| `v2b/controls/` | regression controls C1 (missing path reproduced and rejected), C2 (corrected initialization resolves the pinned file), C3 (competing vendor rejected by the unchanged guard), C4 run 2 (protected block on the accepted soft1 S11 polyline: 12/12 gates, 2788 + 128 T3, topology and coordinates equal to S11). All 0 generateMesh, decsg, geometryFromEdges, exterior, join and solver calls (MATLAB profiler) |
| `v2b/readiness_replay/` | clean-session replay: 76/76 design gates, 36/36 seed checks, 19/19 controls, 64 checks, frozen polylines, call graph of `g2_lp2b2v2b_pilot` |
| `v2b/*.m`, `v2b/*.log`, `v2b/logs/` | drivers, MATLAB logs (C4 run 1 harness failure preserved), pre-start checks (refusal with D: unplugged preserved); `s_pilot_v2b_template.m` is the prospective retry driver and was NOT run |
| `v2b/V2B_*` | protected checks (union 1127 = 1053 + 20 HOLD outputs + 33 WP2 evidence files + new v2b pins), archive record (`NewMetacomp_G2_LP2B2_1_V2B_Recovery_20261129.zip`, `6e016fa8…`, 32 members, two copies), recheck of all 20 archives |

Reading order: `docs/research/G2_LP2B2_1_V2B_RECOVERY_UA.md`, `matlab/g2/lp2b2v2b/` (initialization, derived entry point, control program), `scripts/g2/lp2b2v2b/` (derivation, protected checker, readiness builder), `matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json`.

## r2 (LP2-B2.1-WP2-R2 renewed geometry pilot; HOLD_LP2B2_1_V2B_PILOT_H_RING1_INTERFACE)

| Path | Content |
|---|---|
| `r2/RELEASE_ASSIGNMENT.md`, `r2/PILOT_MANIFEST.json` | the investigator release (verbatim) and the execution manifest committed before the first S12 geometry (`88dcfbc`) |
| `r2/preflight/`, `r2/PILOT_*_PRE.json`, `r2/AUDIT_CONTROL_S11.json` | preflight: main record (pins, budget, replays, call graph, dry run), v2b initialization controls C1-C4 reproduced, protected 1127, 20 archives, audit software control |
| `r2/drivers/`, `r2/DRIVERS.json`, `r2/make_drivers.py` | the four drivers instantiated from the pinned template (three placeholders), the profiler-detail wrappers, all MATLAB scripts and logs |
| `r2/pilot/` | H attempt record, calls, profiler detail, raw-export index (binary arrays only in the archive) |
| `r2/post/` | independent audit, acceptance record (HOLD: MATLAB 58/64, audit R), protected check after H, ring-1 diagnosis (superseded first fit preserved), HOLD record, archive record (`2b239bbf…`, 102 members) |
| `r2/figures/` | Ukrainian diagnostic figures of the H mesh |
| `r2/logs/` | pre-start checks |

Reading order: `docs/research/G2_LP2B2_1_V2B_PILOT_MEMO_UA.md`, `r2/post/PILOT_HOLD_RECORD.json`, `r2/post/ACCEPT_H.json`, `r2/PILOT_MANIFEST.json`.

## r3a (LP2-B2.1-WP2-R3A interface-discretization design; REVIEW_STOP_LP2B2_1_INTERFACE_DESIGN_REVIEW; zero new meshes)

| Path | Content |
|---|---|
| `r3a/DESIGN_ASSIGNMENT.md` | the investigator assignment, verbatim |
| `r3a/INTERFACE_AUDIT.json`, `r3a/export/` | audit of the four accepted S11 parent interfaces and the failed H S12 mesh (canonical 76-gon, per-quadrant segment counts, sector attribution, centroid, ownership, dependency classification); export index (binary arrays only in the archive) |
| `r3a/V2C_SOFTWARE_CONTROLS.json`, `r3a/V2C_INTERFACE_VERIFY_CONTROLS.json` | MATLAB and independent Python software controls of the prospective v2c modules (no decsg, no geometryFromEdges, no generateMesh) |
| `r3a/*.m`, `r3a/*.log`, `r3a/logs/` | MATLAB scripts, logs, pre-start checks |
| `r3a/post/`, `r3a/final/` | archive record, protection and archive checks |

Reading order: `docs/research/G2_LP2B2_1_V2C_INTERFACE_MEMO_UA.md`, `matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_DESIGN.json`, `r3a/INTERFACE_AUDIT.json`, `r3a/V2C_SOFTWARE_CONTROLS.json`.

## r3b (LP2-B2.1-WP2-R3B v2c implementation and experiment readiness; REVIEW_STOP_LP2B2_1_V2C_EXPERIMENT_READY; zero CAD, zero meshes)

| Path | Content |
|---|---|
| `r3b/READINESS_ASSIGNMENT.md`, `r3b/SOURCE_DIFFS.md` | the investigator assignment (verbatim); unified source differences of the derived v2c exterior, join, pilot and the corrected audit |
| `r3b/controls/` | MATLAB software qualification run 3 (PASS), run 2 preserved (harness empty-cell comparison defect), static call graphs of the evalc-invoked v2c functions |
| `r3b/V2C_R3B_PY_CONTROLS.json`, `r3b/V2C_R3B_ACCEPT_SELFTEST.json`, `r3b/INTERFACE_AUDIT_v2.json` | independent Python verifier controls, acceptance-script self-test (synthetic), corrected interface audit; pre-commit drafts preserved |
| `r3b/drivers/`, `r3b/logs/` | MATLAB scripts and logs (runs 1 and 2 preserved), pre-start checks (two refusals preserved) |
| `r3b/post/`, `r3b/final/` | archive record, protection and archive checks |

Reading order: `docs/research/G2_LP2B2_1_V2C_READINESS_UA.md`, `matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json`, `r3b/SOURCE_DIFFS.md`, `r3b/controls/V2C_R3B_SOFTWARE_CONTROLS.json`.

## r3c (LP2-B2.1-WP2-R3C controlled v2c interface experiment; HOLD_LP2B2_1_V2C_E2_GLOBAL_NEIGHBOR_RATIO; 2 meshes, cumulative 3 of 4)

| Path | Content |
|---|---|
| `r3c/RELEASE_ASSIGNMENT.md`, `r3c/EXPERIMENT_MANIFEST.json`, `r3c/DRIVERS.json` | the release (verbatim), the execution manifest committed before E0 (`39257f5`), the three drivers |
| `r3c/SUPPLEMENT_SELFTEST.json`, `r3c/preflight/` | zero-mesh controls of the supplementary verification (26/26), preflight (C2, C4, call graphs, protected 1446, 23 archives) |
| `r3c/arms/` | ARM.json, ARM_CALLS.json (profiler rows) and export indexes of E0, E1, E2 (binary arrays only in the archive) |
| `r3c/post/` | verifier, audit, pinned classifier and supplement verdicts of each arm, protected checks after each arm, EXPERIMENT_RESULT.json (comparison and attribution), archive record |
| `r3c/figures/` | Ukrainian diagnostic figures (interface, quality, gap / ownership / block) |
| `r3c/drivers/`, `r3c/logs/` | MATLAB scripts and logs (failed first figure run and superseded layout preserved), pre-start checks |

Reading order: `docs/research/G2_LP2B2_1_V2C_EXPERIMENT_MEMO_UA.md`, `r3c/post/EXPERIMENT_RESULT.json`, `r3c/EXPERIMENT_MANIFEST.json`.

## r4a (LP2-B2.1-WP2-R4A global mesh-gradation investigation; REVIEW_STOP_LP2B2_1_GRADATION_DESIGN_READY; zero meshes, zero CAD)

| Path | Content |
|---|---|
| `r4a/DESIGN_ASSIGNMENT.md` | the investigator assignment, verbatim |
| `r4a/GRADATION_AUDIT.json` | edge-adjacency ratio audit of the four S11 parents, H S12, E1, E2: tails by region, wake profiles, critical triangles and neighbours, size/shape decomposition, fitted size-field model and T3 predictions (first unfitted run and drafts preserved) |
| `r4a/E3_SOURCE_DIFFS.md`, `r4a/E3_ACCEPT_SELFTEST.json`, `r4a/E3_STATIC.json` | the derived E3 sources (Hgrad 1.10 only), the zero-mesh acceptance self-test (18/18) and the static MATLAB qualification |
| `r4a/figures/` | Ukrainian figures: spatial distribution, critical pairs, regions, grading strategy |
| `r4a/drivers/`, `r4a/logs/` | MATLAB scripts and logs (failed / superseded figure runs preserved), pre-start checks |
| `r4a/post/`, `r4a/final/` | archive record, protection and archive checks |

Reading order: `docs/research/G2_LP2B2_1_GRADATION_MEMO_UA.md`, `matlab/g2/lp2b2v2c/G2_LP2B2_1_GRADATION_DESIGN.json`, `matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json`, `r4a/GRADATION_AUDIT.json`.

## r4b (LP2-B2.1-WP2-R4B E3 global gradation qualification; HOLD_LP2B2_1_V2C_E3_HOLE_DISCRETIZATION; 1 mesh, cumulative 4 of 4)

| Path | Content |
|---|---|
| `r4b/RELEASE_ASSIGNMENT.md`, `r4b/E3_MANIFEST.json`, `r4b/DRIVER.json` | the release (verbatim), the execution manifest committed before MATLAB (`8c3a873`), the instantiated driver |
| `r4b/E3_SUPPLEMENT_SELFTEST.json`, `r4b/preflight/` | zero-mesh controls of the supplementary checklist (27/27), preflight (call graphs incl. evalc, initialization, protection guard 1617, 25 archives) |
| `r4b/arms/` | E3 ARM.json, ARM_CALLS.json (profiler rows), export index (binary arrays only in the archive) |
| `r4b/post/` | verifier, audit, pinned and supplementary verdicts (first run with D: unplugged preserved), protection guards, E3_ANALYSIS.json, E3_RESULT.json, archive record |
| `r4b/figures/` | Ukrainian figures: quality, boundaries (hole 152 -> 156), ownership / block / summary |
| `r4b/drivers/`, `r4b/logs/` | MATLAB scripts and logs, pre-start checks (one refusal preserved) |

Reading order: `docs/research/G2_LP2B2_1_E3_MEMO_UA.md`, `r4b/post/E3_RESULT.json`, `r4b/E3_MANIFEST.json`.
