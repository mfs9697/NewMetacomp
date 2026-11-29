"""Zero-mesh controls of the R5B safeguards (temporary folder; no MATLAB, no CAD, no mesh; read-only on the repository):
 A lp2b2v2d_e4cad_verify.py on a synthetic decsg-style geometry built from the REAL S11 soft1 parent polygons (plate with the pin / roller / load
   vertices, 3 x 76 ring sub-arcs, holes as 4 quadrant arcs (v2c) or 152 sub-arcs (v2d)): positive; negatives = swapped void label, endpoint
   +2e-12 mm, missing sub-arc, duplicate hole edge ID, ring / hole ID overlap, load vertex moved, ring sub-arc changed, extra column, sideLabels
   false, parentOrdered +2e-12 mm
 B lp2b2v2d_e4cad_gate.py: positive; negatives = verdict HOLD, verdict readiness SHA wrong, 13 gates, one gate false, wrong head, decsg 1, one
   generation, independent verification failed, protection digest abbreviated, E4 folder already present
 C lp2b2v2d_e4_supplement.py on a synthetic E4 record built from the REAL S11 soft1 arrays (rings / holes = parents; both Python verifiers run on
   its export) and the REAL E3 summary with the planned differences: positive; negatives = pinned HOLD, E4CAD record changed after the gate, CAD
   binding (ring edge IDs), hface changed vs E3, Hgrad 1.12, profiler file path, duplicate pin node, non-empty Python hole failure list with true
   booleans, MATLAB hole error 2e-12, audit pass false, owner of one ring element changed, abbreviated digest, E4 folder missing
usage: python -P lp2b2v2d_r5b_selftest.py <execRepo> <scriptsDir> <out.json>"""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
import numpy as np
REPO, SD, OUT = sys.argv[1:4]
VER = os.path.join(REPO, 'scripts', 'g2', 'lp2b2v2c', 'lp2b2v2c_interface_verify_v2.py'); HVER = os.path.join(SD, 'lp2b2v2d_hole_verify.py')
CADV = os.path.join(SD, 'lp2b2v2d_e4cad_verify.py'); GATE = os.path.join(SD, 'lp2b2v2d_e4cad_gate.py'); SUP = os.path.join(SD, 'lp2b2v2d_e4_supplement.py')
RDP = os.path.join(REPO, 'matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json'); RD = json.load(open(RDP, encoding='utf-8')); RSHA = hashlib.sha256(open(RDP, 'rb').read()).hexdigest()
HEAD = 'c87ee3dbeb8869aa3c6849c92658f051a82e7a45'; U1762 = '662f82bc48341735fff7b5d2d3807b50e2cdd5751cb70ae562401e5a363f9fc8'
tmp = tempfile.mkdtemp(prefix='r5bst_'); rr = os.path.join(tmp, 'repo'); os.makedirs(os.path.join(rr, 'matlab', 'g2', 'lp2b2v2d')); shutil.copyfile(RDP, os.path.join(rr, 'matlab', 'g2', 'lp2b2v2d', os.path.basename(RDP)))
V2 = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2'); REF = os.path.join(V2, 'interface_audit_v2c'); shutil.copytree(REF, os.path.join(rr, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'))
e3d = os.path.join(rr, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c_e3', 'E3'); os.makedirs(e3d); shutil.copyfile(os.path.join(V2, 'experiment_v2c_e3', 'E3', 'ARM.json'), os.path.join(e3d, 'ARM.json'))
st = os.path.join(rr, *RD['fixture']['state']['path'].split('/')); os.makedirs(os.path.dirname(st)); shutil.copyfile(os.path.join(REPO, *RD['fixture']['state']['path'].split('/')), st)
IDX = json.load(open(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8')); fs = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}
rd = lambda n: np.fromfile(os.path.join(REF, 'S11_soft1', fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); PH = [rd(f'stateHole{k + 1}') for k in range(3)]; PR = [rd(f'stateRing{k + 1}') for k in range(3)]
o = lambda P, c: P[np.argsort(np.mod(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]), 2 * np.pi))]
res = {}
# ---------------- A synthetic geometry
def arcs(P, c, r, L, Rr):
    Q = o(P, c); n = len(Q); return [[1, Q[i, 0], Q[(i + 1) % n, 0], Q[i, 1], Q[(i + 1) % n, 1], L, Rr, c[0], c[1], r] for i in range(n)]
plate = [(0, 0), (25.4, 0), (482.6, 0), (508, 0), (508, 203.2), (254, 203.2), (0, 203.2)]
lines = [[2, plate[i][0], plate[(i + 1) % 7][0], plate[i][1], plate[(i + 1) % 7][1], 1, 0, 0, 0, 0] for i in range(7)]
ringc = sum((arcs(PR[k], CEN[k], 19.05, 2 + k, 1) for k in range(3)), []); holed = sum((arcs(PH[k], CEN[k], 6.35, 0, 2 + k) for k in range(3)), [])
holec = []
for k in range(3):
    c = CEN[k]; q = [(c[0] + 6.35, c[1]), (c[0], c[1] + 6.35), (c[0] - 6.35, c[1]), (c[0], c[1] - 6.35)]
    holec += [[1, q[i][0], q[(i + 1) % 4][0], q[i][1], q[(i + 1) % 4][1], 0, 2 + k, c[0], c[1], 6.35] for i in range(4)]
dlC = np.array(lines + holec + ringc).T; dlD = np.array(lines + ringc + holed).T
def rec(dlD, dlC, **kw):
    nD, nC = dlD.shape[1], dlC.shape[1]; hid = [list(range(7 + 228 + 152 * k + 1, 7 + 228 + 152 * (k + 1) + 1)) for k in range(3)]; rid = [list(range(8 + 76 * k, 8 + 76 * (k + 1))) for k in range(3)]
    sub = lambda n, P: {'pass': True, 'checks': {x: True for x in ('parentValid', 'uniqueMatches', 'endpointsDistinct', 'coverageExactlyOnce', 'countExpected', 'noZeroArcs', 'noDuplicateEndpoints', 'onCircle', 'labelsPreserved', 'sideLabels', 'nonRingUnchanged', 'faceAreasUnchanged')},
                        'subArcs': [n] * 3, 'breakpointMismatch_mm': [0.0] * 3, 'parentOrdered': [o(P[k], CEN[k]).tolist() for k in range(3)]}
    he = {'lipUpper': 166, 'lipLower': 166, 'rim': 64}
    A = {'arm': 'E4CAD', 'v2d': {'dl': dlD.tolist(), 'summary': {'cadEdges': nD, 'cadVertices': nD, 'cadFaces': 5, 'faceIDs': {'rings': [2, 3, 4], 'envelope': 5, 'exterior': 1}, 'hedgeEdges': dict(he, holes=[152] * 3, rings=[76] * 3),
                                                                 'holeEdgeIDs': hid, 'ringEdgeIDs': rid}, 'ringSubdivision': sub(76, PR), 'holeSubdivision': sub(152, PH)},
         'v2cReference': {'dl': dlC.tolist(), 'summary': {'cadEdges': nC, 'cadVertices': nC, 'cadFaces': 5, 'faceIDs': {'rings': [2, 3, 4], 'envelope': 5, 'exterior': 1}, 'hedgeEdges': dict(he, holes=[4] * 3, rings=[76] * 3)}}}
    for path, val in kw.items():
        d = A; ks = path.split('.')
        for kk in ks[:-1]:
            d = d[kk]
        d[ks[-1]] = val
    return A
def runA(name, A, expect):
    d = os.path.join(tmp, 'A_' + name); os.makedirs(d); json.dump(A, open(os.path.join(d, 'ARM.json'), 'w')); out = os.path.join(d, 'o.json')
    p = subprocess.run([sys.executable, '-P', CADV, rr, d, out], capture_output=True, text=True); v = json.load(open(out)) if os.path.isfile(out) else {'pass': None, 'failed': p.stderr[-300:]}
    res['cadverify_' + name] = {'pass': v['pass'], 'failed': v['failed'], 'expectedPass': expect, 'asExpected': v['pass'] == expect}
runA('pass', rec(dlD, dlC), True)
X = dlD.copy(); j = 7 + 228 + 3; X[5, j], X[6, j] = X[6, j], X[5, j]; runA('swapped_void_label', rec(X, dlC), False)
X = dlD.copy(); X[3, 7 + 228 + 10] += 2e-12; runA('endpoint_2e-12', rec(X, dlC), False)
X = np.delete(dlD, 7 + 228 + 20, axis=1); runA('missing_subarc', rec(X, dlC), False)
A_ = rec(dlD, dlC); A_['v2d']['summary']['holeEdgeIDs'][1][0] = A_['v2d']['summary']['holeEdgeIDs'][0][0]; runA('duplicate_hole_id', A_, False)
A_ = rec(dlD, dlC); A_['v2d']['summary']['holeEdgeIDs'][2][5] = A_['v2d']['summary']['ringEdgeIDs'][0][0]; runA('ring_hole_id_overlap', A_, False)
X = dlD.copy(); X[1, 5] = 254.001; X[2, 4] = 254.001; runA('load_vertex_moved', rec(X, dlC), False)
X = dlD.copy(); X[5, 7 + 3] = 1; runA('ring_subarc_changed', rec(X, dlC), False)
X = np.concatenate([dlD, dlD[:, :1]], axis=1); runA('extra_column', rec(X, dlC), False)
A_ = rec(dlD, dlC); A_['v2d']['holeSubdivision']['checks']['sideLabels'] = False; runA('sideLabels_false', A_, False)
A_ = rec(dlD, dlC); A_['v2d']['holeSubdivision']['parentOrdered'][1][7][0] += 2e-12; runA('parentOrdered_2e-12', A_, False)
# ---------------- B gate
NAMES = RD['e4']['e4cadBooleans']
def runB(name, A=None, K=None, P=None, V=None, G=None, head=HEAD, expect=False):
    d = os.path.join(tmp, 'B_' + name); ad = os.path.join(d, 'E4CAD'); dd = os.path.join(d, 'E4CAD_driver'); os.makedirs(ad); os.makedirs(dd)
    A0 = {'arm': 'E4CAD', 'stage': 'CAD_ONLY_READY', 'pass': True, 'e4cad': {n: True for n in NAMES}}; K0 = {'arm': 'E4CAD', 'head': HEAD, 'readinessSHA256': RSHA, 'exception': '', 'generateMeshMethodCalls': 0,
          'generateMeshRegexTotal': 0, 'decsg': 2, 'geometryFromEdges': 2, 'solverFunctions': 0, 'physicalSolves': 0}
    P0 = {'verdict': 'E4CAD_PASS', 'readinessSHA256': RSHA, 'failed': []}; V0 = {'pass': True, 'failed': [], 'checks': {f'c{i}': True for i in range(8)}}
    G0 = {'pass': True, 'unionManifestSHA256': U1762, 'unionFiles': 1762, 'experimentV2dE4Folders': ['E4CAD', 'E4CAD_driver']}
    for f, x, x0 in (('ARM.json', A, A0), ('ARM_CALLS.json', K, K0)):
        json.dump(x if x is not None else x0, open(os.path.join(ad if f == 'ARM.json' else dd, f), 'w'))
    pv, vj, gj = (os.path.join(d, n) for n in ('p.json', 'v.json', 'g.json'))
    json.dump(P if P is not None else P0, open(pv, 'w')); json.dump(V if V is not None else V0, open(vj, 'w')); json.dump(G if G is not None else G0, open(gj, 'w')); out = os.path.join(d, 'o.json')
    p = subprocess.run([sys.executable, '-I', GATE, rr, ad, dd, pv, vj, gj, head, out], capture_output=True, text=True); v = json.load(open(out)) if os.path.isfile(out) else {'pass': None, 'failed': p.stderr[-300:]}
    res['gate_' + name] = {'pass': v['pass'], 'failed': v['failed'], 'expectedPass': expect, 'asExpected': v['pass'] == expect}
    return d
runB('pass', expect=True)
runB('verdict_hold', P={'verdict': 'E4CAD_HOLD', 'readinessSHA256': RSHA, 'failed': ['cad']})
runB('verdict_readiness_wrong', P={'verdict': 'E4CAD_PASS', 'readinessSHA256': '0' * 64, 'failed': []})
e13 = {n: True for n in NAMES[:-1]}; runB('13_gates', A={'arm': 'E4CAD', 'stage': 'CAD_ONLY_READY', 'pass': True, 'e4cad': e13})
runB('gate_false', A={'arm': 'E4CAD', 'stage': 'CAD_ONLY_READY', 'pass': True, 'e4cad': dict({n: True for n in NAMES}, holeEdges152=False)})
runB('wrong_head', head='1' * 40)
K1 = {'arm': 'E4CAD', 'head': HEAD, 'readinessSHA256': RSHA, 'exception': '', 'generateMeshMethodCalls': 0, 'generateMeshRegexTotal': 0, 'decsg': 1, 'geometryFromEdges': 2, 'solverFunctions': 0, 'physicalSolves': 0}
runB('decsg_1', K=K1); runB('one_generation', K=dict(K1, decsg=2, generateMeshMethodCalls=1, generateMeshRegexTotal=6))
runB('verify_failed', V={'pass': False, 'failed': ['c_endpoints'], 'checks': dict({f'c{i}': True for i in range(7)}, c_endpoints=False)})
runB('digest_abbreviated', G={'pass': True, 'unionManifestSHA256': U1762[:12], 'unionFiles': 1762, 'experimentV2dE4Folders': ['E4CAD', 'E4CAD_driver']})
runB('e4_folder_present', G={'pass': True, 'unionManifestSHA256': U1762, 'unionFiles': 1762, 'experimentV2dE4Folders': ['E4', 'E4CAD', 'E4CAD_driver']})
# ---------------- C supplement
base = os.path.join(tmp, '_x'); xd0 = os.path.join(base, 'export'); os.makedirs(xd0); IX = []
src = {'X3': 'X3', 'T3': 'T3', 'X6': 'X6', 'T6': 'T6', 'owner': 'annulusOf', 'crackPolyline': 'crackPolyline'}
for n, s in src.items():
    shutil.copyfile(os.path.join(REF, 'S11_soft1', fs[s]['file']), os.path.join(xd0, n + '.f64')); IX.append({'file': n + '.f64', 'shape': fs[s]['shape'], 'class': 'double'})
for k in (1, 2, 3):
    for a, b in ((f'parentRing{k}', f'stateRing{k}'), (f'parentHole{k}', f'stateHole{k}')):
        shutil.copyfile(os.path.join(REF, 'S11_soft1', fs[b]['file']), os.path.join(xd0, a + '.f64')); IX.append({'file': a + '.f64', 'shape': fs[b]['shape'], 'class': 'double'})
json.dump(IX, open(os.path.join(xd0, 'RAW_INDEX.json'), 'w')); json.dump({'state': RD['fixture']['state']['path'], 'stateSHA256': RD['fixture']['state']['sha256']}, open(os.path.join(xd0, 'PARENT_PINS.json'), 'w'))
vj0, hj0 = os.path.join(base, 'v.json'), os.path.join(base, 'h.json')
subprocess.run([sys.executable, '-P', VER, '--attempt', xd0, rr, vj0], capture_output=True, text=True); subprocess.run([sys.executable, '-P', HVER, '--attempt', xd0, rr, hj0], capture_output=True, text=True)
V0 = json.load(open(vj0)); H0 = json.load(open(hj0))
E3A = json.load(open(os.path.join(V2, 'experiment_v2c_e3', 'E3', 'ARM.json'), encoding='utf-8')); s3 = E3A['exterior']['summary']
s4 = copy.deepcopy(s3); s4.update({'hedgeEdges': dict(s3['hedgeEdges'], holes=[152, 152, 152]), 'cadEdges': s3['cadEdges'] + 444, 'cadVertices': s3['cadVertices'] + 444, 'holeHedge_mm': 0.31,
                                   'holeEdgeIDs': [[641 + 152 * k + i for i in range(152)] for k in range(3)], 'ringEdgeIDs': [[413 + 76 * k + i for i in range(76)] for k in range(3)], 'nativeT3': 30400})
SUBR = {'pass': True, 'checks': {'x': True}, 'subArcs': [152] * 3, 'breakpointMismatch_mm': [0, 0, 0], 'matches': [[1]], 'faceAreas_mm2': [[1, 2.0]], 'parentOrdered': [[[0, 0]]]}
EXT = {'summary': s4, 'cad': {'pass': True, 'faces': 5}, 'ringSubdivision': dict(SUBR, subArcs=[76] * 3), 'holeSubdivision': SUBR}
ck = {n: True for n in RD['e4']['applicable64']}; ck.update({n: False for n in RD['e4']['informative64']})
A0 = {'arm': 'E4', 'checks': ck, 'checkNamesEqualReadiness': True, 'T3': 30400, 'independent': {'maxNeighborRatio': 1.65, 'violations': 0, 'minAngle_deg': 24.0}, 'exterior': EXT,
      'interface': {'checks': V0['checks'], 'failed': [], 'pass': True, 'phaseMapPass': True, 'info': V0['info']}, 'holes': {'checks': H0['checks'], 'failed': [], 'pass': True, 'info': H0['info']}}
CADA = {'arm': 'E4CAD', 'v2d': {'summary': {k: s4[k] for k in ('cadEdges', 'cadVertices', 'cadFaces', 'cadPolygonSignedArea', 'faceIDs', 'hedgeEdges', 'holeEdgeIDs', 'ringEdgeIDs', 'hface', 'envelopeProbe', 'seedsPerSegment', 'controls', 'holeHedge_mm', 'ringHedge_mm')},
                                'cad': EXT['cad'], 'ringSubdivision': EXT['ringSubdivision'], 'holeSubdivision': EXT['holeSubdivision']}}
ROWS = [{'FunctionName': 'EquationModel.generateMesh', 'FileName': r'C:\Program Files\MATLAB\R2023a\toolbox\pde\+pde\@EquationModel\generateMesh.m', 'Type': 'M-function', 'NumCalls': 1},
        {'FunctionName': 'EquationModel.generateMesh>getValidLocalSizes', 'FileName': 'x', 'Type': 'M-nested-function', 'NumCalls': 3},
        {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic', 'FileName': 'y', 'Type': 'M-function', 'NumCalls': 1}, {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic>projectEdgeNodesToCurves', 'FileName': 'y', 'Type': 'M-subfunction', 'NumCalls': 1}]
K0 = {'generateMeshMethodCalls': 1, 'generateMeshMethodRows': ['EquationModel.generateMesh'], 'generateMeshRegexTotal': 6, 'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0, 'rows': ROWS}
AU0 = {'checks': {n: True for n in RD['e4']['auditHard']}, 'pass': True, 'failed': [], 'info': {'quality': {'T3': 30400, 'minAngle_deg': 24.0, 'maxNeighborRatio': 1.65},
       'block': {'localMaxDiff_mm': 0.0}, 'integration': {f'd{i}': {'pass': True} for i in range(4)}}}
G0 = {'pass': True, 'unionManifestSHA256': U1762, 'unionFiles': 1762, 'experimentV2dE4Folders': ['E4', 'E4CAD', 'E4CAD_driver', 'E4_driver']}
def runC(name, A=None, K=None, P=None, HV=None, AU=None, G=None, mutate=None, after_gate=None, expect='E4_HOLD'):
    d = os.path.join(tmp, 'C_' + name); root = os.path.join(d, 'experiment_v2d_e4'); ad = os.path.join(root, 'E4'); dd = os.path.join(root, 'E4_driver'); cad = os.path.join(root, 'E4CAD'); cdd = os.path.join(root, 'E4CAD_driver')
    for x in (dd, cad, cdd):
        os.makedirs(x)
    shutil.copytree(xd0, os.path.join(ad, 'export'))
    if mutate:
        mutate(os.path.join(ad, 'export'))
    json.dump(A if A is not None else A0, open(os.path.join(ad, 'ARM.json'), 'w')); json.dump(K if K is not None else K0, open(os.path.join(dd, 'ARM_CALLS.json'), 'w'))
    json.dump(CADA, open(os.path.join(cad, 'ARM.json'), 'w')); json.dump({'arm': 'E4CAD'}, open(os.path.join(cdd, 'ARM_CALLS.json'), 'w'))
    fh = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    gt = os.path.join(d, 'gate.json'); json.dump({'pass': True, 'e4Permitted': True, 'hashes': {'E4CAD/ARM.json': fh(os.path.join(cad, 'ARM.json')), 'E4CAD_driver/ARM_CALLS.json': fh(os.path.join(cdd, 'ARM_CALLS.json')),
                                                                                     'pinnedVerdict': 'a', 'independentVerify': 'b', 'protectionGuard': 'c'}}, open(gt, 'w'))
    if after_gate:
        after_gate(cad)
    pv, aj, gj, hj = (os.path.join(d, n) for n in ('p.json', 'a.json', 'g.json', 'h.json'))
    json.dump(P if P is not None else {'verdict': 'E4_PASS', 'readinessSHA256': RSHA}, open(pv, 'w')); json.dump(AU if AU is not None else AU0, open(aj, 'w')); json.dump(G if G is not None else G0, open(gj, 'w'))
    json.dump(HV if HV is not None else H0, open(hj, 'w')); out = os.path.join(d, 'o.json')
    p = subprocess.run([sys.executable, '-P', SUP, rr, ad, dd, pv, vj0, hj, aj, gj, gt, cad, out], capture_output=True, text=True)
    v = json.load(open(out)) if os.path.isfile(out) else {'verdict': 'ERROR:' + p.stderr[-400:], 'failed': None}
    res['supplement_' + name] = {'verdict': v['verdict'], 'failed': v['failed'], 'expected': expect, 'asExpected': v['verdict'] == expect}
def m(**kw):
    a = copy.deepcopy(A0); a.update(kw); return a
runC('pass', expect='E4_PASS')
runC('pinned_hold', P={'verdict': 'E4_HOLD', 'readinessSHA256': RSHA})
def chg(cad):
    a = json.load(open(os.path.join(cad, 'ARM.json'))); a['note'] = 'changed'; json.dump(a, open(os.path.join(cad, 'ARM.json'), 'w'))
runC('e4cad_changed_after_gate', after_gate=chg)
e_ = copy.deepcopy(EXT); e_['summary'] = dict(s4, ringEdgeIDs=[[1] * 76] * 3); runC('cad_binding_ring_ids', A=m(exterior=e_))
e_ = copy.deepcopy(EXT); e_['summary'] = dict(s4, hface={'rings': 1.4, 'envelope': 1.5}); runC('hface_changed_vs_e3', A=m(exterior=e_))
e_ = copy.deepcopy(EXT); e_['summary'] = dict(s4, controls=dict(s4['controls'], Hgrad=1.12)); runC('hgrad_1p12', A=m(exterior=e_))
runC('profiler_path', K=dict(K0, rows=[dict(ROWS[0], FileName=r'C:\other\generateMesh.m')] + ROWS[1:]))
def dup(xd):
    ix = json.load(open(os.path.join(xd, 'RAW_INDEX.json'))); e = [x for x in ix if x['file'] == 'X3.f64'][0]; n, d2 = e['shape']
    X = np.fromfile(os.path.join(xd, 'X3.f64'), dtype='<f8').reshape((n, d2), order='F'); X = np.vstack([X, [[25.4, 0.0]]]); X.ravel(order='F').astype('<f8').tofile(os.path.join(xd, 'X3.f64')); e['shape'] = [n + 1, d2]
    json.dump(ix, open(os.path.join(xd, 'RAW_INDEX.json'), 'w'))
runC('duplicate_pin_node', mutate=dup)
H2 = copy.deepcopy(H0); H2['failed'] = ['H3_noUncontrolledNodes']; runC('python_hole_failed_list_inconsistent', HV=H2)
runC('matlab_hole_error_2e-12', A=m(holes=dict(A0['holes'], info=dict(H0['info'], maxComponentDiff_mm=[0.0, 2e-12, 0.0]))))
runC('audit_pass_false', AU=dict(AU0, **{'pass': False}))
def own1(xd):
    ix = json.load(open(os.path.join(xd, 'RAW_INDEX.json'))); e = [x for x in ix if x['file'] == 'owner.f64'][0]; ow = np.fromfile(os.path.join(xd, 'owner.f64'), dtype='<f8')
    i = int(np.where(ow == 1)[0][0]); ow[i] = 0; ow.astype('<f8').tofile(os.path.join(xd, 'owner.f64'))
runC('owner_changed', mutate=own1)
runC('digest_abbreviated', G=dict(G0, unionManifestSHA256=U1762[:12]))
runC('e4_folder_missing', G=dict(G0, experimentV2dE4Folders=['E4CAD', 'E4CAD_driver']))
out = {'schema': 'NewMetacomp.G2.LP2B2_1.R5BSelftest.v1', 'cases': res, 'count': len(res), 'allAsExpected': all(v['asExpected'] for v in res.values()), 'meshes': 0, 'cadBuilds': 0,
       'verifiersOnSyntheticE4': {'interface': V0['pass'], 'holes': H0['pass']}}
json.dump(out, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
for k, v in res.items():
    print(k, v.get('verdict', v.get('pass')), v['failed'], v['asExpected'])
print('ALL_AS_EXPECTED', out['allAsExpected'], 'cases', len(res))
shutil.rmtree(tmp, ignore_errors=True)
