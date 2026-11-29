"""Write matlab/g2/lp2b2v2d/G2_LP2B2_1_V2D_E4_READINESS.json: the PREREGISTRATION / readiness record of the v2d hole-boundary experiment
(arms E4CAD and E4; LP2-B2.1-WP2-R5A). Read by g2_lp2b2v2d_experiment_e4 (fixture pins, Hedge values, informative list, e4.hgrad) and hash-checked
by the driver at a future release. It releases nothing: the budget is exhausted (4 of 4) and E4 needs an extension to 5.
usage: python -I lp2b2v2d_make_e4_readiness.py <execRepo> <out.json>"""
import hashlib, json, math, os, sys
import numpy as np
R, OUT = sys.argv[1:3]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); P = lambda r: os.path.join(R, *r.split('/')); pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
X = json.load(open(P('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json'), encoding='utf-8'))
A3 = P('outputs/g2_lp2b2_1_v2/interface_audit_v2c'); IDX = json.load(open(os.path.join(A3, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8')); fs = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}
rd = lambda n: np.fromfile(os.path.join(A3, 'S11_soft1', fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]])
def arcs(Q, c, r):
    Q = Q[np.argsort(np.mod(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]), 2 * np.pi))]; ch = np.linalg.norm(np.roll(Q, -1, axis=0) - Q, axis=1); return 2 * r * np.arcsin(ch / (2 * r))
ha = np.concatenate([arcs(rd(f'stateHole{k + 1}'), CEN[k], 6.35) for k in range(3)]); ra = np.concatenate([arcs(rd(f'stateRing{k + 1}'), CEN[k], 19.05) for k in range(3)])
E4CAD = ['stageReady', 'ringSubdivision', 'holeSubdivision', 'holeParentsExact', 'cadExact', 'fiveFaces', 'ringEdges76', 'holeEdges152', 'otherEdgesAsV2c', 'edgeVertexIncrease444',
         'faceIDsAsV2c', 'ringHedge175', 'holeHedge031', 'holeHedgeAboveLongestSubArc']
HFN = ['H1_count152', 'H2_parentCoordinates', 'H3_noUncontrolledNodes', 'H4_voidSideOwnership', 'H5_equalCountsAllHoles']
d = {'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4Readiness.v1', 'status': 'E4_PREREGISTERED_NOT_RELEASED',
 'authority': {'assignment': 'LP2-B2.1-WP2-R5A Comprehensive Boundary-Discretization Contract (pasted verbatim, r5a/DESIGN_ASSIGNMENT.md)', 'startHead': 'b1eac03fb7f1f2f2fe98d28939c1ad267a4d27b7',
               'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103386026'},
 'basedOn': {'e3Readiness': pin('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json'), 'negativeComparatorE3': pin('outputs/g2_lp2b2_1_v2/experiment_v2c_e3/E3/ARM.json'),
             'e3Result': pin('docs/research/G2_LP2B2_1_evidence/r4b/post/E3_RESULT.json'), 'boundaryAudit': pin('docs/research/G2_LP2B2_1_evidence/r5a/BOUNDARY_AUDIT.json'),
             'boundaryAuditScript': pin('scripts/g2/lp2b2v2d/lp2b2v2d_boundary_audit.py')},
 'ringHedge_mm': 1.75, 'holeHedge_mm': 0.31,
 'holeHedgeJustification': {'rule': 'Hedge on every prescribed sub-arc above its length so that one segment is the mesher target (the v2c ring rule, demonstrated on rings in E2 and E3); one fixed value, no tuning',
                            'longestParentHoleSubArc_mm': float(ha.max()), 'shortestParentHoleSubArc_mm': float(ha.min()), 'ratioHedgeToLongest': 0.31 / float(ha.max()),
                            'ringPrecedent': {'hedge_mm': 1.75, 'longestParentRingSubArc_mm': float(ra.max()), 'ratio': 1.75 / float(ra.max())},
                            'Hmin_mm': 0.12, 'inheritedHoleHedge_mm': 0.70 * 2 * 6.35 * math.sin(math.pi / 120),
                            'status': 'HYPOTHESIS: one segment per hole sub-arc is expected by analogy with the rings (sub-arc / Hedge 0.77-0.91 vs rings 0.89-0.91); to be demonstrated by E4'},
 'fixture': X['fixture'],
 'e4': {'hgrad': 1.10, 'applicable64': X['e2']['applicable64'], 'informative64': X['e2']['informative64'], 'informativeAttribution': X['e2'].get('informativeAttribution'),
        'auditHard': X['e2']['auditHard'], 'auditInformative': X['e2'].get('auditInformative'), 'holeChecks': HFN, 'e4cadBooleans': E4CAD,
        'change': 'the ONLY change from E3: the three hole circles are split at the 152 actual parent hole vertices (exact circular sub-arcs, void side checked) and the 456 hole sub-arcs get Hedge_hole 0.31 mm instead of the inherited 0.2327 mm on 4 quadrant arcs; added hard checks H1-H5',
        'unchanged': 'fixture, Hgrad 1.10, v2c ring subdivision and Hedge_ring 1.75, all other mesh controls, protected block, seeding, the 64 checks, I1-I5, the 11 audit hard checks (R_ringHoleConforming unchanged: rings 76, holes 152)',
        'functions': {k: pin(f'matlab/g2/lp2b2v2d/{k}.m') for k in ('g2_lp2b2v2d_experiment_e4', 'g2_lp2b2v2d_join', 'g2_lp2b2v2d_exterior_mesh', 'g2_lp2b2v2d_circle_subdivide', 'g2_lp2b2v2d_checks', 'g2_lp2b2v2d_hole_check')},
        'derivation': pin('scripts/g2/lp2b2v2d/lp2b2v2d_derive.py'), 'driverTemplate': pin('matlab/g2/lp2b2v2d/s_lp2b2v2d_e4_template.m'), 'outputRoot': 'outputs/g2_lp2b2_1_v2/experiment_v2d_e4',
        'arms': {'E4CAD': {'generations': 0, 'decsg': 2, 'geometryFromEdges': 2, 'what': 'v2d CAD (rings 76, holes 152) and the unchanged v2c CAD as reference; CAD-only qualification of the hole subdivision and the 456 midpoint identifications'},
                 'E4': {'generations': 1, 'decsg': 1, 'geometryFromEdges': 1, 'what': 'v2d join, Hgrad 1.10, Hedge_ring 1.75, Hedge_hole 0.31', 'requires': 'E4CAD_PASS'}},
        'acceptance': {'script': pin('scripts/g2/lp2b2v2d/lp2b2v2d_e4_accept.py'), 'selftest': pin('scripts/g2/lp2b2v2d/lp2b2v2d_e4_accept_selftest.py'),
                       'criteriaE4CAD': ['identity', 'generateMesh 0, decsg 2, geometryFromEdges 2, solver 0', 'stage CAD_ONLY_READY and the 14 preregistered booleans true', 'protected union unchanged'],
                       'criteriaE4': ['identity: arm E4, reviewed head, full readiness SHA-256, initialization, no exception, fixture STATE',
                                      'controls: Hgrad 1.10, Hedge_hole 0.31, Hedge_ring 1.75; exterior controls identical to E3; holes 152 hedge edges; CAD edges and vertices E3 + 444',
                                      'accounting: one generateMesh method row and call, decsg 1, geometryFromEdges 1, solver 0, regex reconciled',
                                      'parents: ring and hole polygons byte-identical to the protected R3A exports; both Python pins verified',
                                      'interface: 12 ring quadrants equal (MATLAB and independent); I1-I5 in MATLAB and Python; error <= 1e-12 mm',
                                      'holes: 12 hole quadrants equal (MATLAB and independent); H1-H5 in MATLAB and Python; error <= 1e-12 mm',
                                      'checks: 64 names exactly; 60 applicable true; only the four informative may be false',
                                      'audit: 11 hard checks true (R_ringHoleConforming included), audit pass; ratio <= 1.8, angle >= 20 deg, T3 <= 40000', 'records complete; protected union unchanged'],
                       'informative': ['L01', 'L04', 'L05', 'E01 (S12-specific)', 'audit Z', 'bitwise interface and hole reproduction', 'comparison with E3 (156-gon holes)']},
        'stop': 'E4CAD_HOLD -> design HOLD, E4 not run; E4_PASS -> review stop with evidence (no S12 pilots); E4_HOLD -> design HOLD; no retry, tuning, fallback or repair'},
 'verifiers': {'interface': pin('scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py'), 'holes': pin('scripts/g2/lp2b2v2d/lp2b2v2d_hole_verify.py'), 'audit': pin('scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py')},
 'procedure': ['independent review of the exact commit; budget extension to a cumulative cap of 5; fresh investigator release naming E4CAD and E4',
               'pre-start check (>= 8.2 GiB, no MATLAB process, removable D:) before EACH MATLAB session; exec clone exactly at the reviewed commit and clean',
               'driver = s_lp2b2v2d_e4_template.m with __HEAD__, __RSHA__, __ARM__ substituted only; manifest committed before the first run',
               'E4CAD session -> protected check -> lp2b2v2d_e4_accept.py --cad; only on E4CAD_PASS: E4 session',
               'E4: interface verifier --attempt -> hole verifier --attempt -> audit (lp2b2v2_pilot_audit.py ... soft1) -> protected check -> lp2b2v2d_e4_accept.py --mesh',
               'archive outputs/g2_lp2b2_1_v2/experiment_v2d_e4 on both devices; extend the protection ledger with a new versioned checker'],
 'budget': {'consumed': 4, 'cap': 4, 'exhausted': True, 'proposedCap': 5, 'e4cad': 0, 'e4': 1, 'cumulativeAfterE4': 5,
            'note': 'if E4 passes, a complete four-candidate S12 pilot campaign needs a cumulative cap of at least 9 (separate investigator decision); no retroactive waiver of E3'},
 'releaseRequires': 'independent review, budget extension and investigator authorization', 'meshesGenerated': 0, 'cadBuilds': 0}
assert not os.path.exists(OUT), OUT
json.dump(d, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print(d['status'], 'holeHedge', d['holeHedge_mm'], 'longest hole sub-arc', round(float(ha.max()), 6), 'ratio', round(0.31 / float(ha.max()), 4), 'ring ratio', round(1.75 / float(ra.max()), 4))
