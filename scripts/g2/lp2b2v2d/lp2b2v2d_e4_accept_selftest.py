"""Zero-mesh controls of lp2b2v2d_e4_accept.py (temporary folder; no MATLAB, no CAD, no mesh; read-only on the repository).
--mesh: a synthetic E4 record is built from the REAL accepted S11 soft1 arrays (rings and holes = the parents) with BOTH independent Python
verifiers run on its export; the exterior summary is the historical E3 summary with the v2d differences (holes 152 edges, +444 CAD edges and
vertices, Hedge_hole 0.31). Positive: E4_PASS. Negatives: the REAL E3 arrays as the arm (156-gon holes, both verifiers on them), hole parent byte
mismatch, MATLAB H2 false, Python H3 false, MATLAB hole error 2e-12 mm, one hole quadrant unequal, audit R_ringHoleConforming false, Hedge_hole
0.2327, exterior Hgrad 1.12, hole hedge edges [4 4 4], CAD edges +440, one named check missing, a 65th name, a non-informative failure, two
generations, no profiler method row, a solver call, wrong head, wrong readiness SHA, protected union changed, an exception.
--cad: positive E4CAD_PASS; one boolean false, a boolean missing, decsg 1, one generation, stage not CAD_ONLY_READY, arm E4.
usage: python -P lp2b2v2d_e4_accept_selftest.py <repo> <acceptScript> <ifVerifier> <holeVerifier> <readiness.json> <reviewedHead> <out.json>"""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
REPO, ACC, VER, HVER, RDP, HEAD, OUT = sys.argv[1:8]
RD = json.load(open(RDP, encoding='utf-8')); STS = RD['fixture']['state']['sha256']
tmp = tempfile.mkdtemp(prefix='v2de4_'); rr = os.path.join(tmp, 'repo'); os.makedirs(os.path.join(rr, 'matlab', 'g2', 'lp2b2v2d'))
shutil.copyfile(RDP, os.path.join(rr, 'matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json')); RSHA = hashlib.sha256(open(RDP, 'rb').read()).hexdigest()
V2 = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2'); REF = os.path.join(V2, 'interface_audit_v2c'); shutil.copytree(REF, os.path.join(rr, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'))
e3d = os.path.join(rr, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c_e3', 'E3'); os.makedirs(e3d); shutil.copyfile(os.path.join(V2, 'experiment_v2c_e3', 'E3', 'ARM.json'), os.path.join(e3d, 'ARM.json'))
st = os.path.join(rr, *RD['fixture']['state']['path'].split('/')); os.makedirs(os.path.dirname(st)); shutil.copyfile(os.path.join(REPO, *RD['fixture']['state']['path'].split('/')), st)
IDX = json.load(open(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8')); fs = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}
E3EX = os.path.join(V2, 'experiment_v2c_e3', 'E3', 'export'); e3ix = {x['file'][:-4]: x for x in json.load(open(os.path.join(E3EX, 'RAW_INDEX.json'), encoding='utf-8'))}
XREQ = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline']
src = {'X3': 'X3', 'T3': 'T3', 'X6': 'X6', 'T6': 'T6', 'owner': 'annulusOf', 'crackPolyline': 'crackPolyline'}
def export(xd, fromE3=False):
    os.makedirs(xd); IX = []
    for n in XREQ:
        if fromE3 and n in src:
            shutil.copyfile(os.path.join(E3EX, e3ix[n]['file']), os.path.join(xd, n + '.f64')); IX.append({'file': n + '.f64', 'shape': e3ix[n]['shape'], 'class': 'double'})
        elif n in src:
            shutil.copyfile(os.path.join(REF, 'S11_soft1', fs[src[n]]['file']), os.path.join(xd, n + '.f64')); IX.append({'file': n + '.f64', 'shape': fs[src[n]]['shape'], 'class': 'double'})
        else:
            open(os.path.join(xd, n + '.f64'), 'wb').write(b'\0' * 8); IX.append({'file': n + '.f64', 'shape': [1, 1], 'class': 'double'})
    for k in (1, 2, 3):
        for a, b in ((f'parentRing{k}', f'stateRing{k}'), (f'parentHole{k}', f'stateHole{k}')):
            shutil.copyfile(os.path.join(REF, 'S11_soft1', fs[b]['file']), os.path.join(xd, a + '.f64')); IX.append({'file': a + '.f64', 'shape': fs[b]['shape'], 'class': 'double'})
    json.dump(IX, open(os.path.join(xd, 'RAW_INDEX.json'), 'w')); json.dump({'state': RD['fixture']['state']['path'], 'stateSHA256': STS}, open(os.path.join(xd, 'PARENT_PINS.json'), 'w'))
    vj, hj = os.path.join(xd, '..', 'v.json'), os.path.join(xd, '..', 'h.json')
    subprocess.run([sys.executable, '-P', VER, '--attempt', xd, rr, vj], capture_output=True, text=True); subprocess.run([sys.executable, '-P', HVER, '--attempt', xd, rr, hj], capture_output=True, text=True)
    return json.load(open(vj)), json.load(open(hj))
base = os.path.join(tmp, '_x'); xd0 = os.path.join(base, 'export'); V0, H0 = export(xd0)
b3 = os.path.join(tmp, '_e3'); xd3 = os.path.join(b3, 'export'); V3, H3 = export(xd3, fromE3=True)
E3A = json.load(open(os.path.join(V2, 'experiment_v2c_e3', 'E3', 'ARM.json'), encoding='utf-8')); s3 = E3A['exterior']['summary']
s4 = copy.deepcopy(s3); s4['hedgeEdges'] = dict(s3['hedgeEdges'], holes=[152, 152, 152]); s4['cadEdges'] = s3['cadEdges'] + 444; s4['cadVertices'] = s3['cadVertices'] + 444; s4['holeHedge_mm'] = 0.31
Q = [{'ring': r, 'quadrant_deg': [a, a + 90], 'equal': True} for r in (1, 2, 3) for a in (0, 90, 180, 270)]
INI = {'pass': True, 'checks': {'resolvedIsPinnedFile': True, 'fileSHA256': True, 'vendorDigest': True, 'noShadow': True}}
ck = {n: True for n in RD['e4']['applicable64']}; ck.update({n: False for n in RD['e4']['informative64']})
A0 = {'arm': 'E4', 'hgrad': 1.1, 'holeHedge_mm': 0.31, 'stage': 'KINKED_PROTECTED_MESH_JOIN_PASS', 'joinPass': True, 'initialization': INI, 'stateSHA256': STS, 'checks': ck,
      'failedChecks': list(RD['e4']['informative64']), 'checkNamesEqualReadiness': True, 'quadrants': Q, 'holeQuadrants': Q,
      'interface': {'checks': V0['checks'], 'failed': V0['failed'], 'pass': V0['pass'], 'phaseMapPass': True, 'info': V0['info']},
      'holes': {'checks': H0['checks'], 'failed': H0['failed'], 'pass': H0['pass'], 'info': H0['info']}, 'exterior': {'summary': s4}}
ROWS = [{'FunctionName': 'EquationModel.generateMesh', 'Type': 'M-function', 'NumCalls': 1}, {'FunctionName': 'EquationModel.generateMesh>getValidLocalSizes', 'Type': 'M-subfunction', 'NumCalls': 3},
        {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic', 'Type': 'M-function', 'NumCalls': 1}, {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic>projectEdgeNodesToCurves', 'Type': 'M-subfunction', 'NumCalls': 1}]
K0 = {'arm': 'E4', 'head': HEAD, 'readinessSHA256': RSHA, 'exception': '', 'generateMeshMethodCalls': 1, 'generateMeshMethodRows': ['EquationModel.generateMesh'], 'generateMeshRegexTotal': 6,
      'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0, 'rows': ROWS}
AU0 = {'checks': {n: True for n in RD['e4']['auditHard']}, 'pass': True, 'failed': [], 'info': {'quality': {'T3': 31500, 'minAngle_deg': 23.9, 'maxNeighborRatio': 1.68}}}
res = {}
def run(name, A=None, K=None, V=None, HV=None, AU=None, prot=True, expect='E4_HOLD', mutate=None, log='ok', xsrc=None):
    d = os.path.join(tmp, name); ad = os.path.join(d, 'arm'); dd = os.path.join(d, 'drv'); os.makedirs(dd); shutil.copytree(xsrc or xd0, os.path.join(ad, 'export'))
    if mutate:
        mutate(ad)
    open(os.path.join(ad, 'ARM_ARRAYS.mat'), 'wb').write(b'syn'); A = copy.deepcopy(A if A is not None else A0); A['arraysFileSHA256'] = hashlib.sha256(b'syn').hexdigest()
    json.dump(A, open(os.path.join(ad, 'ARM.json'), 'w')); json.dump(K if K is not None else K0, open(os.path.join(dd, 'ARM_CALLS.json'), 'w')); open(os.path.join(d, 'log'), 'w').write(log)
    vj = os.path.join(d, 'v.json'); json.dump(V if V is not None else V0, open(vj, 'w')); hj = os.path.join(d, 'h.json'); json.dump(HV if HV is not None else H0, open(hj, 'w'))
    aj = os.path.join(d, 'a.json'); json.dump(AU if AU is not None else AU0, open(aj, 'w'))
    pj = os.path.join(d, 'p.json'); json.dump({'pass': prot, 'unionFiles': 10, 'unionManifestSHA256': 'abc123'}, open(pj, 'w')); out = os.path.join(d, 'o.json')
    p = subprocess.run([sys.executable, '-P', ACC, '--mesh', rr, ad, dd, os.path.join(d, 'log'), vj, hj, aj, pj, '10', 'abc', HEAD, out], capture_output=True, text=True)
    v = json.load(open(out)) if os.path.isfile(out) else {'verdict': 'ERROR:' + p.stderr[-300:], 'failed': None}
    res['mesh_' + name] = {'verdict': v['verdict'], 'failed': v['failed'], 'expected': expect, 'asExpected': v['verdict'] == expect}
def m(**kw):
    a = copy.deepcopy(A0); a.update(kw); return a
run('E4_pass', expect='E4_PASS')
run('E3_arrays_as_E4_156', A=m(holes={'checks': H3['checks'], 'failed': H3['failed'], 'pass': H3['pass'], 'info': H3['info']}, holeQuadrants=[dict(q, equal=False) for q in Q]), V=V3, HV=H3, xsrc=xd3,
    AU=dict(AU0, checks=dict(AU0['checks'], R_ringHoleConforming=False), **{'pass': False, 'failed': ['R_ringHoleConforming']}))
def flipH(ad):
    p = os.path.join(ad, 'export', 'parentHole2.f64'); b = bytearray(open(p, 'rb').read()); b[9] ^= 1; open(p, 'wb').write(bytes(b))
run('hole_parent_byte_mismatch', mutate=flipH)
run('matlab_H2_false', A=m(holes=dict(A0['holes'], checks=dict(H0['checks'], H2_parentCoordinates=False))))
H3f = copy.deepcopy(H0); H3f['checks']['H3_noUncontrolledNodes'] = False; run('python_H3_false', HV=H3f)
run('matlab_hole_error_2e-12', A=m(holes=dict(A0['holes'], info=dict(H0['info'], maxComponentDiff_mm=[0.0, 2e-12, 0.0]))))
run('hole_quadrant_unequal', A=m(holeQuadrants=[dict(q, equal=(i != 5)) for i, q in enumerate(Q)]))
run('audit_R_false', AU=dict(AU0, checks=dict(AU0['checks'], R_ringHoleConforming=False), **{'pass': False, 'failed': ['R_ringHoleConforming']}))
run('holeHedge_0p2327', A=m(holeHedge_mm=0.2327))
run('exterior_Hgrad_1p12', A=m(exterior={'summary': dict(s4, controls=dict(s4['controls'], Hgrad=1.12))}))
run('hole_hedge_edges_4', A=m(exterior={'summary': dict(s4, hedgeEdges=dict(s4['hedgeEdges'], holes=[4, 4, 4]))}))
run('cad_edges_plus440', A=m(exterior={'summary': dict(s4, cadEdges=s3['cadEdges'] + 440)}))
c2 = dict(ck); c2.pop('Q09_allQAnnuliInsideCore'); run('missing_named_check', A=m(checks=c2))
run('extra_65th_name', A=m(checks=dict(ck, Z99_extra=True)))
run('noninformative_failure', A=m(failedChecks=list(RD['e4']['informative64']) + ['A12_physicalClearance']))
run('two_generations', K=dict(K0, generateMeshMethodCalls=2))
run('no_profiler_method_row', K=dict(K0, rows=ROWS[1:], generateMeshRegexTotal=5))
run('solver_call', K=dict(K0, solverFunctions=1))
run('wrong_head', K=dict(K0, head='0' * 40))
run('wrong_readiness_sha', K=dict(K0, readinessSHA256='0' * 64))
run('protected_changed', prot=False)
run('exception', K=dict(K0, exception='X:Y boom'))
# --cad
NAMES = RD['e4']['e4cadBooleans']; C0 = {'arm': 'E4CAD', 'stage': 'CAD_ONLY_READY', 'pass': True, 'initialization': INI, 'stateSHA256': STS, 'e4cad': {n: True for n in NAMES}, 'holeSubArc_mm': [0.2395, 0.2823]}
KC = dict(K0, arm='E4CAD', generateMeshMethodCalls=0, generateMeshMethodRows=[], generateMeshRegexTotal=0, decsg=2, geometryFromEdges=2, rows=[])
def runc(name, A=None, K=None, expect='E4CAD_HOLD'):
    d = os.path.join(tmp, 'cad_' + name); ad = os.path.join(d, 'arm'); dd = os.path.join(d, 'drv'); os.makedirs(ad); os.makedirs(dd)
    json.dump(A if A is not None else C0, open(os.path.join(ad, 'ARM.json'), 'w')); json.dump(K if K is not None else KC, open(os.path.join(dd, 'ARM_CALLS.json'), 'w')); open(os.path.join(d, 'log'), 'w').write('ok')
    pj = os.path.join(d, 'p.json'); json.dump({'pass': True, 'unionFiles': 10, 'unionManifestSHA256': 'abc123'}, open(pj, 'w')); out = os.path.join(d, 'o.json')
    p = subprocess.run([sys.executable, '-P', ACC, '--cad', rr, ad, dd, os.path.join(d, 'log'), pj, '10', 'abc', HEAD, out], capture_output=True, text=True)
    v = json.load(open(out)) if os.path.isfile(out) else {'verdict': 'ERROR:' + p.stderr[-300:], 'failed': None}
    res['cad_' + name] = {'verdict': v['verdict'], 'failed': v['failed'], 'expected': expect, 'asExpected': v['verdict'] == expect}
runc('E4CAD_pass', expect='E4CAD_PASS')
runc('boolean_false', A=dict(C0, e4cad=dict(C0['e4cad'], holeEdges152=False)))
e_ = dict(C0['e4cad']); e_.pop('holeHedgeAboveLongestSubArc'); runc('boolean_missing', A=dict(C0, e4cad=e_))
runc('decsg_1', K=dict(KC, decsg=1))
runc('one_generation', K=dict(KC, generateMeshMethodCalls=1))
runc('stage_not_cad_only', A=dict(C0, stage='HOLD_HOLE_CAD', **{'pass': False}))
runc('arm_E4', A=dict(C0, arm='E4'))
out = {'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4AcceptSelftest.v1', 'cases': res, 'count': len(res), 'allAsExpected': all(v['asExpected'] for v in res.values()),
       'verifiersOnSyntheticE4': {'interface': V0['pass'], 'holes': H0['pass']}, 'verifiersOnE3Arrays': {'interface': V3['pass'], 'holes': H3['pass'], 'holeFailed': H3['failed']}, 'meshes': 0, 'cadBuilds': 0}
json.dump(out, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
for k, v in res.items():
    print(k, v['verdict'], v['failed'], 'expected', v['expected'], v['asExpected'])
print('ALL_AS_EXPECTED', out['allAsExpected'], 'cases', len(res))
shutil.rmtree(tmp, ignore_errors=True)
