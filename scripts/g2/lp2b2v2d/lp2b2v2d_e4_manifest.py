"""Write the LP2-B2.1-WP2-R5B E4CAD / E4 EXECUTION MANIFEST before the first MATLAB arm (docs/research/G2_LP2B2_1_evidence/r5b/E4_MANIFEST.json):
the release (verbatim), review 6104196364, the reviewed head, the E4 readiness SHA-256 and EVERY pin inside it and inside the inherited E3 and v2c
experiment readiness records (re-hashed), the historical E3 comparator, both parent byte exports, the instantiated drivers, the pinned acceptance,
the supplementary safeguards and their zero-mesh self-test, the preflight (static call graphs incl. evalc-invoked functions, initialization,
protection guard 1762 full digest, 27 archives, the two pre-existing WP2-R1 files), the budget and the stop rules.
usage: python -I lp2b2v2d_e4_manifest.py <execRepo> <worktree> <scratchR5bDir> <out.json>"""
import hashlib, json, os, sys
R, WT, SD, OUT = sys.argv[1:5]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); P = lambda r: os.path.join(R, *r.split('/')); J = lambda p: json.load(open(p, encoding='utf-8'))
HEAD = 'c87ee3dbeb8869aa3c6849c92658f051a82e7a45'; RP = 'matlab/g2/lp2b2v2d/G2_LP2B2_1_V2D_E4_READINESS.json'; RSHA = fsha(P(RP)); RD = J(P(RP))
assert RSHA == '374517c07795ae5d95a622a40f5abb8b7f48eab3f2d62cea5f9664220c81208c'
U1762 = '662f82bc48341735fff7b5d2d3807b50e2cdd5751cb70ae562401e5a363f9fc8'
pins = {}
def walk(x):
    if isinstance(x, dict):
        if isinstance(x.get('path'), str) and isinstance(x.get('sha256'), str):
            pins[x['path']] = x['sha256'].lower()
        for v in x.values():
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)
walk(RD); walk(J(P('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json'))); walk(J(P('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json')))
present = {k: v for k, v in pins.items() if os.path.isfile(P(k))}; missing = sorted(k for k in pins if not os.path.isfile(P(k))); changed = sorted(k for k, v in present.items() if fsha(P(k)) != v)
DR = J(os.path.join(SD, 'DRIVER.json')); assert all(fsha(os.path.join(SD, f's_{a}.m')) == h for a, h in DR['drivers'].items())
ST = J(os.path.join(SD, 'R5B_SELFTEST.json')); CG = J(P('outputs/g2_lp2b2_1_v2/v2d_r5b_preflight/callgraph/V2D_R5B_CALLGRAPH.json'))
PRO = J(os.path.join(SD, 'PROTECTED_GUARD_preflight.json')); ARC = J(os.path.join(SD, 'ARCHIVES_preflight.json'))
wp = lambda r: {'path': r, 'sha256': fsha(os.path.join(WT, *r.split('/')))}
ref = 'outputs/g2_lp2b2_1_v2/interface_audit_v2c/'; IDX = J(P(ref + 'INTERFACE_EXPORT_INDEX.json')); fs = {x['file'][:-4]: x['file'] for x in IDX['S11_soft1']['files']}
parents = {n: {'path': ref + 'S11_soft1/' + fs[n], 'sha256': fsha(P(ref + 'S11_soft1/' + fs[n]))} for n in [f'stateRing{k}' for k in (1, 2, 3)] + [f'stateHole{k}' for k in (1, 2, 3)]}
m = {'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4Manifest.v1', 'experiment': 'LP2B2-V2D-E4 (E4CAD, E4)',
 'release': {'title': 'LP2-B2.1-WP2-R5B Complete Boundary-Contract Qualification', 'source': 'investigator release with cumulative budget extension 4 -> 5 (pasted verbatim, r5b/RELEASE_ASSIGNMENT.md)',
             'sha256': fsha(os.path.join(SD, 'RELEASE_ASSIGNMENT.md'))},
 'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6104196364', 'commit': HEAD},
 'reviewedHead': HEAD, 'readiness': {'path': RP, 'sha256': RSHA, 'status': RD['status'], 'pinsRehashed': len(present), 'pinsChanged': changed, 'pinsNotFiles': missing},
 'historicalComparatorE3': RD['basedOn']['negativeComparatorE3'], 'parentByteExports': parents,
 'fixedParameters': {'Hgrad': 1.10, 'Hedge_ring_mm': 1.75, 'Hedge_hole_mm': 0.31, 'ringSubArcsPerCircle': 76, 'holeSubArcsPerCircle': 152},
 'drivers': {'template': RD['e4']['driverTemplate'], 'sha256': DR['drivers'], 'instantiation': '__HEAD__, __RSHA__, __ARM__ only', 'outputRoot': RD['e4']['outputRoot'],
             'sessions': 'one clean MATLAB session per arm; E4CAD first; E4 only after the launch gate'},
 'acceptance': {'pinned': RD['e4']['acceptance']['script'],
                'safeguards': {'e4cadVerify': wp('scripts/g2/lp2b2v2d/lp2b2v2d_e4cad_verify.py'), 'launchGate': wp('scripts/g2/lp2b2v2d/lp2b2v2d_e4cad_gate.py'),
                               'e4Supplement': wp('scripts/g2/lp2b2v2d/lp2b2v2d_e4_supplement.py'), 'protectionGuard': wp('scripts/g2/lp2b2v2d/lp2b2v2d_r5b_protected.py'),
                               'selftest': {**wp('scripts/g2/lp2b2v2d/lp2b2v2d_r5b_selftest.py'), 'record': 'r5b/R5B_SELFTEST.json', 'recordSHA256': fsha(os.path.join(SD, 'R5B_SELFTEST.json')),
                                            'cases': ST['count'], 'allAsExpected': ST['allAsExpected']}},
                'verdictE4CAD': 'E4CAD_PASS only if the pinned --cad verdict AND the independent dl verification pass; the launch gate (also binding the full hashes) must pass before E4',
                'verdictE4': 'E4_PASS only if the pinned --mesh verdict AND the supplement give E4_PASS'},
 'preflight': {'callGraphs': {k: {'files': v['files'], 'solverReachable': v['solverReachable']} for k, v in CG.items() if isinstance(v, dict) and 'files' in v}, 'callGraphPass': CG['pass'],
               'calls': CG['calls'], 'initialization': {'pass': CG['initialization']['pass'], 'checks': CG['initialization']['checks']}, 'jsonPrecision': CG['jsonPrecision'],
               'protected': {'pass': PRO['pass'], 'unionFiles': PRO['unionFiles'], 'unionManifestSHA256': PRO['unionManifestSHA256'], 'criteria': PRO['criteria']},
               'archives': {'pass': ARC['pass'], 'count': len(ARC['relevant']) + len(ARC['inherited'])}},
 'protection': {'unionFiles': 1762, 'unionManifestSHA256': U1762, 'preExistingWP2R1': 'exactly the two recovery_v2b paths and hashes of the original v2b archive record at d22b0ec'},
 'budget': {'consumedBefore': 4, 'capBefore': 4, 'capAfterRelease': 5, 'e4cad': 0, 'e4': 1, 'rule': 'E4 is charged whenever generateMesh is invoked, regardless of the outcome; maximum one additional generation'},
 'stop': {'E4CAD_HOLD': 'documented HOLD; E4 not launched', 'E4_PASS': 'REVIEW_STOP_LP2B2_1_V2D_E4_PASS (independent review before any S12 campaign preparation)', 'E4_HOLD': 'specific documented HOLD',
          'never': 'retry, tuning, fallback, repair, S12 CAD or mesh, FEM, SIF, G, GO, STATE, S13, crack extension, merge'}}
assert not changed and not missing and CG['pass'] and PRO['pass'] and PRO['unionManifestSHA256'] == U1762 and ARC['pass'] and ST['allAsExpected']
assert not os.path.exists(OUT); json.dump(m, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('manifest', len(present), 'pins re-hashed, changed', changed, 'missing', missing, 'callgraph', CG['pass'], 'protected', PRO['unionFiles'], PRO['unionManifestSHA256'][:12], 'archives', m['preflight']['archives'])
