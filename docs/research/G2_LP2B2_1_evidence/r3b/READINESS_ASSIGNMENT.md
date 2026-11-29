# LP2-B2.1-WP2-R3B — v2c Implementation and Experimental Readiness

**Repository:** `mfs9697/NewMetacomp`

**Draft PR:** #86

**Starting commit:** `5db79a6849a03b719567e951e2cc0b1f703621bc`

**Independent review:** https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6102753972

**Scope:** Implementation and software qualification only, following explicit investigator authorization.

## 1. Scientific decisions

The B + C interface-discretization design is accepted in principle:

- Exact circular sub-arcs at the accepted parent interface vertices.
- Ring Hedge target 1.75 mm.
- Additional hard interface checks I1–I5.
- All 64 existing S12 acceptance checks unchanged.

Feasibility remains to be demonstrated experimentally.

Preserve all 1,398 protected files, 22 archives, historical HOLD records, mesh arrays and attempt guards.

## 2. Mandatory review corrections

Implement the six requirements of the independent GitHub review.

In particular:

- Correct the quadrant-angle diagnostic using a new versioned audit source and evidence record.
- Replace angular endpoint inclusion in the subdivision algorithm with robust cyclic parent-index traversal.
- Detect duplicate endpoints, nonunique correspondence and zero-length arcs.
- Make interface-coordinate comparison invariant to cyclic numbering in both MATLAB and Python.
- Do not permit geometric rotation, fitting or node movement.
- Resolve the distinction between bitwise equality and the 1e-12 mm numerical tolerance before experimentation, according to the investigator's decision.
- Implement a single-attempt independent Python verifier.
- Use geometric signed chord-side tests for interface ownership.

Add appropriate positive and negative software controls, including near-zero-angle wrap-around, perturbed CAD breakpoints, wrong ownership, missing interface chords and uncontrolled extra nodes.

Preserve the original R3A sources and evidence; use versioned corrections.

## 3. Implement the prospective v2c engine

Create versioned exterior-mesh, join and pilot modules through reproducible, asserted source derivations.

Implement:

- Exact circular-arc subdivision.
- Ring sub-arc edge identification.
- Hedge_ring = 1.75 mm.
- Verified v2b initialization.
- Unchanged protected-block construction.
- Unchanged paired crack-bank seeding.
- Unchanged phase contract and 64 acceptance checks.
- Additional interface checks I1–I5.

Prepare complete source-difference reports and source pins.

No tuning, alternative parameter values or fallback algorithms are permitted.

## 4. Experimental readiness

Prepare pinned drivers and manifests for E0, E1 and E2.

Specify the exact negative-control reproduction signature for E1, including the affected and unaffected ring arcs.

Distinguish:

- Reproduction of the targeted interface defect.
- Nonreproduction of the defect.
- Unrelated numerical or implementation failure.

Only the first permits E2 under a future experimental release.

For E2, define every applicable hard acceptance check and explicitly identify the S12-specific diagnostics that cannot be judged on S11.

Do not weaken any actual S12 acceptance requirement.

Prepare independent verification, profiler accounting, archive and protection procedures.

## 5. Budget

Historical consumption remains one mesh generation.

The proposed cumulative cap of seven requires explicit investigator approval.

This assignment consumes zero mesh generations regardless of the budget decision.

## 6. Review stop

Stop at:

`REVIEW_STOP_LP2B2_1_V2C_EXPERIMENT_READY`

or a documented HOLD.

Update the existing draft PR #86 and prepare a Ukrainian readiness addendum.

Do not execute E0, E1 or E2 under this assignment.

Zero new CAD builds, zero generateMesh calls, zero FEM, no SIF, G, GO, STATE, S13, crack extension or merge.

The experiment requires a subsequent independent review of the exact implementation commit and a fresh investigator release.
