# LP2-B2.1-WP2-R1 — Pilot Initialization Recovery and v2b Readiness

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Starting commit:** `2ae95984a31f34ffada66b17ec535d538aee8eff`

**Scope:** Technical correction and non-meshing qualification only. Requires investigator authorization.

## 1. Preserve the HOLD

Accept `HOLD_LP2B2_1_V2_PILOT_H_EXCEPTION` as a valid historical execution outcome.

Preserve the original attempt directories, logs, manifests, archives, v1 HOLD, v2 analytical readiness and all 1,053 protected files.

Do not delete or reset any attempt guard.

## 2. Minimal implementation correction

The original `g2_lp2b2v2_pilot.m` is explicitly included in the protected-file union. Do not edit it.

Create a new versioned entry point, `g2_lp2b2v2b_pilot.m`, derived from the original through asserted, reproducible replacements.

Introduce the initialization used by the accepted S11 drivers:

```matlab
addpath(fullfile(C.here,'vendor_p010_a14d8872'),'-begin');
```

Verify the resolved vendor function path and its pinned hash.

Use the same initialization routine in the production pilot and the new preflight control.

Document every source difference. No changes to the envelope, seeding, protected-block builder, join algorithm, mesh controls, phase contract or acceptance criteria are permitted.

## 3. Regression controls

Use clean MATLAB sessions to demonstrate:

- The original missing-path condition is reproduced and rejected.
- The corrected initialization resolves the exact pinned vendor function.
- A competing or incorrectly resolved vendor implementation is rejected by the unchanged vendor guard.
- The protected block is constructed successfully on the accepted S11 polyline, using the production initialization and the same block-builder options as the envelope-family pilot.
- All inherited protected-block gates pass.
- The 2,788-element kernel and 128-element collar reproduce the accepted topology and satisfy the established coordinate tolerances.
- The control invokes zero exterior CAD constructions, zero `generateMesh` calls and zero physical solver calls.

Record the resolved function paths, source hashes, profiler results and block-comparison evidence.

Do not construct S12 geometry during this recovery qualification.

## 4. Readiness v2b

Create a new readiness record without modifying or replacing the historical v2/v2a records.

Demonstrate:

- 76/76 analytical design gates reproduced.
- 36/36 actual seed checks reproduced.
- 19/19 existing controls reproduced.
- All new initialization controls passed.
- All 64 mesh acceptance checks unchanged.
- All four frozen S12 polylines unchanged.
- All 1,053 protected files unchanged.
- All 19 existing archives verified on both devices.
- Zero physical FEM calls.

Extend the protection ledger to include the WP2 HOLD evidence and the new recovery records.

Preregister a new execution directory for the prospective retry, linked explicitly to the historical H exception. Do not weaken the one-attempt guard.

The cumulative mesh-generation budget remains four, with zero consumed.

## 5. Review stop

Update the existing draft PR #86.

Prepare a concise Ukrainian recovery addendum explaining the defect, its correction, the preflight coverage gap and the regression evidence.

Stop at:

`REVIEW_STOP_LP2B2_1_V2B_RECOVERY_READY`

or an appropriately documented HOLD if any check fails.

Do not launch H or any other S12 candidate. Do not authorize FEM, issue GO, promote STATE, predict S13, extend a crack or merge the PR.

A fresh geometry-pilot release requires independent review of the exact v2b readiness commit.
