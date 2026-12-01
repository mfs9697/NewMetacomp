"""Write matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json: the v2c EXPERIMENT READINESS record of LP2-B2.1-WP2-R3B (implementation
and software qualification; no CAD build, no mesh). Read by g2_lp2b2v2c_experiment (fixture pins, ring Hedge, E2 informative checks) and
hash-checked by the arm drivers at a future release. It releases nothing.
usage: python -I lp2b2v2c_make_experiment_readiness.py <execRepo> <scratchR3bDir> <implementationCommit> <out.json>"""
import hashlib, json, os, sys
R, SD, IMPL, OUT = sys.argv[1:5]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
P = lambda r: os.path.join(R, *r.split('/')); pin = lambda r: {'path': r, 'sha256': fsha(P(r))}; J = lambda p: json.load(open(p, encoding='utf-8'))
v2b = J(P('matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json')); names64 = list(v2b['pilot']['checkNames']); assert len(names64) == 64
inf4 = ['L01_legacyAuditorK9AsPredicted', 'L04_legacyClearanceTipGuideAsPredicted', 'L05_legacyClassificationAsFrozen', 'E01_designGatesPass']
app60 = [n for n in names64 if n not in inf4]; assert len(app60) == 60
SC = J(P('outputs/g2_lp2b2_1_v2/v2c_r3b_software_controls_run3/V2C_R3B_SOFTWARE_CONTROLS.json')); PY = J(os.path.join(SD, 'V2C_R3B_PY_CONTROLS.json'))
ST = J(os.path.join(SD, 'V2C_R3B_ACCEPT_SELFTEST.json')); AU2 = J(os.path.join(SD, 'INTERFACE_AUDIT_v2.json'))
assert SC['pass'] and PY['allAsExpected'] and ST['allAsExpected'] and AU2['canonicalParent']['quadrantBreakpointsPresent'] == [True] * 4
srcs = sorted(f for f in os.listdir(P('matlab/g2/lp2b2v2c')) if f.endswith('.m'))
pys = sorted(f for f in os.listdir(P('scripts/g2/lp2b2v2c')) if f.endswith('.py') and f != 'lp2b2v2c_make_experiment_readiness.py')
d = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentReadiness.v1', 'status': 'V2C_EXPERIMENT_READY_NOT_RELEASED',
 'authority': {'assignment': 'LP2-B2.1-WP2-R3B v2c Implementation and Experimental Readiness (pasted verbatim, r3b/READINESS_ASSIGNMENT.md)', 'sha256': fsha(os.path.join(SD, 'READINESS_ASSIGNMENT.md')),
               'startHead': '5db79a6849a03b719567e951e2cc0b1f703621bc', 'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6102753972', 'implementationCommit': IMPL,
               'scope': 'implementation and software qualification only: zero CAD builds, zero generateMesh, zero FEM; E0, E1, E2 not executed'},
 'investigatorDecision': {'I2': 'HARD criterion = max component |dx| <= 1e-12 mm after cyclic parent correspondence (no rotation, fitting or node movement); bitwise coordinate equality is computed and recorded SEPARATELY as informative, not a criterion',
                          'source': 'investigator answer in the research conversation, 2026-11-29 (option "1e-12 mm hard (Recommended)")'},
 'scientificDecisions': {'design': 'B + C accepted in principle: exact circular sub-arcs at the actual parent interface vertices, Hedge_ring 1.75 mm, hard interface checks I1-I5, the 64 S12 checks unchanged',
                         'feasibility': 'to be demonstrated experimentally (E0-E2)'},
 'reviewCorrections': {
  '1_quadrantDiagnostic': {'file': pin('scripts/g2/lp2b2v2c/lp2b2v2c_interface_audit_v2.py'), 'record': 'r3b/INTERFACE_AUDIT_v2.json', 'recordSHA256': fsha(os.path.join(SD, 'INTERFACE_AUDIT_v2.json')),
                           'result': 'quadrantBreakpointsPresent (0, 90, 180, 270) = [true x 4]; 45-degree diagonals [false x 4]; every other field identical to the preserved R3A record', 'original': 'scripts/g2/lp2b2v2c/lp2b2v2c_interface_audit.py and r3a/INTERFACE_AUDIT.json unchanged'},
  '2_subdivision': {'file': pin('matlab/g2/lp2b2v2c/g2_lp2b2v2c_ring_subdivide_v2.m'), 'what': 'cyclic parent-index traversal from the matched i0 to i1; endpoints excluded by identity; exactly one parent match within 1e-12 mm per endpoint (no match / nonunique = HOLD); every parent step covered exactly once; no zero arcs; no duplicate endpoints; labels, centre, radius preserved; face areas unchanged',
                    'controls': ['S1 parent', 'S5 wrap-around breakpoint within tolerance', 'S6 perturbed breakpoints within tolerance', 'S10 parent vertex below the zero-angle cut', 'S2 78 vertices', 'S3 75 vertices', 'S4 rotated 76-gon', 'S7 breakpoint 2e-12 mm off', 'S8 duplicate parent vertex', 'S9 nonunique correspondence'],
                    'E0': 'actual CAD labels, face areas and edge IDs verified in E0'},
  '3_I2cyclic': {'files': [pin('matlab/g2/lp2b2v2c/g2_lp2b2v2c_interface_check_v2.m'), pin('scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py')],
                 'what': 'loop ordered by connectivity (MATLAB: phase-map chords; Python: mesh edges between on-circle corners), counter-clockwise, anchored at the loop vertex nearest the first parent vertex (anchor <= 1e-12 mm), sequential comparison; actual absolute parent coordinates; no fit',
                 'controls': ['within-tolerance wrap-around positive (5e-13 mm below the cut)', 'displaced negative (2e-12 mm)', 'rotated 76-gon negative'], 'wording': 'bitwise and the 1e-12 mm criterion are separate fields (info.bitwise; maxComponentDiff_mm)'},
  '4_independentVerifier': {'file': pin('scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py'), 'what': '--attempt single-attempt entry point (raw arrays, parent polygons, recomputed parent STATE SHA-256, JSON hard verdict) for E1, E2 and future S12 pilots; I4 by signed chord-side test; I3 = no unassociated on-circle node + conforming chords (a conforming 78-node loop passes I3 and fails I1 / I2)',
                            'controls': ['wrong owner', 'missing chord', 'extra on-circle node']},
  '5_signatures': {'E1': 'see experiment.arms.E1.signature', 'E2': 'see experiment.arms.E2'},
  '6_separation': {'what': 'R3B = implementation and software readiness (no CAD, no mesh); E0 CAD-only and E1 / E2 launches need an independent review of the exact implementation commit and a fresh investigator release; corrected S12 pilots need a separate release even if E2 passes', 'originalsPreserved': True}},
 'sources': {'matlab': {f: pin('matlab/g2/lp2b2v2c/' + f) for f in srcs}, 'python': {f: pin('scripts/g2/lp2b2v2c/' + f) for f in pys},
             'derivation': {'script': pin('scripts/g2/lp2b2v2c/lp2b2v2c_derive_sources_r3b.py'), 'report': 'docs/research/G2_LP2B2_1_evidence/r3b/SOURCE_DIFFS.md',
                            'derived': ['g2_lp2b2v2c_exterior_mesh.m (7 replacements)', 'g2_lp2b2v2c_join.m (2)', 'g2_lp2b2v2c_pilot.m (6)', 'lp2b2v2c_interface_audit_v2.py (4)'],
                            'unchangedSources': {f: pin(f) for f in ('matlab/g2/lp2b2v2/g2_lp2b2v2_exterior_mesh.m', 'matlab/g2/lp2b2v2/g2_lp2b2v2_join.m', 'matlab/g2/lp2b2v2/g2_lp2b2v2_checks.m',
                                                                      'matlab/g2/lp2b2v2b/g2_lp2b2v2b_pilot.m', 'matlab/g2/lp2b2v2b/g2_lp2b2v2b_init.m', 'matlab/g2/lp2b2/g2_lp2b2_checks.m',
                                                                      'matlab/g2/lp2b2v2c/g2_lp2b2v2c_ring_subdivide.m', 'matlab/g2/lp2b2v2c/g2_lp2b2v2c_interface_check.m',
                                                                      'scripts/g2/lp2b2v2c/lp2b2v2c_interface_audit.py', 'scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify.py')}}},
 'ringHedge_mm': 1.75,
 'fixture': {'mesh': pin('outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/MESH.mat'), 'state': pin('outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/STATE.mat'),
             'v2bReadiness': pin('matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json'), 'freeze': pin('outputs/g2_lp2b2_1_v1/wp0_freeze_v1/S12_CANDIDATES.json'),
             'definition': 'accepted soft1 S11 crack polyline, tip tangent, 13 vertices; envelope g2_lp2b2v2_envelope(T11, 15, 0, c1, 19.05, 1); v2b pilot controls; parent polygons = S11 soft1 STATE clearance polygons; mask [1 0 0]; state index 11; no S12 polyline, tip or CAD',
             'narrowGapQuadrants_deg': [[270, 360], [0, 90]], 'tipSideQuadrants_deg': [[90, 180], [180, 270]]},
 'e2': {'applicable64': app60, 'informative64': inf4,
        'informativeAttribution': {'L01_legacyAuditorK9AsPredicted': 'compares the auditor K9 gate with the prediction of the frozen S12 candidate soft1', 'L04_legacyClearanceTipGuideAsPredicted': 'compares HOLD_TIP_GUIDE with the S12 prediction of soft1',
                                   'L05_legacyClassificationAsFrozen': 'compares the classification with the frozen S12 TERMINAL classification', 'E01_designGatesPass': 'the analytic design gates are preregistered for the S12 targets; on the S11 polyline they are not the S12 design'},
        'auditHard': ['A_arrays', 'A_straightT6PositiveJacobian', 'Q_quality', 'E_envelopeRealizedConforming', 'R_ringHoleConforming', 'P_phaseOwnersLabelsAreas', 'B_protectedBlock',
                      'I_integrationDomainsExact', 'C_ringPolygonClearance', 'S_seedsRealized', 'M_agreesWithMatlab'], 'auditInformative': ['Z_refinedRegionsAtMostHface'],
        'note': 'no actual S12 acceptance requirement is weakened: the four informative checks are S12-specific and cannot be judged on S11; the S12 pilot keeps all 64 AND I1-I5'},
 'experiment': {'id': 'LP2B2-V2C-E', 'status': 'READY_NOT_RELEASED', 'outputRoot': 'outputs/g2_lp2b2_1_v2/experiment_v2c', 'order': ['E0', 'E1', 'E2'], 'sequentialStop': True,
  'arms': {
   'E0': {'generations': 0, 'cadBuilds': 2, 'what': 'v2c CAD (decsg + envelope + subdivision + geometryFromEdges, CADOnly) and the unchanged v2 CAD as reference',
          'pass': 'ARM.e0 all true: stage CAD_ONLY_READY (both), subdivision pass with 76 sub-arcs per ring and breakpoint mismatch <= 1e-12 mm, CAD partition exact, five faces, 76 distinct ring edges per ring, lip / rim / hole edges as v2, CAD edges and vertices +216, face IDs as v2, Hedge_ring 1.75; generateMesh method calls 0',
          'verdict': 'E0_PASS or E0_HOLD (design HOLD; no E1)'},
   'E1': {'generations': 1, 'what': 'unchanged v2 join on the fixture (negative control)',
          'signature': {'REPRODUCED': 'exactly one generateMesh method call, no exception, join pass, complete arrays / export, rings 2 and 3 equal to the parent in all four quadrants, ring 1 equal on [90,180] and [180,270], ring 1 different on [270,360] and / or [0,90], I1 or I2 failed in BOTH MATLAB and Python, parent pin verified, protected unchanged, E0_PASS',
                        'NOT_REPRODUCED': 'same completeness, every quadrant of every ring equal to the parent, I1 and I2 pass in both implementations',
                        'UNRELATED': 'anything else (numerical or implementation failure, exception, count != 1, join HOLD, change outside the narrow-gap quadrants, implementation disagreement, missing record, protected change) = HOLD'},
          'permitsE2': 'REPRODUCED only', 'interpretation': 'REPRODUCED supports the correlation with the narrow-gap quadrants and the fixture relevance, not a unique internal mechanism of the mesher'},
   'E2': {'generations': 1, 'what': 'v2c join (B + C, Hedge_ring 1.75 mm) on the fixture (positive control)',
          'pass': 'E0_PASS and E1 REPRODUCED; one generateMesh method call; no exception; join pass; the 60 applicable checks pass and the 64 names equal the readiness; MATLAB I1-I5 pass; Python I1-I5 pass (parent pin verified); independent audit passes every hard check; zero solver; records complete; protected unchanged',
          'informative': 'L01, L04, L05, E01 (S12-specific), audit Z, bitwise interface reproduction', 'onFailure': 'design HOLD; no retry, no Hedge tuning, no fallback'}},
  'tolerances': {'I2_hard_mm': 1e-12, 'breakpointMatch_mm': 1e-12, 'onCircle_mm': 1e-9, 'centroid_mm': 1e-6, 'midside_mm': 1e-9, 'quality': 'existing thresholds (min angle 20 deg, neighbour ratio 1.8, T3 <= 40000)'},
  'driverTemplate': pin('matlab/g2/lp2b2v2c/s_lp2b2v2c_experiment_template.m'),
  'driverInstantiation': 'substitute __HEAD__ (the reviewed implementation commit), __RSHA__ (SHA-256 of this record) and __ARM__ only; pin the three drivers in the experiment manifest before E0',
  'accounting': 'one generation = one call of the +pde/@EquationModel/generateMesh.m method row (non-nested, non-sub) from the profiler table written by the driver (ARM_CALLS.json); regex totals are reconciled, not counted',
  'procedure': ['pre-start check (>= 8.2 GiB, no MATLAB process, removable D:) before every MATLAB launch; one clean session per arm; exec clone exactly at the reviewed commit and clean',
                'E0 -> lp2b2v2c_experiment_accept.py E0 (+ protected check) -> only E0_PASS continues',
                'E1 -> python -P lp2b2v2c_interface_verify_v2.py --attempt <E1>/export <repo> <out> -> independent audit (informative for E1) -> protected check -> accept E1 --previous E0 -> only REPRODUCED continues',
                'E2 -> verifier --attempt -> python -P scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py <E2>/export <E2>/ARM.json <freezeDir> soft1 <out> -> protected check -> accept E2 --previous E0 E1',
                'archive outputs/g2_lp2b2_1_v2/experiment_v2c and the scratch evidence on both devices (lp2b1s11_archive.py); extend the protection ledger with a new versioned checker that runs the R3B checker unchanged; recheck all archives'],
  'resources': 'about 20 s and 1.0-1.2 GiB peak working set per mesh arm (H S12: 1.01 GiB); E0 CAD only',
  'stopConditions': ['exception or incomplete record', 'method calls != 0 (E0) or != 1 (E1, E2)', 'E0_HOLD', 'E1 NOT_REPRODUCED or UNRELATED', 'E2_HOLD', 'protected records changed']},
 'budget': {'consumed': 1, 'experimentRequires': 2, 'cumulativeAfterExperiment': 3, 'currentCap': 4, 'proposedCap': 7, 'proposedCapApproved': False,
            'note': 'R3B consumes zero generations; the experiment fits the current cap only if separately released; the complete four-candidate corrected pilot after the experiment needs the cap of 7 approved'},
 'softwareQualification': {'matlab': pin('outputs/g2_lp2b2_1_v2/v2c_r3b_software_controls_run3/V2C_R3B_SOFTWARE_CONTROLS.json'), 'python': {'record': 'r3b/V2C_R3B_PY_CONTROLS.json', 'sha256': fsha(os.path.join(SD, 'V2C_R3B_PY_CONTROLS.json'))},
                           'acceptSelftest': {'record': 'r3b/V2C_R3B_ACCEPT_SELFTEST.json', 'sha256': fsha(os.path.join(SD, 'V2C_R3B_ACCEPT_SELFTEST.json'))},
                           'callGraphEvalcInvoked': pin('outputs/g2_lp2b2_1_v2/v2c_r3b_callgraph/V2C_R3B_CALLGRAPH.json'),
                           'preservedHarnessFailures': ['run 1: invalid struct field name in the control script (no record; empty folder v2c_r3b_software_controls)', 'run 2: empty-cell comparison defect in the control script (record written with pass false; every verdict itself as expected)', 'two pre-start refusals (7.82, 7.73 GiB)'],
                           'matlabCalls': SC['calls'], 'checkcodeMessages': SC['checkcodeMessages'], 'callGraphNoSolver': SC['callGraphNoSolver']},
 'releaseRequires': 'independent review of the exact implementation commit and readiness, then a fresh investigator release of the experiment; corrected S12 pilots need a separate release and a v2c pilot readiness',
 'stop': 'REVIEW_STOP_LP2B2_1_V2C_EXPERIMENT_READY', 'meshesGenerated': 0, 'cadBuilds': 0, 'physicalSolves': 0}
assert not os.path.exists(OUT), OUT
json.dump(d, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print(d['status'], 'applicable', len(app60), 'informative', len(inf4))
