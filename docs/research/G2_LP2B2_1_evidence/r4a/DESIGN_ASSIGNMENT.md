# LP2-B2.1-WP2-R4A — Global Mesh-Gradation Investigation

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Starting commit:** `f6be128365b7663cebbc9bc4af84a3905c7c2740`

**Independent review:** https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103066882

**Scope:** Read-only numerical investigation and prospective design amendment.

## 1. Preserve the demonstrated result

Accept E0 CAD feasibility, E1 defect reproduction and E2 interface-preservation feasibility on the soft1 S11 fixture.

Preserve:

- The E2 global mesh-quality HOLD.
- All 1,572 protected files and 24 archives.
- The historical H, E0, E1 and E2 records.
- The cumulative consumption of three mesh generations.
- The exact circular interface subdivision and I1–I5.
- All 64 inherited S12 acceptance checks.

Do not repeat E0, E1 or E2.

## 2. Investigate the critical exterior region

Using existing mesh records only, investigate the worst adjacent-element pairs in E1 and E2.

The independent review establishes that their shared-edge midpoints are separated by approximately 1.12 mm.

Compare:

- Accepted S11 meshes.
- Failed H S12 mesh.
- E1 mesh.
- E2 mesh.

Determine whether the region approximately 6–7 mm from the crack wake systematically exhibits elevated adjacent-element size ratios.

Reconstruct the actual critical triangles and their edge-sharing neighbours.

Distinguish the effects of element dimensions, triangle shape, orientation and local mesh gradation.

Use edge-sharing adjacency for the acceptance metric; vertex-sharing adjacency may be informative only.

## 3. Analyse alternative grading strategies

Investigate the feasibility of:

A. A more conservative global Hgrad parameter, considering 1.10 and 1.08.

B. Deterministic constrained local mesh-quality improvement.

For each strategy, assess:

- Expected effect on global size-ratio distribution.
- Risk to the prescribed interface subdivision.
- Protected-block preservation.
- Expected element count and DOF.
- Compatibility with the 40,000-element budget.
- Reproducibility across subsequent crack trajectories.

Do not introduce a special refinement patch based solely on the observed coordinates of the failed element pair.

Do not relax the 1.8 neighbour-ratio criterion.

Recommend one prospective strategy and justify its parameters before experimental execution.

## 4. Preregister E3

Prepare a single additional positive-control experiment using the same soft1 S11 fixture.

Use E2 as the historical comparison.

Keep all interface-preservation requirements unchanged.

E3 must satisfy:

- All 60 applicable inherited MATLAB checks.
- I1–I5 in MATLAB and Python.
- All 11 independent audit hard checks.
- Maximum adjacent-element ratio ≤ 1.8.
- Minimum angle ≥ 20 degrees.
- T3 element count ≤ 40,000.
- Complete protected-block and integration-domain agreement.
- Zero physical solver calls.

Report the four S12-specific checks as informative, as in the previous experiment.

Maximum one mesh generation, subject to separate investigator authorization.

No fallback, tuning or automatic retry.

## 5. Scientific reporting

Prepare Ukrainian figures comparing the existing meshes:

- Spatial distribution of elevated neighbour ratios.
- Critical element pairs in their local neighbourhoods.
- Ratio distributions by mesh region.
- Element-shape and size contributions.
- Proposed grading strategy.

Explain the distinction between demonstrated findings and hypotheses.

## 6. Stop condition

Stop at:

`REVIEW_STOP_LP2B2_1_GRADATION_DESIGN_READY`

or a documented design HOLD.

Update the existing draft PR #86.

Zero new mesh generations, zero new CAD builds, no FEM, SIF, G, GO, STATE, S13, crack extension or merge.

E3 requires independent review and a fresh investigator release.
