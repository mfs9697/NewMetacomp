# LP2-B2.1-WP2-R4B — E3 Global Gradation Qualification

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Reviewed starting commit:** `0983794d5fd53853221229e401a7c5a1d61788c8`

**Independent review:** https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103176058

**Release:** Execute only after explicit investigator authorization.

## 1. Objective

Execute the single preregistered E3 positive-control experiment on the accepted soft1 S11 fixture.

The only change relative to E2 is:

**Hgrad: 1.12 → 1.10.**

Preserve the v2c deterministic interface subdivision, Hedge_ring = 1.75 mm, envelope geometry, protected block, crack-bank seeding and every other mesh control.

Use the authoritative readiness record:

`matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json`

SHA-256:

`1323d2deac76c9c64f4e0732141cf5ddc95a5b341ca64d5d32d56c2f221ec62a`

## 2. Mandatory preflight

- Verify the exact reviewed commit and clean execution clone.
- Re-hash all new and inherited source and readiness pins.
- Verify the historical E2 comparator.
- Verify all 1,617 protected files and 25 archives on both devices.
- Preserve all historical attempt directories and HOLD records.
- Confirm no physical solver reachability, including evalc-invoked functions.
- Confirm cumulative consumption of three generations.
- Require at least 8.2 GiB available memory, no existing MATLAB process and removable D:.

Commit the E3 execution manifest, instantiated driver and supplementary acceptance checklist before launching MATLAB.

Incorporate all execution safeguards in independent review 6103176058.

## 3. Execute E3 once

Use only the pinned E3 driver and fresh output directory:

`outputs/g2_lp2b2_1_v2/experiment_v2c_e3`

Exactly one authorized generateMesh method call.

No alternative Hgrad, fallback, parameter adjustment, mesh repair or repeated attempt.

Do not repeat E0, E1 or E2.

## 4. Acceptance

Require the pinned acceptance script and supplementary verification to agree.

Mandatory:

- Exactly 64 inherited check names, unchanged.
- Every one of the 60 applicable S11 checks true.
- I1–I5 pass in MATLAB and Python.
- All 11 independent audit hard checks pass.
- Maximum adjacent-element ratio ≤ 1.8.
- Minimum triangle angle ≥ 20°.
- T3 element count ≤ 40,000.
- Parent interface coordinate error ≤ 1e-12 mm.
- Exported reference polygons byte-identical to the protected parent exports.
- Protected near-tip block and integration domains preserved.
- All actual exterior controls identical to E2 except Hgrad.
- Complete records and verified profiler accounting.
- Zero physical solver calls.
- Protected files unchanged.

Bitwise equality of the newly realized interface coordinates remains informative, not mandatory.

The four preregistered S12-specific diagnostics remain informative on S11 only.

Any missing, failed or inconsistent hard criterion is a HOLD.

## 5. Scientific investigation

Compare E3 against E2 and the R4A forecasts:

- Measured versus predicted T3 element count.
- Estimated DOF and memory requirements.
- Maximum neighbour ratio and its location.
- Ratio distributions and exceedance rates by region.
- The 6–10 mm crack-wake band.
- Size and shape contributions to the critical ratios.
- Interface coordinates, ownership and phase areas.
- Protected block and exact integration domains.

Prepare Ukrainian diagnostic figures and a scientific memo.

Distinguish measured violations from checks not evaluated because of an upstream HOLD.

## 6. Budget and closure

The cumulative authorized cap remains four.

E3 consumes the last remaining generation if generateMesh is invoked, regardless of the acceptance outcome.

If every requirement passes, stop at:

`REVIEW_STOP_LP2B2_1_V2C_E3_PASS`

Otherwise, issue a specific documented E3 HOLD.

Archive the complete evidence on both devices and extend the protection ledger. Update draft PR #86.

No retry, tuning, fallback, S12 CAD, S12 meshing, FEM, SIF, G, GO, STATE, S13, crack extension or merge.

A successful E3 does not authorize the four-candidate S12 campaign. That campaign requires separate readiness, independent review, budget extension and investigator release.
