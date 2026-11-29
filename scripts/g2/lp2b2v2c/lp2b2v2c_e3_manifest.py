"""Write the LP2-B2.1-WP2-R4B E3 EXECUTION MANIFEST before MATLAB (docs/research/G2_LP2B2_1_evidence/r4b/E3_MANIFEST.json): the release (verbatim),
review 6103176058, the reviewed head, the E3 readiness SHA-256 and EVERY pin inside it and inside the inherited v2c experiment readiness (re-hashed),
the historical E2 comparator, the instantiated driver, the pinned acceptance, the supplementary verification and its zero-mesh self-test, the
preflight (static call graphs incl. evalc-invoked functions, initialization, protection guard 1617 full digest, 25 archives, attempt folders),
the budget and the stop rules. usage: python -I lp2b2v2c_e3_manifest.py <execRepo> <worktree> <scratchR4bDir> <scratchRoot> <out.json>"""
import hashlib, json, os, sys
R, WT, SD, SR, OUT = sys.argv[1:6]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); P = lambda r: os.path.join(R, *r.split('/')); J = lambda p: json.load(open(p, encoding='utf-8'))
HEAD = '0983794d5fd53853221229e401a7c5a1d61788c8'; RP = 'matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json'; RSHA = fsha(P(RP)); RD = J(P(RP))
assert RSHA == '1323d2deac76c9c64f4e0732141cf5ddc95a5b341ca64d5d32d56c2f221ec62a'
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
walk(RD); walk(J(P('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json')))
present = {k: v for k, v in pins.items() if os.path.isfile(P(k))}; missing = sorted(k for k in pins if not os.path.isfile(P(k))); changed = sorted(k for k, v in present.items() if fsha(P(k)) != v)
DR = J(os.path.join(SD, 'DRIVER.json')); assert fsha(os.path.join(SD, 's_E3.m')) == DR['driver']
ST = J(os.path.join(SD, 'E3_SUPPLEMENT_SELFTEST.json')); CG = J(P('outputs/g2_lp2b2_1_v2/gradation_r4b_preflight/callgraph/V2C_R3B_CALLGRAPH.json'))
PRO = J(os.path.join(SR, 'b0P.json')); ARC = J(os.path.join(SR, 'b0A.json'))
wp = lambda r: {'path': r, 'sha256': fsha(os.path.join(WT, *r.split('/')))}
m = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CE3Manifest.v1', 'experiment': 'LP2B2-V2C-E / E3',
 'release': {'title': 'LP2-B2.1-WP2-R4B E3 Global Gradation Qualification', 'source': 'investigator release (pasted verbatim, r4b/RELEASE_ASSIGNMENT.md)', 'sha256': fsha(os.path.join(SD, 'RELEASE_ASSIGNMENT.md'))},
 'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103176058', 'commit': HEAD},
 'reviewedHead': HEAD, 'readiness': {'path': RP, 'sha256': RSHA, 'status': RD['status'], 'pinsRehashed': len(present), 'pinsChanged': changed, 'pinsNotFiles': missing},
 'historicalComparatorE2': RD['basedOn']['historicalComparatorE2'],
 'driver': {'template': RD['e3']['driverTemplate'], 'sha256': DR['driver'], 'instantiation': '__HEAD__ and __RSHA__ only', 'outputRoot': RD['e3']['outputRoot']},
 'acceptance': {'pinned': RD['e3']['acceptance']['script'], 'supplement': wp('scripts/g2/lp2b2v2c/lp2b2v2c_e3_supplement.py'),
                'supplementSelftest': {**wp('scripts/g2/lp2b2v2c/lp2b2v2c_e3_supplement_selftest.py'), 'record': 'r4b/E3_SUPPLEMENT_SELFTEST.json', 'recordSHA256': fsha(os.path.join(SD, 'E3_SUPPLEMENT_SELFTEST.json')),
                                       'cases': len(ST['cases']), 'allAsExpected': ST['allAsExpected']},
                'protectionGuard': wp('scripts/g2/lp2b2v2c/lp2b2v2c_r4b_protected.py'), 'verdict': 'E3_PASS only if the pinned acceptance AND the supplement give E3_PASS'},
 'preflight': {'callGraphs': {k: {'files': v['files'], 'solverReachable': v['solverReachable']} for k, v in CG.items() if isinstance(v, dict) and 'files' in v}, 'callGraphPass': CG['pass'],
               'initialization': {'pass': CG['initialization']['pass'], 'checks': CG['initialization']['checks']},
               'protected': {'pass': PRO['pass'], 'unionFiles': PRO['unionFiles'], 'unionManifestSHA256': PRO['unionManifestSHA256'], 'criteria': PRO['r4aCriteria']},
               'archives': {'pass': ARC['pass'], 'count': len(ARC['relevant']) + len(ARC['inherited'])},
               'attemptFolders': {'pilot_v1/H': 'present, empty', 'pilot_v2b': sorted(os.listdir(P('outputs/g2_lp2b2_1_v2/pilot_v2b'))), 'experiment_v2c': sorted(os.listdir(P('outputs/g2_lp2b2_1_v2/experiment_v2c'))),
                                  'experiment_v2c_e3Absent': not os.path.exists(P('outputs/g2_lp2b2_1_v2/experiment_v2c_e3'))}},
 'budget': {'consumedBefore': 3, 'cap': 4, 'e3': 'at most 1 generateMesh method call; charged if invoked regardless of the outcome'},
 'execution': {'perLaunch': 'pre-start check (>= 8.2 GiB, no MATLAB, removable D:), one clean session, exec clone exactly at the reviewed head and clean',
               'post': 'verifier --attempt -> audit (soft1) -> R4B protection guard -> pinned lp2b2v2c_e3_accept.py -> lp2b2v2c_e3_supplement.py',
               'stop': 'E3_PASS in both -> REVIEW_STOP_LP2B2_1_V2C_E3_PASS; otherwise a specific E3 HOLD; no retry, alternative Hgrad, fallback, repair'}}
m['pass'] = bool(not changed and not missing and ST['allAsExpected'] and CG['pass'] and PRO['pass'] and PRO['unionManifestSHA256'] == '271861c230bcb41f138b0bd2ff211ea1db1869da5c4556033c4d28b083eb9126'
                 and ARC['pass'] and m['preflight']['archives']['count'] == 25 and m['preflight']['attemptFolders']['experiment_v2c_e3Absent'])
assert not os.path.exists(OUT), OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(m, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('manifest', 'PASS' if m['pass'] else 'FAIL', 'pins', len(present), 'changed', changed, 'notFiles', missing)
