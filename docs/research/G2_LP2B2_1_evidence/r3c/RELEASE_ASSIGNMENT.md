# LP2-B2.1-WP2-R3C — Controlled v2c Interface Experiment

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Reviewed starting commit:** `e3569259efc0a8836b94a1ff61e1ced41b360ba8`

**Independent review:** https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6102953223

**Release:** Execute only after explicit investigator authorization.

## 1. Objective

Perform the preregistered non-S12 experiment E0–E2 to determine whether the proposed deterministic interface subdivision preserves the accepted parent material-interface geometry.

Use the authoritative record:

`matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json`

No modification of the qualified meshing engine, geometry, fixture, Hedge_ring = 1.75 mm, or acceptance thresholds is authorized.

## 2. Mandatory preflight

Verify:

- Exact reviewed source commit and clean execution clone.
- All readiness and source pins.
- All 1,446 protected files unchanged.
- All 23 existing archives verified on both devices.
- Historical H HOLD and attempt directories preserved.
- Cumulative budget: one generation consumed, maximum four.
- Successful software qualification and initialization controls.
- Zero physical solver reachability.

Use the pinned soft1 S11 fixture exclusively.

Prepare and commit an execution manifest before E0.

## 3. Supplementary acceptance requirements

Implement the execution safeguards documented in independent review 6102953223.

Preserve the existing pinned acceptance script. Use a supplementary acceptance record or a separately versioned, read-only verification wrapper.

Before execution, freeze its criteria and demonstrate the required negative controls without CAD or mesh generation.

In particular:

- Verify arm identity, source commit, full readiness hash, profiler accounting and zero solver calls.
- Independently verify the exported parent polygons against the protected R3A parent coordinate exports or the pinned STATE arrays.
- Require exact agreement of the five MATLAB and Python interface verdicts.
- Verify the 12 distinct quadrant identifiers.
- Require every applicable named acceptance check explicitly.
- Reject unrelated or unexplained failures.

If these requirements cannot be enforced, stop before E0.

## 4. E0 — CAD-only qualification

Build the preregistered v2c and unchanged v2 reference CAD on soft1 S11.

Verify exact circular contours, preserved face areas, correct face identification, 228 distinct ring sub-arcs, preserved hole/rim/lip edge identification and the preregistered ring edge-size target.

Required profiler accounting:

- Two prescribed CAD builds.
- Zero generateMesh method calls.
- Zero physical solver calls.

Any failed criterion constitutes a global HOLD.

Only E0_PASS permits E1.

## 5. E1 — Negative experimental control

Execute the unchanged v2 meshing engine once on the prescribed S11 fixture.

Classify the result using the preregistered signature and supplementary acceptance requirements:

- REPRODUCED: the interface defect is localized to the prescribed narrow-gap quadrants, with unaffected quadrants and rings preserved.
- NOT_REPRODUCED: the original engine preserves the interfaces and otherwise passes the applicable checks.
- UNRELATED: any other result, including an unrelated numerical failure or incomplete evidence.

Every failed check must have an explicit causal attribution. The phase map itself must pass.

Only a fully verified REPRODUCED outcome permits E2.

Do not force the result to match the hypothesis.

## 6. E2 — Positive experimental control

Execute the v2c engine exactly once, on the same S11 fixture.

Required:

- All 60 applicable inherited MATLAB checks pass.
- All five additional interface checks pass in MATLAB and Python.
- All 11 independent audit hard checks pass.
- Correct parent polygon coordinates within 1e-12 mm.
- Bitwise equality reported separately.
- Unchanged protected-block topology and valid integration domains.
- Mesh quality within the inherited thresholds.
- Complete CAD, mesh, profiler and independent verification records.
- Exactly one generateMesh method call.
- Zero physical solver calls.

The four preregistered S12-specific diagnostics remain informative on this S11 fixture only.

No tuning, fallback, repair or repeated mesh generation.

## 7. Scientific reporting

Prepare a comparative E1/E2 table and Ukrainian diagnostic figures showing:

- Interface vertices and subdivision by quadrant.
- Material-interface coordinate errors.
- The 1 mm ring-envelope region.
- Local and global mesh quality.
- Material ownership and phase areas.
- Protected near-tip block and integration domains.

Distinguish demonstrated feasibility from hypotheses about the mesher's internal mechanism.

## 8. Budget and closure

Maximum two additional generateMesh method calls for this assignment.

Cumulative consumption must not exceed three of the currently authorized four.

Archive all new evidence, including failed attempts, on both devices and extend the protection ledger.

Update the existing draft PR #86 and prepare a Ukrainian scientific memo.

If E0, E1 and E2 satisfy their respective requirements, stop at:

`REVIEW_STOP_LP2B2_1_V2C_EXPERIMENT_PASS`

Otherwise, stop at a specific documented HOLD or the preregistered nonreproduction review stop.

No S12 CAD, S12 mesh, FEM, SIF, G, GO, STATE, S13, crack extension or merge.

A successful experiment requires independent scientific review before the amended four-candidate S12 campaign.
