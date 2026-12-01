"""Zero-mesh negative controls of lp2b2v2c_experiment_supplement.py (temporary folder; no MATLAB, no CAD, no mesh; read-only on the repository).
Synthetic arm records built from REAL arrays of the protected R3A export: the failed H S12 mesh (ring 1 with 78 vertices) as an E1 'reproduced'
case, the accepted S11 soft1 mesh as an E2 'pass' case; the independent Python verifier (--attempt) is run on each synthetic export. Positives:
E0 pass, E1 REPRODUCED, E2 pass. Negatives: E0 wrong head / readiness SHA / arm / one CAD build / solver call / initialization / exception; E1
unexplained applicable failure, non-attributable audit failure, phase map failed, MATLAB-Python failure-set mismatch, parent byte mismatch, 11
quadrant keys, quadrant flag contradicting the raw export, L02 with a ring vertex within 15 mm, A04 case with a non-interface failure, missing E0;
E2 missing named check, missing audit check, non-informative failure, Python I3 false, missing prerequisites, parent byte mismatch.
usage: python -P lp2b2v2c_experiment_supplement_selftest.py <repo> <supplementScript> <verifierScript> <reviewedHead> <out.json>"""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
import numpy as np
REPO, SUP, VER, HEAD, OUT = sys.argv[1:6]
RDP = os.path.join(REPO, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json'); RD = json.load(open(RDP, encoding='utf-8'))
RSHA = hashlib.sha256(open(RDP, 'rb').read()).hexdigest(); STS = RD['fixture']['state']['sha256']
REF = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); IDX = json.load(open(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
tmp = tempfile.mkdtemp(prefix='v2csup_'); res = {}
IFN = ['I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings']
INI = {'pass': True, 'checks': {'resolvedIsPinnedFile': True, 'fileSHA256': True, 'vendorDigest': True, 'noShadow': True}}


def rows(method, decsg, gfe, sub=0):
    r = [{'FunctionName': 'EquationModel.generateMesh', 'FileName': 'x', 'Type': 'M-function', 'NumCalls': method}] if method else []
    r += [{'FunctionName': 'decsg', 'FileName': 'x', 'Type': 'M-function', 'NumCalls': decsg}, {'FunctionName': 'EquationModel.geometryFromEdges', 'FileName': 'x', 'Type': 'M-function', 'NumCalls': gfe}]
    if sub:
        r.append({'FunctionName': 'g2_lp2b2v2c_ring_subdivide_v2', 'FileName': 'x', 'Type': 'M-function', 'NumCalls': sub})
    return r


def calls(arm, m, d, g, sub=0, **kw):
    K = {'arm': arm, 'head': HEAD, 'readinessSHA256': RSHA, 'exception': '', 'generateMeshMethodCalls': m, 'generateMeshRegexTotal': m, 'decsg': d, 'geometryFromEdges': g,
         'solverFunctions': 0, 'physicalSolves': 0, 'rows': rows(m, d, g, sub)}
    K.update(kw); return K


def export(tag, d):
    xd = os.path.join(d, 'export'); os.makedirs(xd); fs = {x['file'][:-4]: x for x in IDX[tag]['files']}; ps = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}; IX = []
    for n, src in (('X6', 'X6'), ('T6', 'T6'), ('owner', 'annulusOf')):
        shutil.copyfile(os.path.join(REF, tag, fs[src]['file']), os.path.join(xd, n + '.f64')); IX.append({'file': n + '.f64', 'shape': fs[src]['shape'], 'class': 'double'})
    for k in (1, 2, 3):
        shutil.copyfile(os.path.join(REF, 'S11_soft1', ps[f'stateRing{k}']['file']), os.path.join(xd, f'parentRing{k}.f64')); IX.append({'file': f'parentRing{k}.f64', 'shape': ps[f'stateRing{k}']['shape'], 'class': 'double'})
    json.dump(IX, open(os.path.join(xd, 'RAW_INDEX.json'), 'w')); json.dump({'state': RD['fixture']['state']['path'], 'stateSHA256': STS}, open(os.path.join(xd, 'PARENT_PINS.json'), 'w'))
    rd = lambda n: np.fromfile(os.path.join(xd, n + '.f64'), dtype='<f8').reshape([int(s) for s in next(x['shape'] for x in IX if x['file'] == n + '.f64')], order='F')
    X6 = rd('X6'); T6 = rd('T6').astype(int) - 1; n3 = int(T6[:, :3].max()) + 1; CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); Q = []
    for k in range(3):
        c = CEN[k]; v = np.where(np.abs(np.linalg.norm(X6[:n3] - c, axis=1) - 19.05) <= 1e-9)[0]; Xm = X6[v]; Pp = rd(f'parentRing{k + 1}')
        am = np.mod(np.degrees(np.arctan2(Xm[:, 1] - c[1], Xm[:, 0] - c[0])), 360); ap = np.mod(np.degrees(np.arctan2(Pp[:, 1] - c[1], Pp[:, 0] - c[0])), 360)
        for q0 in (0, 90, 180, 270):
            Am = Xm[np.mod(am - q0 + 1e-9, 360) <= 90 + 2e-9]; Bp = Pp[np.mod(ap - q0 + 1e-9, 360) <= 90 + 2e-9]
            eq = len(Am) == len(Bp) and all(np.min(np.max(np.abs(Am - b), axis=1)) <= 1e-12 for b in Bp) and all(np.min(np.max(np.abs(Bp - a), axis=1)) <= 1e-12 for a in Am)
            Q.append({'ring': k + 1, 'quadrant_deg': [q0, q0 + 90], 'equal': bool(eq)})
    vj = os.path.join(d, 'verify.json'); subprocess.run([sys.executable, '-P', VER, '--attempt', xd, REPO, vj], capture_output=True, text=True)
    return Q, json.load(open(vj, encoding='utf-8')), vj


def run(name, arm, A, K, pinned, V=None, AU=None, prev=(), expect=None, mutate=None):
    d = os.path.join(tmp, name); ad = os.path.join(d, 'arm'); dd = os.path.join(d, 'drv'); os.makedirs(dd); os.makedirs(ad, exist_ok=True)
    if arm != 'E0':
        shutil.copytree(os.path.join(tmp, '_' + arm, 'export'), os.path.join(ad, 'export'))
    if mutate:
        mutate(ad)
    json.dump(A, open(os.path.join(ad, 'ARM.json'), 'w')); json.dump(K, open(os.path.join(dd, 'ARM_CALLS.json'), 'w')); open(os.path.join(d, 'log'), 'w').write('ok')
    pv = os.path.join(d, 'pinned.json'); json.dump({'verdict': pinned}, open(pv, 'w'))
    vj = os.path.join(d, 'v.json'); aj = os.path.join(d, 'a.json')
    json.dump(V, open(vj, 'w')) if V is not None else None; json.dump(AU, open(aj, 'w')) if AU is not None else None
    out = os.path.join(d, 'sup.json')
    p = subprocess.run([sys.executable, '-P', SUP, arm, REPO, ad, dd, os.path.join(d, 'log'), pv, vj if V is not None else '-', aj if AU is not None else '-', HEAD, out] + (['--previous'] + list(prev) if prev else []),
                       capture_output=True, text=True)
    v = json.load(open(out))['verdict'] if os.path.isfile(out) else 'ERROR:' + p.stderr[-300:]
    res[name] = {'verdict': v, 'expected': expect, 'asExpected': v == expect}; return out


# ---------------- E0
RS = {'pass': True, 'checks': {k: True for k in ('parentValid', 'uniqueMatches', 'endpointsDistinct', 'coverageExactlyOnce', 'count76', 'noZeroArcs', 'noDuplicateEndpoints', 'onCircle', 'labelsPreserved', 'nonRingUnchanged', 'faceAreasUnchanged')},
      'subArcs': [76, 76, 76], 'breakpointMismatch_mm': [3e-14, 3e-14, 3e-14]}
A0 = {'arm': 'E0', 'stage': 'CAD_ONLY_READY', 'initialization': INI, 'stateSHA256': STS, 'pass': True, 'e0': {'stageReady': True, 'subdivision': True},
      'v2c': {'ringSubdivision': RS, 'summary': {'hedgeEdges': {'rings': [76, 76, 76]}, 'ringHedge_mm': 1.75, 'cadFaces': 5, 'cadEdges': 676}, 'cad': {'pass': True}},
      'v2Reference': {'summary': {'cadEdges': 460}, 'cad': {'pass': True}}}
K0 = calls('E0', 0, 2, 2, sub=1)
e0 = run('E0_pass', 'E0', copy.deepcopy(A0), copy.deepcopy(K0), 'E0_PASS', expect='E0_PASS')
for nm, kk in (('E0_wrongHead', {'head': 'f' * 40}), ('E0_wrongReadinessSHA', {'readinessSHA256': RSHA[:-1] + '0'}), ('E0_oneCADBuild', {'decsg': 1, 'geometryFromEdges': 1}),
               ('E0_solverCall', {'solverFunctions': 1}), ('E0_exception', {'exception': 'X:Y'}), ('E0_wrongArm', {'arm': 'E1'})):
    K = copy.deepcopy(K0); K.update(kk)
    if 'decsg' in kk:
        K['rows'] = rows(0, 1, 1, 1)
    run(nm, 'E0', copy.deepcopy(A0), K, 'E0_PASS', expect='E0_HOLD')
run('E0_initFalse', 'E0', dict(copy.deepcopy(A0), initialization={'pass': False, 'checks': INI['checks']}), copy.deepcopy(K0), 'E0_PASS', expect='E0_HOLD')
# ---------------- E1 from the H S12 arrays (ring 1 78 vertices)
os.makedirs(os.path.join(tmp, '_E1')); Q1, V1, _ = export('S12_H_pilot', os.path.join(tmp, '_E1'))
apps = RD['e2']['applicable64']; allow = ['A06_chords76', 'A04_phaseAuditProtectedCollar', 'C_P0_copy3p3', 'C_P5_ownerMap', 'L02_legacyPhase15AsPredicted']
ck1 = {n: (n not in allow) for n in apps}; ck1.update({n: False for n in RD['e2']['informative64']})
cs = {'H': {'pass': False, 'failed': ['interfaceIdsOneToOne', 'chordsConforming']}, 'soft1': {'pass': False, 'failed': ['interfaceIdsOneToOne', 'chordsConforming', 'jumpEdgeCount']}}
A1 = {'arm': 'E1', 'stage': 'KINKED_PROTECTED_MESH_JOIN_PASS', 'initialization': INI, 'stateSHA256': STS, 'checks': ck1, 'failedChecks': [n for n, v in ck1.items() if not v], 'quadrants': Q1,
      'interface': {'checks': V1['checks'], 'failed': V1['failed'], 'info': {'chords': [78, 76, 76]}, 'phaseMapPass': True},
      'phaseAudits': {'protectedCollar3p3': {'pass': False, 'map': True, 'legacyVerifier': True, 'legacyNegatives': True, 'ownerOracle': True, 'cases': cs}, 'legacy15': {'map': True}, 'ring1VerticesWithin15mm': 0},
      'contract': {'copy3p3': {'pass': False, 'map': True, 'legacyVerifier': True, 'legacyNegatives': True, 'cases': cs}}}
AH = RD['e2']['auditHard']; AU1 = {'checks': {n: n != 'R_ringHoleConforming' for n in AH}, 'info': {'rings': {'ringNodes': [78, 76, 76], 'holeNodes': [152, 152, 152], 'straddlingT3': 0}}}
K1 = calls('E1', 1, 1, 1)
e1 = run('E1_reproduced', 'E1', copy.deepcopy(A1), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='REPRODUCED')
def m(f):
    a = copy.deepcopy(A1); f(a); return a
run('E1_unexplainedQ03', 'E1', m(lambda a: a['checks'].update({'Q03_minAngleAtLeast20': False})), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED')
run('E1_auditEFailed', 'E1', copy.deepcopy(A1), K1, 'REPRODUCED', V1, dict(AU1, checks=dict(AU1['checks'], E_envelopeRealizedConforming=False)), prev=[e0], expect='UNRELATED')
run('E1_phaseMapFailed', 'E1', m(lambda a: a['interface'].update({'phaseMapPass': False})), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED')
run('E1_failureSetMismatch', 'E1', m(lambda a: a['interface'].update({'failed': ['I1_count76'], 'checks': dict(V1['checks'], I2_parentCoordinates=True, I4_ownershipSides=True, I5_equalCountsAllRings=True)})), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED')
def flip(ad):
    p = os.path.join(ad, 'export', 'parentRing2.f64'); b = bytearray(open(p, 'rb').read()); b[0] ^= 1; open(p, 'wb').write(bytes(b))
run('E1_parentByteMismatch', 'E1', copy.deepcopy(A1), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED', mutate=flip)
run('E1_elevenQuadrants', 'E1', m(lambda a: a.update({'quadrants': a['quadrants'][:11]})), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED')
run('E1_quadrantContradiction', 'E1', m(lambda a: a['quadrants'][0].update({'equal': not a['quadrants'][0]['equal']})), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED')
run('E1_L02withinFifteen', 'E1', m(lambda a: a['phaseAudits'].update({'ring1VerticesWithin15mm': 1})), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED')
run('E1_A04nonInterfaceFailure', 'E1', m(lambda a: a['phaseAudits']['protectedCollar3p3']['cases']['H'].update({'failed': ['interfaceIdsOneToOne', 'materialsAdmissible']})), K1, 'REPRODUCED', V1, AU1, prev=[e0], expect='UNRELATED')
run('E1_noE0', 'E1', copy.deepcopy(A1), K1, 'REPRODUCED', V1, AU1, prev=[], expect='UNRELATED')
# ---------------- E2 from the S11 soft1 arrays (interface = parent)
os.makedirs(os.path.join(tmp, '_E2')); Q2, V2, _ = export('S11_soft1', os.path.join(tmp, '_E2'))
ck2 = {n: True for n in apps}; ck2.update({n: False for n in RD['e2']['informative64']})
A2 = {'arm': 'E2', 'stage': 'KINKED_PROTECTED_MESH_JOIN_PASS', 'initialization': INI, 'stateSHA256': STS, 'checks': ck2, 'failedChecks': list(RD['e2']['informative64']), 'quadrants': Q2,
      'interface': {'checks': V2['checks'], 'failed': V2['failed'], 'info': {'chords': [76, 76, 76]}, 'phaseMapPass': True}}
AU2 = {'checks': {n: True for n in AH}}; K2 = calls('E2', 1, 1, 1)
run('E2_pass', 'E2', copy.deepcopy(A2), K2, 'E2_PASS', V2, AU2, prev=[e0, e1], expect='E2_PASS')
def m2(f):
    a = copy.deepcopy(A2); f(a); return a
run('E2_missingNamedCheck', 'E2', m2(lambda a: a['checks'].pop('Q03_minAngleAtLeast20')), K2, 'E2_PASS', V2, AU2, prev=[e0, e1], expect='E2_HOLD')
run('E2_missingAuditCheck', 'E2', copy.deepcopy(A2), K2, 'E2_PASS', V2, {'checks': {n: True for n in AH[:-1]}}, prev=[e0, e1], expect='E2_HOLD')
run('E2_nonInformativeFailure', 'E2', m2(lambda a: a['failedChecks'].append('A12_physicalClearance')), K2, 'E2_PASS', V2, AU2, prev=[e0, e1], expect='E2_HOLD')
V2b = copy.deepcopy(V2); V2b['checks']['I3_noUncontrolledNodes'] = False; V2b['failed'] = ['I3_noUncontrolledNodes']
run('E2_pythonI3False', 'E2', copy.deepcopy(A2), K2, 'E2_PASS', V2b, AU2, prev=[e0, e1], expect='E2_HOLD')
run('E2_noPrerequisites', 'E2', copy.deepcopy(A2), K2, 'E2_PASS', V2, AU2, prev=[e0], expect='E2_HOLD')
run('E2_parentByteMismatch', 'E2', copy.deepcopy(A2), K2, 'E2_PASS', V2, AU2, prev=[e0, e1], expect='E2_HOLD', mutate=flip)
out = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentSupplementSelftest.v1', 'cases': res, 'allAsExpected': all(v['asExpected'] for v in res.values()),
       'verifierOnSyntheticE1': {'pass': V1['pass'], 'failed': V1['failed']}, 'verifierOnSyntheticE2': {'pass': V2['pass'], 'failed': V2['failed']}, 'meshesGenerated': 0, 'cadBuilds': 0}
json.dump(out, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
for k, v in res.items():
    print(k, v['verdict'], 'expected', v['expected'], v['asExpected'])
print('ALL_AS_EXPECTED', out['allAsExpected'], 'cases', len(res))
