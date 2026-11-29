"""Write the LP2-B2.1-WP2-R3C EXECUTION MANIFEST of LP2B2-V2C-E before E0 (docs/research/G2_LP2B2_1_evidence/r3c/EXPERIMENT_MANIFEST.json).
Binds the investigator release (verbatim), the independent review, the reviewed head, the FULL readiness SHA-256 and every pin inside it
(re-hashed), the driver template and the three instantiated drivers, the pinned classifier, the supplementary verification and its zero-mesh
self-test, the verifier and the audit, the preflight records, the budget and the order / stop rules.
usage: python -I lp2b2v2c_experiment_manifest.py <execRepo> <worktree> <scratchR3cDir> <scratchRoot> <out.json>"""
import hashlib, json, os, sys
R, WT, SD, SR, OUT = sys.argv[1:6]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); P = lambda r: os.path.join(R, *r.split('/')); J = lambda p: json.load(open(p, encoding='utf-8'))
HEAD = 'e3569259efc0a8836b94a1ff61e1ced41b360ba8'; RP = 'matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json'; RSHA = fsha(P(RP)); RD = J(P(RP))
assert RSHA == '66c6bca01e56ed7aff65c843877bb497faf0b3f131d86d4d7b36a2d8546ecde5'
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
walk(RD)
repoPins = {k: v for k, v in pins.items() if os.path.isfile(P(k))}; missing = sorted(k for k in pins if not os.path.isfile(P(k)))
changed = sorted(k for k, v in repoPins.items() if fsha(P(k)) != v)
DR = J(os.path.join(SD, 'DRIVERS.json'))
for a in ('E0', 'E1', 'E2'):
    assert fsha(os.path.join(SD, f's_{a}.m')) == DR['drivers'][a]
ST = J(os.path.join(SD, 'SUPPLEMENT_SELFTEST.json')); C2 = J(P('outputs/g2_lp2b2_1_v2/experiment_v2c_preflight/init_C2_corrected/C2_corrected.json'))
C4 = J(P('outputs/g2_lp2b2_1_v2/experiment_v2c_preflight/init_C4_block/C4_block.json')); CG = J(P('outputs/g2_lp2b2_1_v2/experiment_v2c_preflight/callgraph/V2C_R3B_CALLGRAPH.json'))
PRO = J(os.path.join(SR, 'c0P.json')); ARC = J(os.path.join(SR, 'c0A.json'))
hv2b = J(P('outputs/g2_lp2b2_1_v2/pilot_v2b/H_driver/PROFILE_DETAIL.json')); hv1 = J(P('outputs/g2_lp2b2_1_v2/pilot_v1/H_driver/PILOT_CALLS.json'))
consumed = hv2b['generateMeshMethodCalls'] + hv1['calls']['generateMesh']
wp = lambda r: {'path': r, 'sha256': fsha(os.path.join(WT, *r.split('/')))}
m = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentManifest.v1', 'experiment': 'LP2B2-V2C-E',
 'release': {'title': 'LP2-B2.1-WP2-R3C Controlled v2c Interface Experiment', 'source': 'investigator release in the research conversation (pasted verbatim, r3c/RELEASE_ASSIGNMENT.md)', 'sha256': fsha(os.path.join(SD, 'RELEASE_ASSIGNMENT.md')),
             'scope': 'non-S12 experiment E0-E2 on the pinned soft1 S11 fixture only; at most two generateMesh method calls; cumulative <= 3 of 4; no S12 CAD or mesh, FEM, SIF, G, GO, STATE, S13, crack extension or merge'},
 'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6102953223', 'commit': HEAD},
 'reviewedHead': HEAD, 'readiness': {'path': RP, 'sha256': RSHA, 'status': RD['status'], 'pinsInRepo': len(repoPins), 'pinsChanged': changed, 'pinsNotFiles': missing},
 'drivers': {'template': RD['experiment']['driverTemplate'], 'instantiation': 'placeholders __HEAD__, __RSHA__, __ARM__ only', 'sha256': DR['drivers'], 'outputRoot': RD['experiment']['outputRoot']},
 'acceptance': {'pinnedClassifier': {'path': 'scripts/g2/lp2b2v2c/lp2b2v2c_experiment_accept.py', 'sha256': fsha(P('scripts/g2/lp2b2v2c/lp2b2v2c_experiment_accept.py')), 'role': 'required, unchanged'},
                'supplement': {**wp('scripts/g2/lp2b2v2c/lp2b2v2c_experiment_supplement.py'), 'role': 'required supplementary safeguards of review 6102953223 (frozen before E0; read-only)'},
                'supplementSelftest': {**wp('scripts/g2/lp2b2v2c/lp2b2v2c_experiment_supplement_selftest.py'), 'record': 'r3c/SUPPLEMENT_SELFTEST.json', 'recordSHA256': fsha(os.path.join(SD, 'SUPPLEMENT_SELFTEST.json')),
                                       'cases': len(ST['cases']), 'allAsExpected': ST['allAsExpected'], 'meshes': 0},
                'verifier': {'path': 'scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py', 'sha256': fsha(P('scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py'))},
                'audit': {'path': 'scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py', 'sha256': fsha(P('scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py'))},
                'armVerdict': 'an arm passes only if BOTH the pinned classifier and the supplement give the passing verdict (E0_PASS; REPRODUCED for E1; E2_PASS)'},
 'preflight': {'initializationControls': {'C2': C2['pass'], 'C4': C4['pass'], 'C4block': {k: C4['block'][k] for k in ('gatesPassed', 'gatesTotal', 'kernelT3', 'collarT3', 'topologyEqualsAcceptedS11')}},
               'callGraphs': {k: {'files': v['files'], 'solverReachable': v['solverReachable']} for k, v in CG.items() if isinstance(v, dict) and 'files' in v}, 'callGraphPass': CG['pass'],
               'protected': {'pass': PRO['pass'], 'unionFiles': PRO['unionFiles'], 'unionManifestSHA256': PRO['unionManifestSHA256'], 'unchangedSinceR3B': PRO.get('unchangedSincePrevious')},
               'archives': {'pass': ARC['pass'], 'count': len(ARC['relevant']) + len(ARC['inherited']), 'offDeviceRemovable': ARC['offDeviceDriveType'] == 2},
               'historicalAttempts': {'pilot_v1/H': 'present, empty', 'pilot_v2b': sorted(os.listdir(P('outputs/g2_lp2b2_1_v2/pilot_v2b'))), 'experimentRootAbsent': not os.path.exists(P(RD['experiment']['outputRoot']))},
               'softwareQualification': RD['softwareQualification']['matlab']},
 'budget': {'cumulativeConsumedBefore': consumed, 'cap': 4, 'maxThisAssignment': 2, 'cumulativeMaxAfter': consumed + 2, 'accounting': RD['experiment']['accounting']},
 'execution': {'order': ['E0', 'E1', 'E2'], 'perLaunch': RD['experiment']['procedure'][0],
               'postArm': {'E0': 'pinned classifier E0 + supplement E0 (+ protected check)',
                           'E1': 'verifier --attempt -> audit -> protected check -> pinned classifier E1 --previous E0 -> supplement E1 --previous supE0',
                           'E2': 'verifier --attempt -> audit -> protected check -> pinned classifier E2 --previous E0 E1 -> supplement E2 --previous supE0 supE1'},
               'stop': 'E0 not PASS in both -> HOLD before E1; E1 not REPRODUCED in both -> stop (NOT_REPRODUCED review stop, or HOLD for UNRELATED); E2 not PASS in both -> HOLD; no retry, tuning, fallback or repair',
               'protectedUnion': {'files': PRO['unionFiles'], 'prefix': PRO['unionManifestSHA256'][:12]}}}
m['pass'] = bool(not changed and not missing and ST['allAsExpected'] and C2['pass'] and C4['pass'] and CG['pass'] and PRO['pass'] and PRO['unionFiles'] == 1446 and ARC['pass']
                 and m['preflight']['archives']['count'] == 23 and consumed == 1 and m['preflight']['historicalAttempts']['experimentRootAbsent'])
assert not os.path.exists(OUT), OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(m, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('manifest', 'PASS' if m['pass'] else 'FAIL', 'pins', len(repoPins), 'changed', changed, 'notFiles', missing, 'consumed', consumed)
