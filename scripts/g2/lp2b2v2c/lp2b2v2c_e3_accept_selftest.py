"""Zero-mesh controls of lp2b2v2c_e3_accept.py (temporary folder; no MATLAB, no CAD, no mesh; read-only on the repository). A synthetic E3 record
is built from the REAL accepted S11 soft1 arrays (interface = parent) with the independent Python verifier run on its export. Positive: E3_PASS.
Negatives: Hgrad 1.12 recorded, exterior control Hgrad 1.12, neighbour ratio 1.85 (Q04 false and audit Q false), min angle 19.9, T3 40001, one
named applicable check missing, a protected-block check false, I3 false in Python, I2 false in MATLAB, parent byte mismatch, two generations,
a solver call, wrong head, wrong readiness SHA, protected union changed, a non-informative failure in failedChecks, an exception.
usage: python -P lp2b2v2c_e3_accept_selftest.py <repo> <acceptScript> <verifierScript> <readiness.json> <reviewedHead> <out.json>"""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
REPO, ACC, VER, RDP, HEAD, OUT = sys.argv[1:7]
RD = json.load(open(RDP, encoding='utf-8')); STS = RD['fixture']['state']['sha256']
tmp = tempfile.mkdtemp(prefix='v2ce3_'); rr = os.path.join(tmp, 'repo'); os.makedirs(os.path.join(rr, 'matlab', 'g2', 'lp2b2v2c'))
shutil.copyfile(RDP, os.path.join(rr, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_E3_READINESS.json')); RSHA = hashlib.sha256(open(RDP, 'rb').read()).hexdigest()
REF = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); dst = os.path.join(rr, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); shutil.copytree(REF, dst)
st = os.path.join(rr, *RD['fixture']['state']['path'].split('/')); os.makedirs(os.path.dirname(st)); shutil.copyfile(os.path.join(REPO, *RD['fixture']['state']['path'].split('/')), st)
IDX = json.load(open(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8')); fs = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}
base = os.path.join(tmp, '_x'); xd = os.path.join(base, 'export'); os.makedirs(xd); IX = []
XREQ = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline']
src = {'X3': 'X3', 'T3': 'T3', 'X6': 'X6', 'T6': 'T6', 'owner': 'annulusOf', 'crackPolyline': 'crackPolyline'}
for n in XREQ:
    if n in src:
        shutil.copyfile(os.path.join(REF, 'S11_soft1', fs[src[n]]['file']), os.path.join(xd, n + '.f64')); IX.append({'file': n + '.f64', 'shape': fs[src[n]]['shape'], 'class': 'double'})
    else:
        open(os.path.join(xd, n + '.f64'), 'wb').write(b'\0' * 8); IX.append({'file': n + '.f64', 'shape': [1, 1], 'class': 'double'})
for k in (1, 2, 3):
    shutil.copyfile(os.path.join(REF, 'S11_soft1', fs[f'stateRing{k}']['file']), os.path.join(xd, f'parentRing{k}.f64')); IX.append({'file': f'parentRing{k}.f64', 'shape': fs[f'stateRing{k}']['shape'], 'class': 'double'})
json.dump(IX, open(os.path.join(xd, 'RAW_INDEX.json'), 'w')); json.dump({'state': RD['fixture']['state']['path'], 'stateSHA256': STS}, open(os.path.join(xd, 'PARENT_PINS.json'), 'w'))
vj0 = os.path.join(base, 'verify.json'); subprocess.run([sys.executable, '-P', VER, '--attempt', xd, rr, vj0], capture_output=True, text=True); V0 = json.load(open(vj0))
Q = [{'ring': r, 'quadrant_deg': [a, a + 90], 'equal': True} for r in (1, 2, 3) for a in (0, 90, 180, 270)]
INI = {'pass': True, 'checks': {'resolvedIsPinnedFile': True, 'fileSHA256': True, 'vendorDigest': True, 'noShadow': True}}
ck = {n: True for n in RD['e2']['applicable64']}; ck.update({n: False for n in RD['e2']['informative64']})
A0 = {'arm': 'E3', 'hgrad': 1.1, 'stage': 'KINKED_PROTECTED_MESH_JOIN_PASS', 'joinPass': True, 'initialization': INI, 'stateSHA256': STS, 'checks': ck, 'failedChecks': list(RD['e2']['informative64']),
      'quadrants': Q, 'interface': {'checks': V0['checks'], 'failed': V0['failed']}, 'exterior': {'summary': {'controls': {'Hgrad': 1.1}}}}
K0 = {'arm': 'E3', 'head': HEAD, 'readinessSHA256': RSHA, 'exception': '', 'generateMeshMethodCalls': 1, 'generateMeshRegexTotal': 6, 'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0,
      'rows': [{'FunctionName': 'EquationModel.generateMesh', 'NumCalls': 1}, {'FunctionName': 'EquationModel.generateMesh>getValidLocalSizes', 'NumCalls': 3},
               {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic', 'NumCalls': 1}, {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic>projectEdgeNodesToCurves', 'NumCalls': 1}]}
AU0 = {'checks': {n: True for n in RD['e2']['auditHard']}, 'info': {'quality': {'T3': 33500, 'minAngle_deg': 22.4, 'maxNeighborRatio': 1.70}}}
res = {}
def run(name, A=None, K=None, V=None, AU=None, prot=True, expect='E3_HOLD', mutate=None, log='ok'):
    d = os.path.join(tmp, name); ad = os.path.join(d, 'arm'); dd = os.path.join(d, 'drv'); os.makedirs(dd); shutil.copytree(xd, os.path.join(ad, 'export'))
    if mutate:
        mutate(ad)
    open(os.path.join(ad, 'ARM_ARRAYS.mat'), 'wb').write(b'syn'); A = copy.deepcopy(A if A is not None else A0); A['arraysFileSHA256'] = hashlib.sha256(b'syn').hexdigest()
    json.dump(A, open(os.path.join(ad, 'ARM.json'), 'w')); json.dump(K if K is not None else K0, open(os.path.join(dd, 'ARM_CALLS.json'), 'w')); open(os.path.join(d, 'log'), 'w').write(log)
    vj = os.path.join(d, 'v.json'); json.dump(V if V is not None else V0, open(vj, 'w')); aj = os.path.join(d, 'a.json'); json.dump(AU if AU is not None else AU0, open(aj, 'w'))
    pj = os.path.join(d, 'p.json'); json.dump({'pass': prot, 'unionFiles': 10, 'unionManifestSHA256': 'abc123'}, open(pj, 'w')); out = os.path.join(d, 'o.json')
    p = subprocess.run([sys.executable, '-P', ACC, rr, ad, dd, os.path.join(d, 'log'), vj, aj, pj, '10', 'abc', HEAD, out], capture_output=True, text=True)
    v = json.load(open(out))['verdict'] if os.path.isfile(out) else 'ERROR:' + p.stderr[-300:]
    res[name] = {'verdict': v, 'expected': expect, 'asExpected': v == expect}
def m(**kw):
    a = copy.deepcopy(A0); a.update(kw); return a
run('E3_pass', expect='E3_PASS')
run('hgrad_recorded_1p12', A=m(hgrad=1.12))
run('exterior_control_1p12', A=m(exterior={'summary': {'controls': {'Hgrad': 1.12}}}))
run('ratio_1p85', A=m(checks=dict(ck, Q04_maxNeighborRatioAtMost1p8=False)), AU=dict(AU0, checks=dict(AU0['checks'], Q_quality=False), info={'quality': dict(AU0['info']['quality'], maxNeighborRatio=1.85)}))
run('minAngle_19p9', AU=dict(AU0, info={'quality': dict(AU0['info']['quality'], minAngle_deg=19.9)}))
run('T3_40001', AU=dict(AU0, info={'quality': dict(AU0['info']['quality'], T3=40001)}))
c2 = dict(ck); c2.pop('Q09_allQAnnuliInsideCore'); run('missing_named_check', A=m(checks=c2))
run('block_check_false', A=m(checks=dict(ck, B_X1_blockTopology=False)))
V3 = copy.deepcopy(V0); V3['checks']['I3_noUncontrolledNodes'] = False; run('python_I3_false', V=V3)
run('matlab_I2_false', A=m(interface={'checks': dict(V0['checks'], I2_parentCoordinates=False), 'failed': ['I2_parentCoordinates']}))
def flip(ad):
    p = os.path.join(ad, 'export', 'parentRing3.f64'); b = bytearray(open(p, 'rb').read()); b[5] ^= 1; open(p, 'wb').write(bytes(b))
run('parent_byte_mismatch', mutate=flip)
run('two_generations', K=dict(K0, generateMeshMethodCalls=2))
run('solver_call', K=dict(K0, solverFunctions=1))
run('wrong_head', K=dict(K0, head='0' * 40))
run('wrong_readiness_sha', K=dict(K0, readinessSHA256='0' * 64))
run('protected_changed', prot=False)
run('noninformative_failure', A=m(failedChecks=list(RD['e2']['informative64']) + ['A12_physicalClearance']))
run('exception', K=dict(K0, exception='X:Y boom'))
out = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CE3AcceptSelftest.v1', 'cases': res, 'allAsExpected': all(v['asExpected'] for v in res.values()), 'verifierOnSyntheticE3': {'pass': V0['pass'], 'failed': V0['failed']}, 'meshes': 0}
json.dump(out, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
for k, v in res.items():
    print(k, v['verdict'], 'expected', v['expected'], v['asExpected'])
print('ALL_AS_EXPECTED', out['allAsExpected'], 'cases', len(res))
