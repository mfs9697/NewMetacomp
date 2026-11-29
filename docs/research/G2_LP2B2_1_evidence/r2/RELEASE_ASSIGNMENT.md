# LP2-B2.1-WP2-R2 — Renewed Asymmetric-Envelope Geometry Pilot

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Reviewed starting commit:** `d22b0ec7eced1fb9fdd6697de8c50baafa268694`

**Independent review:** https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6102445629

**Release:** Execute only after explicit investigator authorization.

## 1. Objective

Complete the original LP2-B2.1-WP2 geometry qualification using the independently reviewed v2b initialization recovery.

The authoritative readiness record is:

`matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json`

Use only the qualified entry point:

`g2_lp2b2v2b_pilot`

No redesign, alternative envelope, mesh tuning or relaxation of acceptance criteria is authorized.

## 2. Mandatory preflight

Before any S12 geometry construction:

- Verify the exact reviewed commit and clean execution clone.
- Verify the readiness SHA-256 and every source pin.
- Confirm all 1,127 protected files remain unchanged.
- Verify all 20 archives on both devices.
- Confirm the original H attempt folder remains present and empty.
- Confirm the cumulative mesh-generation budget is four, with zero previously consumed.
- Verify the four frozen S12 candidates.
- Confirm the 64 acceptance criteria are unchanged.
- Reproduce the relevant v2b initialization controls.
- Confirm no physical solver is reachable from the execution path.
- Preserve the existing memory and removable-device prestart requirements.

Commit a new execution manifest before the first S12 geometry attempt.

Bind the manifest to the investigator release, independent review, exact source commit, readiness hash, pinned retry-driver template and execution directory.

## 3. Authorized execution

Use exclusively:

`outputs/g2_lp2b2_1_v2/pilot_v2b`

Execute sequentially:

H → stiff13 → soft2 → soft1.

Maximum one mesh generation per candidate.

Maximum four mesh generations cumulatively across the historical attempt and renewed pilot.

Do not delete or reset the original attempt guard.

## 4. Mandatory per-candidate acceptance

A candidate passes only when all of the following conditions are satisfied:

1. Verified v2b initialization.
2. Successful geometry construction.
3. Exactly one authorized mesh generation.
4. All 64 preregistered MATLAB checks pass.
5. Independent Python audit passes every hard check.
6. Complete geometry, mesh, profiler and export records exist.
7. Zero physical solver calls.
8. Protected records remain unchanged.

Explicitly inspect the MATLAB and Python JSON verdicts. Process exit codes alone are insufficient.

An exception, incomplete record, unexpected call count, missing export, failed audit or failed gate constitutes a global HOLD.

Do not launch the next candidate until the complete acceptance record for its predecessor is verified.

No automatic repair, retry, parameter adjustment or continuation after a failure.

## 5. Scientific evidence

For every successfully generated mesh, report:

- Geometry and mesh hashes.
- T3 element and T6 node counts.
- Estimated DOF count.
- Minimum element angle and maximum adjacent-element size ratio.
- Minimum signed element area and Jacobian validity.
- Envelope and material-interface conformity.
- Actual seed realization on both crack banks.
- Protected-block topology and local-frame coordinate agreement.
- Exact integration-domain intersection results.
- Ring-polygon clearance.
- Legacy 15 mm diagnostic outcomes with exact attribution.
- Geometry and meshing execution time and memory consumption.

Provide comparative tables and Ukrainian diagnostic figures showing the full geometry, envelope, crack tip, collar, material rings and mesh transitions.

Distinguish hard acceptance criteria from informative diagnostics.

## 6. Closure

Update the existing draft PR #86.

Archive all new records, including any unsuccessful attempts, on both devices. Extend the protection ledger without changing historical records.

If all four candidates pass, stop at:

`REVIEW_STOP_LP2B2_1_V2B_PILOTS_COMPLETE`

Otherwise, record a specific HOLD identifying the candidate, failure stage and consumed mesh budget.

Prepare a Ukrainian scientific memo explaining the geometry-pilot outcomes and whether the asymmetric-envelope mesh family is suitable for subsequent numerical qualification.

## 7. Prohibited operations

- Physical FEM solutions.
- SIF or energy-release-rate calculations.
- GO release.
- S12 admission or STATE promotion.
- S13 forecasting.
- Crack extension.
- Modification of historical records.
- Changes to qualified acceptance criteria.
- PR merge.

Stop for independent scientific review. Successful geometry qualification does not authorize physical numerical qualification.
