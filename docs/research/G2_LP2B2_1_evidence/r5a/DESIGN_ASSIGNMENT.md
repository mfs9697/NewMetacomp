# LP2-B2.1-WP2-R5A — Comprehensive Boundary-Discretization Contract

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Starting commit:** `b1eac03fb7f1f2f2fe98d28939c1ad267a4d27b7`

**Independent review:** https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103386026

**Scope:** Read-only numerical investigation and prospective geometry-design amendment.

## 1. Scientific disposition

Accept the demonstrated E3 mesh-quality improvement on the soft1 S11 fixture.

Retain:

- Hgrad = 1.10.
- Exact circular ring subdivision.
- Hedge_ring = 1.75 mm.
- Asymmetric envelope.
- Protected near-tip block.
- All existing acceptance criteria.

Preserve the E3 HOLD, all 1,693 protected files, 26 archives and historical attempts.

The cumulative mesh-generation budget is exhausted at 4/4.

## 2. Historical hole-discretization audit

Using existing records only, extract the actual hole boundary polygons from:

- All four accepted S11 parents.
- Failed H S12 pilot.
- E1, E2 and E3.

Determine:

- Vertex counts and cyclic coordinates.
- Coordinate identity across configurations.
- Segment counts by quadrant.
- Chord lengths, polygon areas, perimeter and radial deviations.
- Boundary-edge connectivity and T6 midside positions.
- Material ownership and solid/void orientation.

Establish whether the 12 accepted S11 hole boundaries represent one canonical 152-vertex polygon.

Do not assume this identity before verification.

Trace the origin and downstream dependencies of the inherited 152-node requirement. Distinguish numerical reproducibility requirements from physical accuracy requirements.

## 3. Comprehensive boundary-contract audit

Inspect every remaining physical and artificial boundary:

- External plate edges and loading/constraint discretization.
- Traction-free holes.
- Material interfaces.
- Crack-bank seeds and pairing.
- Protected-block rim.
- Envelope boundary and tangent points.
- Integration domains.

Classify each feature as:

A. Physical geometry that must remain invariant.

B. Discretization that must remain invariant for controlled numerical comparisons.

C. Adaptive discretization permitted under the existing numerical checks.

Identify all remaining uncontrolled boundary features capable of producing another HOLD.

Do not impose unnecessary equality requirements on the adaptive exterior mesh.

## 4. Prospective deterministic hole subdivision

Investigate a versioned extension of the validated v2c subdivision procedure to the actual parent hole vertices.

Preserve the exact circular CAD geometry.

Consider:

- 152 exact circular sub-arcs per hole.
- Robust cyclic parent-index traversal.
- Correct solid/void face labels.
- Unique identification of all 456 hole sub-arcs.
- A single justified hole-edge size target.
- No additional uncontrolled hole nodes.
- Independent MATLAB and Python verification.

The existing 48-point hole-edge identification procedure cannot be assumed sufficient for 152 separate CAD edges.

Assess global triangulation, mesh quality and element-count risks.

Do not relax the inherited 152-node criterion.

Do not delete, move or repair mesh nodes.

## 5. Prepare a prospective E4 experiment

Use the same soft1 S11 fixture and retain Hgrad = 1.10.

Use E3 as the historical negative comparator.

Prepare:

- CAD-only feasibility qualification.
- One subsequent mesh-generation experiment.
- Existing 60 applicable MATLAB checks.
- Existing I1–I5 interface checks.
- All 11 independent audit hard checks.
- Additional prospective hole-geometry checks.
- Complete source pins, negative controls and acceptance manifests.

The four S12-specific diagnostics remain informative on S11 only.

Do not execute the CAD qualification or mesh experiment under R5A.

## 6. Scientific reporting

Prepare a Ukrainian memorandum and diagnostic figures explaining the hole geometry, its historical consistency and the comprehensive boundary-discretization contract.

Distinguish demonstrated numerical findings from hypotheses.

## 7. Review stop

Stop at:

`REVIEW_STOP_LP2B2_1_BOUNDARY_CONTRACT_DESIGN_READY`

or a documented design HOLD.

Update the existing draft PR #86.

Zero new CAD builds, zero mesh generations, zero FEM, no SIF, G, GO, STATE, S13, crack extension or merge.

Any subsequent experiment requires independent review, explicit budget extension and investigator authorization.
