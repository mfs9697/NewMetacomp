# LP2-B2.1-WP2 — Asymmetric-Envelope Geometry Pilot

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Authorized starting commit:** `db70da238df32287614f6ce8ce64c6f2899bb9ca`

**Scientific authorization:** GRANTED — geometry pilot only.

## 1. Objective

Qualify the asymmetric-envelope design through actual S12 geometry construction and mesh generation for the four candidate configurations:

- H
- stiff13
- soft2
- soft1

Establish whether the analytically admissible v2 design can be realized as a conforming, mechanically suitable finite-element mesh without compromising the protected near-tip region.

## 2. Frozen design parameters

| Parameter | Value |
|---|---:|
| Tip-side envelope radius | 15.00 mm |
| Ring-side envelope radius | 20.05 mm |
| Protected collar | 3.30 mm |
| Minimum seed spacing | 0.12 mm |

Use the accepted v2a preregistration as the authoritative specification. Do not reinterpret, optimize, or relax its parameters.

## 3. Mandatory preflight

Before constructing any geometry:

- Verify the authorized starting commit.
- Reproduce the 76 analytical checks, 36 seed checks, and 19 control checks.
- Verify all 1,053 protected files.
- Confirm that the v1 HOLD and its supporting evidence remain unchanged.
- Verify the geometry-only execution contract and the absence of physical solver calls.
- Establish the execution manifest before generating the first mesh.

Stop immediately if any preflight check fails.

## 4. Sequential geometry pilots

Execute the configurations in the following order:

H → stiff13 → soft2 → soft1.

Generate no more than one pilot mesh per configuration.

Complete and verify each configuration before proceeding to the next. Stop at the first failure. Do not automatically repair, regenerate, or modify the design.

## 5. Mandatory mesh verification

For each candidate, verify and document:

- Actual realization of the asymmetric envelope.
- Ring and material-interface conformity.
- Protected-block topology and preservation.
- Minimum polygon clearance.
- Full element–integration-domain intersection checks.
- Mesh quality near the crack tip, ring, material interfaces, and envelope transitions.
- Element validity and Jacobian quality.
- Seed realization and local mesh-size transitions.
- All inherited 15 mm diagnostic checks.
- Compliance with the new phase contract.

Apply the existing preregistered acceptance criteria. Do not invent more permissive tolerances.

Distinguish analytical design admissibility from actual discretization admissibility.

## 6. Scientific evidence

For each configuration, provide:

- Geometry and mesh hashes.
- Element and node counts.
- Estimated DOF count.
- Mesh-quality statistics.
- Minimum measured clearances.
- Complete gate-by-gate verification results.
- Geometry-generation and meshing resource consumption.
- Diagnostic figures showing the entire geometry, asymmetric envelope, protected block, near-tip mesh, and ring-side transitions.

Provide a comparative table for the four configurations.

Explain any differences in their discretization requirements.

## 7. Hard execution limits

- Maximum four pilot mesh generations.
- Zero physical FEM solves.
- No physical-solver GO release.
- No S12 STATE promotion.
- No S13 forecast.
- No crack extension.
- No modification of v1 evidence.
- No modification of historical records or accepted solver modules.
- No merging.

## 8. Completion and review stop

Update draft PR #86 with the implementation, verification records, figures, and scientific assessment.

Report:

1. Branch and exact head commit.
2. Number of attempted and successful mesh generations.
3. Individual gate results.
4. Protected-file integrity.
5. Confirmation of zero FEM solves.
6. Any unexpected findings or limitations.
7. Recommendation for the subsequent numerical qualification stage.

Stop for independent scientific review, regardless of whether all four pilots pass.

Successful geometry qualification does not constitute authorization for FEM calculations.
