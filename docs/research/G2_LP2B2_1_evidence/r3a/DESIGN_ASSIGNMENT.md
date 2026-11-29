# LP2-B2.1-WP2-R3A — Deterministic Material-Interface Discretization

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Starting commit:** `0b96a51cc36a28367b59945bc2a35e4d7f485a4e`

**Scope:** Analytical investigation and design amendment only.

## 1. Preserve existing evidence

Accept and preserve:

`HOLD_LP2B2_1_V2B_PILOT_H_RING1_INTERFACE`

Preserve all 1,238 protected files, 21 archives, historical sources, failed mesh arrays, diagnostic records and attempt guards.

The accepted generation-accounting rule is one invocation of `EquationModel.generateMesh`.

Cumulative mesh budget: 1 consumed, 3 remaining.

## 2. Interface-discretization audit

Using existing records only:

- Extract the actual accepted S11 interface polygons for all four parent candidates.
- Determine whether their vertices and chords are identical across configurations.
- Compare cyclically ordered vertex coordinates, chord lengths, angular intervals, polygon areas and interface ownership.
- Compare each relevant parent interface with the failed H S12 mesh.
- Quantify the changes on the envelope-facing and crack-tip-facing arcs.
- Determine which inherited assumptions require exactly 76 chords and which depend on the actual polygon geometry.

Distinguish proven failure attribution from the hypothesized influence of the narrow envelope gap.

## 3. Investigate deterministic interface control

Consider:

A. Explicit ring Hedge targets.

B. Prescribed interface vertices through exact circular-arc subdivision.

C. A constrained interface-discretization procedure that preserves the accepted polygon and prevents uncontrolled additional interface nodes.

For each approach, establish:

- Whether exactly 76 chords can be guaranteed.
- Whether parent interface coordinates can be preserved.
- Compatibility with the existing exact-circle CAD representation.
- Compatibility with phase ownership, area checks and legacy clearance routines.
- Potential effects on mesh quality within the 1 mm transition region.
- Compatibility with the protected near-tip block and unchanged envelope.

Treat Hedge = 1.5745 mm as a hypothesis, not as a verified fixed subdivision.

Do not change the envelope radii, material configuration, crack trajectories or existing acceptance thresholds.

Do not adopt a polygonal CAD representation in place of exact circles without explicitly identifying the resulting changes to the existing geometry contract.

## 4. Preregister a non-S12 experimental control

Design a minimal discriminating mesh experiment based on the accepted S11 geometry or a representative ring-envelope fixture.

It must reproduce the relevant combination of:

- Ring radius 19.05 mm.
- Envelope radius 20.05 mm.
- Narrow 1 mm transition region.
- Inherited local mesh controls.
- Actual accepted interface subdivision.

Define positive and negative controls, including rejection of the 78-node interface.

If exact parent-polygon preservation is proposed as an additional acceptance criterion, include a negative control with 76 nodes at altered coordinates.

Preregister all tolerances, expected outputs, resource requirements and stop conditions before any experimental mesh generation.

Do not execute this experiment under the present assignment.

## 5. Versioned implementation plan

Prepare a new v2c design record and, if justified, new versioned geometry modules.

Do not edit the protected v1, v2, v2a or v2b sources.

The design record must identify every proposed change and distinguish:

- Preserved requirements.
- Additional interface-preservation requirements.
- Implementation changes.
- Unresolved feasibility questions.

No relaxation of the 64 existing checks is permitted.

## 6. Budget and review stop

Prepare an explicit budget proposal for the subsequent experimental control and complete amended four-candidate pilot.

The historical failed H mesh remains charged to the cumulative budget.

Stop at:

`REVIEW_STOP_LP2B2_1_INTERFACE_DESIGN_REVIEW`

or a documented design HOLD.

Update draft PR #86 and prepare a Ukrainian scientific memo.

Zero new generateMesh calls. No S12 CAD, FEM, SIF, G, GO, STATE, S13, crack extension or merge.
