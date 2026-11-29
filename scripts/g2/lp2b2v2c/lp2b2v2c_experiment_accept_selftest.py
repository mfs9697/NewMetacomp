"""Self-test of lp2b2v2c_experiment_accept.py on SYNTHETIC arm records (temporary folder; no MATLAB, no mesh, no repository write).
Cases: E0 pass / E0 with one generation (hold); E1 REPRODUCED (narrow-gap quadrant changed, I1 failed in both); NOT_REPRODUCED; UNRELATED by
a tip-side quadrant change, by a ring-2 change, by an exception, by two generations, by disagreement between MATLAB and Python, by a join
HOLD, by a missing E0 prerequisite; E2 pass; E2 hold by a failed applicable check, by a failed Python verifier, by a failed audit, by an
E1 that was NOT_REPRODUCED.
usage: python -I lp2b2v2c_experiment_accept_selftest.py <acceptScript> <out.json>"""
import copy, hashlib, json, os, subprocess, sys, tempfile
ACC, OUT = sys.argv[1:3]
REQ = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline',
       'parentRing1', 'parentRing2', 'parentRing3']
tmp = tempfile.mkdtemp(prefix='v2cacc_'); res = {}


def quads(changed=()):
    return [{'ring': r, 'quadrant_deg': [q, q + 90], 'equal': (r, q) not in changed} for r in (1, 2, 3) for q in (0, 90, 180, 270)]


def make(name, arm, A, K, V=None, AU=None, prot=True, log='ok\n'):
    d = os.path.join(tmp, name); ad = os.path.join(d, 'arm'); dd = os.path.join(d, 'drv'); xd = os.path.join(ad, 'export'); os.makedirs(xd); os.makedirs(dd)
    if arm != 'E0':
        open(os.path.join(ad, 'ARM_ARRAYS.mat'), 'wb').write(b'synthetic'); A['arraysFileSHA256'] = hashlib.sha256(b'synthetic').hexdigest()
        json.dump([{'file': r + '.f64', 'shape': [1], 'class': 'double'} for r in REQ], open(os.path.join(xd, 'RAW_INDEX.json'), 'w'))
        for r in REQ:
            open(os.path.join(xd, r + '.f64'), 'wb').write(b'\0' * 8)
        json.dump({'state': 's', 'stateSHA256': 'x'}, open(os.path.join(xd, 'PARENT_PINS.json'), 'w'))
    json.dump(A, open(os.path.join(ad, 'ARM.json'), 'w')); json.dump(K, open(os.path.join(dd, 'ARM_CALLS.json'), 'w'))
    open(os.path.join(d, 'log.txt'), 'w').write(log)
    vj = os.path.join(d, 'v.json'); aj = os.path.join(d, 'a.json'); pj = os.path.join(d, 'p.json')
    json.dump(V, open(vj, 'w')) if V is not None else None; json.dump(AU, open(aj, 'w')) if AU is not None else None
    json.dump({'pass': prot, 'unionFiles': 10, 'unionManifestSHA256': 'abc123'}, open(pj, 'w'))
    return ad, dd, os.path.join(d, 'log.txt'), vj if V is not None else '-', aj if AU is not None else '-', pj


def run(name, arm, A, K, V=None, AU=None, prev=(), expect=None, **kw):
    ad, dd, lg, vj, aj, pj = make(name, arm, A, K, V, AU, **kw); out = os.path.join(tmp, name, 'verdict.json')
    cmd = [sys.executable, '-I', ACC, arm, ad, dd, lg, vj, aj, pj, '10', 'abc', out] + (['--previous'] + list(prev) if prev else [])
    subprocess.run(cmd, capture_output=True, text=True); v = json.load(open(out))['verdict']
    res[name] = {'verdict': v, 'expected': expect, 'asExpected': v == expect}; return out


K0 = {'exception': '', 'generateMeshMethodCalls': 0, 'solverFunctions': 0}; K1 = dict(K0, generateMeshMethodCalls=1)
e0ok = run('E0_pass', 'E0', {'pass': True, 'e0': {'a': True, 'b': True}}, K0, expect='E0_PASS')
run('E0_oneGeneration', 'E0', {'pass': True, 'e0': {'a': True}}, K1, expect='E0_HOLD')
A1 = {'joinPass': True, 'quadrants': quads({(1, 0)}), 'interface': {'failed': ['I1_count76', 'I2_parentCoordinates'], 'pass': False}}
Vf = {'failed': ['I1_count76', 'I2_parentCoordinates'], 'pass': False, 'parentStatePinVerified': True}; Vp = {'failed': [], 'pass': True, 'parentStatePinVerified': True}
e1rep = run('E1_reproduced', 'E1', copy.deepcopy(A1), K1, Vf, prev=[e0ok], expect='REPRODUCED')
e1not = run('E1_notReproduced', 'E1', dict(A1, quadrants=quads(), interface={'failed': [], 'pass': True}), K1, Vp, prev=[e0ok], expect='NOT_REPRODUCED')
run('E1_tipSideChange', 'E1', dict(A1, quadrants=quads({(1, 0), (1, 90)})), K1, Vf, prev=[e0ok], expect='UNRELATED')
run('E1_ring2Change', 'E1', dict(A1, quadrants=quads({(1, 0), (2, 180)})), K1, Vf, prev=[e0ok], expect='UNRELATED')
run('E1_exception', 'E1', copy.deepcopy(A1), dict(K1, exception='X:Y boom'), Vf, prev=[e0ok], expect='UNRELATED')
run('E1_twoGenerations', 'E1', copy.deepcopy(A1), dict(K1, generateMeshMethodCalls=2), Vf, prev=[e0ok], expect='UNRELATED')
run('E1_pythonDisagrees', 'E1', copy.deepcopy(A1), K1, Vp, prev=[e0ok], expect='UNRELATED')
run('E1_joinHold', 'E1', dict(A1, joinPass=False), K1, Vf, prev=[e0ok], expect='UNRELATED')
run('E1_noE0', 'E1', copy.deepcopy(A1), K1, Vf, prev=[], expect='UNRELATED')
apps = ['c%02d' % i for i in range(60)]
A2 = {'joinPass': True, 'quadrants': quads(), 'interface': {'failed': [], 'pass': True, 'info': {'bitwise': [True] * 3}}, 'checkNamesEqualReadiness': True, 'applicable64': apps,
      'applicable64Failed': [], 'informative64': ['L01', 'L04', 'L05', 'E01'], 'informative64Values': [True, False, False, False]}
AUp = {'pass': True, 'failed': []}
run('E2_pass', 'E2', copy.deepcopy(A2), K1, Vp, AUp, prev=[e0ok, e1rep], expect='E2_PASS')
run('E2_applicableFailed', 'E2', dict(A2, applicable64Failed=['c03']), K1, Vp, AUp, prev=[e0ok, e1rep], expect='E2_HOLD')
run('E2_pythonFailed', 'E2', copy.deepcopy(A2), K1, dict(Vp, pass_=0, failed=['I3_noUncontrolledNodes'], **{'pass': False}), AUp, prev=[e0ok, e1rep], expect='E2_HOLD')
run('E2_auditFailed', 'E2', copy.deepcopy(A2), K1, Vp, {'pass': False, 'failed': ['R_ringHoleConforming']}, prev=[e0ok, e1rep], expect='E2_HOLD')
run('E2_afterNotReproduced', 'E2', copy.deepcopy(A2), K1, Vp, AUp, prev=[e0ok, e1not], expect='E2_HOLD')
run('E2_protectedChanged', 'E2', copy.deepcopy(A2), K1, Vp, AUp, prev=[e0ok, e1rep], expect='E2_HOLD', prot=False)
out = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentAcceptSelftest.v1', 'cases': res, 'allAsExpected': all(v['asExpected'] for v in res.values()), 'synthetic': True}
json.dump(out, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
for k, v in res.items():
    print(k, v['verdict'], 'expected', v['expected'], v['asExpected'])
print('ALL_AS_EXPECTED', out['allAsExpected'])
