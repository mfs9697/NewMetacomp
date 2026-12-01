# LP2-B2.1-WP2-R5B — Complete Boundary-Contract Qualification

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Reviewed starting commit:** `c87ee3dbeb8869aa3c6849c92658f051a82e7a45`

**Independent review:** https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6104196364

**Release condition:** Explicit investigator authorization and cumulative budget extension from 4 to 5.

## 1. Objective

Perform the preregistered E4CAD and E4 experiments on the accepted soft1 S11 fixture.

Demonstrate simultaneous preservation of the actual parent material interfaces and traction-free hole boundaries, while retaining acceptable global mesh quality.

Use the authoritative readiness record:

`matlab/g2/lp2b2v2d/G2_LP2B2_1_V2D_E4_READINESS.json`

Fixed parameters:

- Hgrad = 1.10.
- Hedge_ring = 1.75 mm.
- Hedge_hole = 0.31 mm.
- 76 prescribed sub-arcs per material-interface circle.
- 152 prescribed sub-arcs per hole circle.

No alternative parameter values, tuning, fallback or mesh repair.

## 2. Mandatory preflight

Verify:

- Exact reviewed commit and clean execution clone.
- All new and inherited readiness and source pins.
- Historical E3 comparator.
- All 1,762 protected files at the full protection digest.
- All 27 archives on both devices.
- The two previously omitted WP2-R1 files against their original archive hashes.
- All historical HOLD records and attempt directories.
- Zero physical solver reachability, including functions invoked through evalc.
- Cumulative consumption of four mesh generations.

Before each MATLAB launch, require at least 8.2 GiB available memory, no existing MATLAB process and removable D:.

Commit the complete execution manifest, instantiated drivers and supplementary verification checklist before E4CAD.

Implement the additional execution safeguards documented in independent review 6104196364 without modifying the qualified geometry engine.

## 3. E4CAD — CAD-only qualification

Execute the two prescribed CAD constructions: v2d and unchanged v2c reference.

Require:

- All 14 preregistered CAD criteria.
- Exact circular geometry and unchanged analytical face areas.
- Correct solid/void labels.
- All 456 hole sub-arcs uniquely identified.
- All 228 ring sub-arcs uniquely identified.
- Prescribed parent endpoints reproduced within tolerance.
- Correct face identification.
- Preserved physical load and support locations.
- Unchanged remaining boundary geometry.
- Exactly two decsg and two geometryFromEdges calls.
- Zero generateMesh calls.
- Zero physical solver calls.

Independently verify the full decomposed geometry and preserve the CAD result, profiler record and verdict hashes.

Any failed or missing criterion is an E4CAD HOLD.

Only a fully verified E4CAD_PASS permits E4.

## 4. E4 — Complete mesh qualification

Use the same soft1 S11 fixture and qualified v2d CAD construction.

Execute exactly one generateMesh method call in a separate clean MATLAB session.

Verify that the CAD decomposition agrees with the qualified E4CAD construction.

Require:

- All 60 applicable inherited MATLAB checks.
- Exact set of 64 inherited check names.
- All five I-checks in MATLAB and Python.
- All five H-checks in MATLAB and Python.
- All 11 independent audit hard checks.
- Maximum adjacent-element ratio ≤ 1.8.
- Minimum triangle angle ≥ 20°.
- T3 element count ≤ 40,000.
- Actual parent ring and hole coordinates preserved within 1e-12 mm.
- Exported reference polygons byte-identical to the protected parent exports.
- Correct material ownership and phase areas.
- Correct hole-boundary connectivity and midsides.
- Protected-block and integration-domain agreement.
- Unique realization of load and support points.
- Complete records and profiler accounting.
- Zero physical solver calls.

All controls must agree with E3 except for the prescribed hole subdivision and Hedge_hole.

Bitwise equality of realized boundary coordinates remains informative.

The four S12-specific diagnostics remain informative on S11 only.

Any missing, failed or inconsistent hard requirement is a HOLD.

## 5. Scientific assessment

Compare E4 with E3 and the accepted S11 parent.

Report:

- Hole and ring polygon identity.
- Discretized void and annulus areas.
- Global and near-hole mesh quality.
- Crack-wake size-ratio distributions.
- Element count, DOF and memory.
- Protected-block and integration-domain preservation.

Prepare Ukrainian diagnostic figures and a scientific memorandum.

Distinguish demonstrated numerical properties from hypotheses concerning the mesher.

## 6. Closure

Maximum one additional mesh generation.

If E4CAD fails, do not launch E4.

If E4 is invoked, charge the generation regardless of the outcome.

If every hard requirement passes, stop at:

`REVIEW_STOP_LP2B2_1_V2D_E4_PASS`

Otherwise, stop at a specific documented HOLD.

Preserve and archive all evidence on both devices, extend the protection ledger and update draft PR #86.

No retry, tuning, fallback, repair, S12 CAD, S12 meshing, FEM, SIF, G, GO, STATE, S13, crack extension or merge.

A successful E4 requires independent scientific review before preparing the amended four-candidate S12 campaign.

Signal completion with the customary beep.
