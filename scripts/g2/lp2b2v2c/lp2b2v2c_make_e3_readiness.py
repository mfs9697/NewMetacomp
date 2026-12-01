"""Write matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json: the PREREGISTRATION / readiness record of the single E3 positive control
(LP2-B2.1-WP2-R4A). Read by g2_lp2b2v2c_experiment_e3 (fixture pins, ring Hedge, informative list, e3.hgrad) and hash-checked by the E3 driver at a
future release. It releases nothing. usage: python -I lp2b2v2c_make_e3_readiness.py <execRepo> <out.json>"""
import hashlib, json, os, sys
R, OUT = sys.argv[1:3]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); P = lambda r: os.path.join(R, *r.split('/')); pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
X = json.load(open(P('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json'), encoding='utf-8'))
d = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CE3Readiness.v1', 'status': 'E3_PREREGISTERED_NOT_RELEASED',
 'authority': {'assignment': 'LP2-B2.1-WP2-R4A Global Mesh-Gradation Investigation (pasted verbatim, r4a/DESIGN_ASSIGNMENT.md)', 'startHead': 'f6be128365b7663cebbc9bc4af84a3905c7c2740',
               'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103066882'},
 'basedOn': {'v2cExperimentReadiness': pin('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json'), 'historicalComparatorE2': pin('outputs/g2_lp2b2_1_v2/experiment_v2c/E2/ARM.json'),
             'r3cResult': pin('docs/research/G2_LP2B2_1_evidence/r3c/post/EXPERIMENT_RESULT.json')},
 'ringHedge_mm': 1.75, 'fixture': X['fixture'], 'e2': X['e2'],
 'e3': {'hgrad': 1.10, 'change': 'the ONLY change from E2: the global exterior mesh growth rate Hgrad 1.12 -> 1.10 (one predeclared value; no alternative, tuning or fallback)',
        'unchanged': 'fixture, v2c engine with exact circular ring subdivision at the parent vertices, Hedge_ring 1.75, all other mesh controls, protected block, seeding, the 64 checks, I1-I5, audit',
        'function': pin('matlab/g2/lp2b2v2c/g2_lp2b2v2c_experiment_e3.m'), 'derivation': pin('scripts/g2/lp2b2v2c/lp2b2v2c_derive_e3.py'),
        'driverTemplate': pin('matlab/g2/lp2b2v2c/s_lp2b2v2c_e3_template.m'), 'outputRoot': 'outputs/g2_lp2b2_1_v2/experiment_v2c_e3',
        'acceptance': {'script': pin('scripts/g2/lp2b2v2c/lp2b2v2c_e3_accept.py'),
                       'criteria': ['identity: arm E3, reviewed head, full readiness SHA-256, initialization, no exception, fixture STATE', 'Hgrad 1.10 recorded in the arm and in the exterior controls',
                                    'exactly one generateMesh method call, decsg 1, geometryFromEdges 1, zero solver calls', 'parent polygons byte-identical to the protected R3A exports, Python pin verified',
                                    '12 quadrant keys all equal to the parent (independently recomputed); I1-I5 true in MATLAB and Python', 'join pass; each of the 60 applicable named checks true (incl. Q03 >= 20 deg, Q04 <= 1.8, Q09, Q11 <= 40000, all B_*); only the four informative may be false',
                                    'each of the 11 audit hard checks true; audit maxNeighborRatio <= 1.8, minAngle >= 20, T3 <= 40000', 'complete records; protected union unchanged'],
                       'informative': ['L01', 'L04', 'L05', 'E01 (S12-specific)', 'audit Z', 'bitwise interface reproduction', 'comparison with E2']},
        'generations': 1, 'stop': 'E3_PASS -> review stop with evidence (no S12 pilots); E3_HOLD -> design HOLD; no retry, tuning or fallback'},
 'verifier': pin('scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py'), 'audit': pin('scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py'),
 'procedure': ['pre-start check (>= 8.2 GiB, no MATLAB process, removable D:); one clean MATLAB session; exec clone exactly at the reviewed commit and clean',
               'driver = s_lp2b2v2c_e3_template.m with __HEAD__ and __RSHA__ substituted only; manifest committed before the run',
               'verifier --attempt -> audit (lp2b2v2_pilot_audit.py ... soft1) -> protected check -> lp2b2v2c_e3_accept.py',
               'archive outputs/g2_lp2b2_1_v2/experiment_v2c_e3 on both devices; extend the protection ledger with a new versioned checker'],
 'budget': {'consumed': 3, 'cap': 4, 'e3': 1, 'cumulativeAfterE3': 4, 'note': 'a complete four-candidate S12 campaign after E3 would need a cumulative cap of at least 8 (separate investigator decision)'},
 'releaseRequires': 'independent review of the exact commit and a fresh investigator release of E3', 'meshesGenerated': 0, 'cadBuilds': 0}
assert not os.path.exists(OUT), OUT
json.dump(d, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print(d['status'], 'hgrad', d['e3']['hgrad'])
