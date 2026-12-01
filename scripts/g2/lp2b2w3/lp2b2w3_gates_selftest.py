"""LP2-B2.1-WP3-PREP: ZERO-MESH self-test of the prospective W3 verifiers and gates (no MATLAB, no CAD, no mesh, no solver). Everything runs in a
temporary folder on COPIES of the actual E4CAD / E4 records (soft1 S11 fixture) with a FIXTURE readiness and contract; nothing in the repository
or the outputs is modified. Synthetic elements are declared: the identity fields of the W3 arm records (armKind, caseId, envelope, readiness /
release SHA-256), the W3 CAD boolean set of the fixture CAD record (the E4CAD arm recorded the E4 set), the protection record and the release.
 A  lp2b2w3_cad_verify.py on the E4CAD dl: PASS; negatives (moved sub-arc endpoint, wrong void label, wrong face area, missing parent export,
    envelope radius changed in the contract) -> the named check fails
 B  lp2b2w3_accept.py --cad on the fixture: W3_CAD_PASS; negatives: wrong head, failed protection, wrong release SHA, CAD verify HOLD
 C  lp2b2w3_accept.py --mesh on the actual E4 arm with the actual R5B verifier outputs (VERIFY_E4, HOLE_VERIFY_E4, AUDIT_E4): EXPECTED
    W3_MESH_HOLD with failed == ['checks64'] exactly (E4 has L05 and E01 false; W3 treats all 64 as applicable, so the fixture exceptions are NOT
    carried over); bcNodes and phaseAreas true; binding true
 D  lp2b2w3_gates.py: release / cad-acceptance / mesh-gate positives and negatives on synthetic folder states
usage: python -P lp2b2w3_gates_selftest.py <execRepo> <out.json>"""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
R, OUT = [os.path.abspath(a) for a in sys.argv[1:3]]
H = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
P = lambda *a: os.path.join(R, *a); J = lambda p: json.load(open(p, encoding='utf-8')); fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
W = lambda p, d: (os.makedirs(os.path.dirname(p), exist_ok=True), json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), indent=1))
E = P('outputs', 'g2_lp2b2_1_v2', 'experiment_v2d_e4'); EV = P('docs', 'research', 'G2_LP2B2_1_evidence', 'r5b')
sys.path.insert(0, H); import lp2b2w3_binding_selftest_fixture as FX  # noqa: E402  (fixture contract shared with the binding self-test)
T = tempfile.mkdtemp(prefix='w3g_'); tests = []
def run(args):
    r = subprocess.run([PY, '-P'] + args, capture_output=True, text=True, cwd=T); return r.returncode, r.stdout + r.stderr
def verdict(path):
    return J(path) if os.path.isfile(path) else {'verdict': 'NO_OUTPUT'}
def rec(name, ok, detail):
    tests.append({'name': name, 'ok': bool(ok), 'detail': detail})
CASE = FX.CASE; K0 = FX.contract(R)
CJ = os.path.join(T, 'contract.json'); W(CJ, K0)
RD = {'schema': 'fixture', 'status': 'W3_PREPARED_NOT_RELEASED', 'campaign': {'order': ['H', 'stiff13', 'soft2', 'soft1'], 'parentPins': {CASE: {'state': K0['cases'][CASE]['stateSHA256']}},
      'cadBooleans': ['stageReady', 'ringSubdivision', 'holeSubdivision', 'ringParentsExact', 'holeParentsExact', 'cadExact', 'fiveFaces', 'ringEdges76', 'holeEdges152',
                      'oneEnvelopeCrossingPair', 'seedSpacing040', 'seedRecordEqualsReadiness', 'ringHedge175', 'holeHedge031', 'holeHedgeAboveLongestSubArc', 'ringHedgeAboveLongestSubArc'],
      'auditHard': J(P('matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json'))['e4']['auditHard']},
      'pilot': {'checkNames': J(P('matlab', 'g2', 'lp2b2v2b', 'G2_LP2B2_1_V2B_READINESS.json'))['pilot']['checkNames']}}
RJ = os.path.join(T, 'readiness.json'); W(RJ, RD); RSHA = fsha(RJ); RELSHA = 'e' * 64; HEAD = 'f' * 40
REF = P('outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c', 'S11_soft1')
# ---------- A: CAD verify on the E4CAD dl
def cad_dir(name, mutate=None, drop=None):
    d = os.path.join(T, name); os.makedirs(os.path.join(d, 'export'))
    A = FX.augment(J(os.path.join(E, 'E4CAD', 'ARM.json')), 'CAD'); A.update({'readinessSHA256': RSHA, 'releaseSHA256': RELSHA, 'cadChecks': {n: True for n in RD['campaign']['cadBooleans']}})
    if mutate:
        mutate(A)
    W(os.path.join(d, 'ARM.json'), A)
    for k in ('Ring', 'Hole'):
        for i in (1, 2, 3):
            if drop != f'parent{k}{i}':
                shutil.copyfile(os.path.join(REF, f'state{k}{i}.f64'), os.path.join(d, 'export', f'parent{k}{i}.f64'))
    return d
def cadver(name, d, cj=CJ):
    o = os.path.join(T, name + '.json'); run([os.path.join(H, 'lp2b2w3_cad_verify.py'), R, cj, CASE, d, o]); return verdict(o)
d0 = cad_dir('cad0'); v = cadver('A00', d0); rec('A00_cadVerifyFixturePass', v['verdict'] == 'W3_CAD_VERIFY_PASS', v.get('failed'))
def holecol(A):
    import numpy as np
    D = np.array(A['v2d']['dl'], dtype=float); j = next(j for j in range(D.shape[1]) if D[0, j] == 1 and abs(D[9, j] - 6.35) <= 1e-12); return D, j
def mv(A):
    D, j = holecol(A); D[1, j] += 1e-9; A['v2d']['dl'] = D.tolist()
def lab(A):
    D, j = holecol(A); D[5, j] = 1; A['v2d']['dl'] = D.tolist()
def far(A):
    A['v2d']['holeSubdivision']['faceAreas_mm2'][4][1] += 1e-6
for nm, mu, exp in (('A01_holeEndpointMoved', mv, 'v03_holeChain'), ('A02_voidLabelWrong', lab, 'v02_holeArcs'), ('A03_faceAreaWrong', far, 'v07_faceAreas')):
    v = cadver(nm, cad_dir(nm, mu)); rec(nm, exp in (v.get('failed') or []), v.get('failed'))
v = cadver('A04', cad_dir('A04', drop='parentHole2')); rec('A04_parentExportMissing', 'v01_parents' in (v.get('failed') or []), v.get('failed'))
K1 = copy.deepcopy(K0); K1['cases'][CASE]['envelope']['r2_mm'] = 21.05; CJ1 = os.path.join(T, 'contract_r2.json'); W(CJ1, K1)
v = cadver('A05', d0, CJ1); rec('A05_envelopeRadiusChanged', 'v06_envelope' in (v.get('failed') or []), v.get('failed'))
# ---------- B: accept --cad
def calls(src, arm):
    K = J(src); K.update({'arm': arm, 'head': HEAD, 'readinessSHA256': RSHA, 'releaseSHA256': RELSHA}); return K
CDD = os.path.join(T, 'cad0_driver'); W(os.path.join(CDD, 'ARM_CALLS.json'), calls(os.path.join(E, 'E4CAD_driver', 'ARM_CALLS.json'), f'CAD:{CASE}'))
LOG = os.path.join(T, 'driver.log'); open(LOG, 'w').write('ARM_CALLS ok\n')
PJ = os.path.join(T, 'protected.json'); W(PJ, {'pass': True, 'unionFiles': 1, 'unionManifestSHA256': 'abc'}); PJF = os.path.join(T, 'protected_fail.json'); W(PJF, {'pass': False, 'unionFiles': 1, 'unionManifestSHA256': 'abc'})
VJ = os.path.join(T, 'A00.json')
def acad(name, head=HEAD, pj=PJ, rel=RELSHA, vj=VJ):
    o = os.path.join(T, name + '.json'); run([os.path.join(H, 'lp2b2w3_accept.py'), '--cad', R, RJ, CJ, CASE, d0, CDD, LOG, vj, pj, '1', 'abc', head, rel, o]); return verdict(o)
v = acad('B00'); rec('B00_acceptCadFixturePass', v['verdict'] == 'W3_CAD_PASS', v.get('failed'))
v = acad('B01', head='0' * 40); rec('B01_wrongHead', 'identity' in (v.get('failed') or []), v.get('failed'))
v = acad('B02', pj=PJF); rec('B02_protectionFailed', 'protected' in (v.get('failed') or []), v.get('failed'))
v = acad('B03', rel='d' * 64); rec('B03_wrongReleaseSHA', 'identity' in (v.get('failed') or []), v.get('failed'))
v = acad('B04', vj=os.path.join(T, 'A01_holeEndpointMoved.json')); rec('B04_cadVerifyHold', 'verify' in (v.get('failed') or []), v.get('failed'))
# ---------- C: accept --mesh on the actual E4 arm (fixture exceptions must NOT carry over)
md = os.path.join(T, 'mesh0'); shutil.copytree(os.path.join(E, 'E4'), md)
A4 = FX.augment(J(os.path.join(E, 'E4', 'ARM.json')), 'MESH'); A4.update({'readinessSHA256': RSHA, 'releaseSHA256': RELSHA}); W(os.path.join(md, 'ARM.json'), A4)
MDD = os.path.join(T, 'mesh0_driver'); W(os.path.join(MDD, 'ARM_CALLS.json'), calls(os.path.join(E, 'E4_driver', 'ARM_CALLS.json'), f'MESH:{CASE}'))
o = os.path.join(T, 'C00.json')
run([os.path.join(H, 'lp2b2w3_accept.py'), '--mesh', R, RJ, CJ, CASE, md, MDD, LOG, d0, CDD, os.path.join(EV, 'post', 'VERIFY_E4.json'), os.path.join(EV, 'post', 'HOLE_VERIFY_E4.json'),
     os.path.join(EV, 'post', 'AUDIT_E4.json'), PJ, '1', 'abc', HEAD, RELSHA, o]); v = verdict(o)
rec('C00_acceptMeshE4FixtureHoldsOnlyOnChecks64', v.get('verdict') == 'W3_MESH_HOLD' and v.get('failed') == ['checks64'] and sorted(v.get('checksFalse') or []) == ['E01_designGatesPass', 'L05_legacyClassificationAsFrozen'],
    {'failed': v.get('failed'), 'checksFalse': v.get('checksFalse'), 'bcNodes': v.get('bcNodes')})
rec('C01_bcNodesAndPhaseAreasTrueOnE4', (v.get('checks') or {}).get('bcNodes') is True and (v.get('checks') or {}).get('phaseAreas') is True and (v.get('checks') or {}).get('binding') is True, v.get('checks'))
# ---------- D: gates
G = os.path.join(H, 'lp2b2w3_gates.py'); ROOT = os.path.join(T, 'campaign'); VD = os.path.join(T, 'verdicts')
for cs in RD['campaign']['order']:
    W(os.path.join(ROOT, 'cad', cs, 'ARM.json'), {'pass': True, 'armKind': 'CAD', 'readinessSHA256': RSHA})
    W(os.path.join(VD, f'CAD_{cs}.json'), {'verdict': 'W3_CAD_PASS', 'case': cs, 'readinessSHA256': RSHA}); W(os.path.join(VD, f'CAD_VERIFY_{cs}.json'), {'verdict': 'W3_CAD_VERIFY_PASS', 'case': cs})
def gate(name, *a):
    o = os.path.join(T, name + '.json'); run([G] + list(a) + [o]); return verdict(o)
v = gate('D00', 'cad-acceptance', RJ, ROOT, VD); rec('D00_cadAcceptanceAllPass', v.get('verdict') == 'W3_CAD_ALL_PASS', v.get('failed'))
AF = os.path.join(ROOT, 'cad', 'CAD_ACCEPTANCE.json'); shutil.copyfile(os.path.join(T, 'D00.json'), AF)
W(os.path.join(VD, 'CAD_soft2.json'), {'verdict': 'W3_CAD_HOLD', 'case': 'soft2', 'readinessSHA256': RSHA})
v = gate('D01', 'cad-acceptance', RJ, ROOT, VD); rec('D01_cadAcceptanceOneHold', v.get('verdict') == 'W3_CAD_HOLD' and v.get('failed') == ['soft2'], v.get('failed'))
W(os.path.join(VD, 'CAD_soft2.json'), {'verdict': 'W3_CAD_PASS', 'case': 'soft2', 'readinessSHA256': RSHA}); os.remove(os.path.join(VD, 'CAD_VERIFY_H.json'))
v = gate('D02', 'cad-acceptance', RJ, ROOT, VD); rec('D02_cadAcceptanceVerifyMissing', v.get('verdict') == 'W3_CAD_HOLD' and v.get('failed') == ['H'], v.get('failed'))
W(os.path.join(VD, 'CAD_VERIFY_H.json'), {'verdict': 'W3_CAD_VERIFY_PASS', 'case': 'H'}); os.makedirs(os.path.join(ROOT, 'mesh', 'H'))
v = gate('D03', 'cad-acceptance', RJ, ROOT, VD); rec('D03_cadAcceptanceMeshFolderExists', v.get('verdict') == 'W3_CAD_HOLD' and 'meshFolderExists' in v.get('failed', []), v.get('failed'))
os.rmdir(os.path.join(ROOT, 'mesh', 'H'))
REL = {'schema': 'NewMetacomp.G2.LP2B2_1.W3Release.v1', 'released': True, 'readinessSHA256': RSHA, 'meshBudget': {'consumedBefore': 5, 'cap': 9}, 'authorizedArms': ['CAD', 'MESH'],
       'independentReview': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-CONTROL', 'investigatorAuthorization': 'https://github.com/mfs9697/NewMetacomp/issues/CONTROL',
       'cadAcceptanceSHA256': fsha(AF)}
def relf(name, mut=None):
    r = copy.deepcopy(REL)
    if mut:
        mut(r)
    p = os.path.join(T, name + '_release.json'); W(p, r); return p
v = gate('D10', 'release', RJ, relf('D10'), 'CAD'); rec('D10_releaseCadPass', v.get('pass') is True, v.get('failed'))
v = gate('D11', 'release', RJ, relf('D11', lambda r: r.__setitem__('released', False)), 'CAD'); rec('D11_releaseNotReleased', v.get('pass') is False and 'released' in v['failed'], v.get('failed'))
v = gate('D12', 'release', RJ, relf('D12', lambda r: r['meshBudget'].__setitem__('cap', 5)), 'CAD'); rec('D12_releaseNoBudgetExtension', v.get('pass') is False and 'budget' in v['failed'], v.get('failed'))
v = gate('D13', 'release', RJ, relf('D13', lambda r: r.__setitem__('readinessSHA256', '0' * 64)), 'CAD'); rec('D13_releaseOtherReadiness', v.get('pass') is False and 'readiness' in v['failed'], v.get('failed'))
v = gate('D14', 'release', RJ, relf('D14', lambda r: r.__setitem__('authorizedArms', ['CAD'])), 'MESH'); rec('D14_releaseMeshNotAuthorized', v.get('pass') is False and 'arm' in v['failed'], v.get('failed'))
v = gate('D20', 'mesh-gate', RJ, relf('D20'), ROOT, 'H', VD); rec('D20_meshGateHPass', v.get('pass') is True and v.get('meshAfterIfRun') == 6, v.get('failed'))
v = gate('D21', 'mesh-gate', RJ, relf('D21'), ROOT, 'stiff13', VD); rec('D21_meshGateStiff13WithoutH', v.get('pass') is False and 'previousPassed' in v['failed'], v.get('failed'))
os.makedirs(os.path.join(ROOT, 'mesh', 'H')); W(os.path.join(VD, 'MESH_H.json'), {'verdict': 'W3_MESH_PASS', 'case': 'H', 'readinessSHA256': RSHA})
v = gate('D22', 'mesh-gate', RJ, relf('D22'), ROOT, 'H', VD); rec('D22_meshGateSecondH', v.get('pass') is False and 'ownAbsent' in v['failed'], v.get('failed'))
v = gate('D23', 'mesh-gate', RJ, relf('D23'), ROOT, 'stiff13', VD); rec('D23_meshGateStiff13AfterHPass', v.get('pass') is True and v.get('meshAfterIfRun') == 7, v.get('failed'))
W(os.path.join(VD, 'MESH_H.json'), {'verdict': 'W3_MESH_HOLD', 'case': 'H', 'readinessSHA256': RSHA})
v = gate('D24', 'mesh-gate', RJ, relf('D24'), ROOT, 'stiff13', VD); rec('D24_meshGateGlobalStopAfterHHold', v.get('pass') is False and 'previousPassed' in v['failed'], v.get('failed'))
v = gate('D25', 'mesh-gate', RJ, relf('D25', lambda r: r.__setitem__('cadAcceptanceSHA256', '0' * 64)), ROOT, 'H', VD); rec('D25_meshGateCadAcceptanceNotPinned', v.get('pass') is False and 'cadAcceptance' in v['failed'], v.get('failed'))
os.makedirs(os.path.join(ROOT, 'mesh', 'soft2'))
v = gate('D26', 'mesh-gate', RJ, relf('D26'), ROOT, 'stiff13', VD); rec('D26_meshGateLaterFolderExists', v.get('pass') is False and 'laterAbsent' in v['failed'], v.get('failed'))
RD2 = copy.deepcopy(RD); RD2['status'] = 'RELEASED'; RJ2 = os.path.join(T, 'readiness_tampered.json'); W(RJ2, RD2)
r2 = copy.deepcopy(REL); r2['readinessSHA256'] = fsha(RJ2); p2 = os.path.join(T, 'D27_release.json'); W(p2, r2)
v = gate('D27', 'release', RJ2, p2, 'CAD'); rec('D27_readinessStatusTampered', v.get('pass') is False and 'readinessStatus' in v['failed'], v.get('failed'))
ok = all(t['ok'] for t in tests)
res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3GatesSelftest.v1', 'zeroMesh': True, 'matlab': 0, 'tests': len(tests), 'passed': sum(t['ok'] for t in tests), 'failedTests': [t for t in tests if not t['ok']],
       'results': tests, 'sourcesSHA256': {n: fsha(os.path.join(H, n)) for n in ('lp2b2w3_accept.py', 'lp2b2w3_cad_verify.py', 'lp2b2w3_gates.py', 'lp2b2w3_binding.py', 'lp2b2w3_binding_selftest_fixture.py')},
       'syntheticDeclared': ['W3 identity fields on copies of E4CAD / E4', 'W3 CAD boolean set on the E4CAD copy', 'protection records', 'release records', 'campaign folder states'], 'pass': ok}
shutil.rmtree(T, ignore_errors=True)
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('W3 GATES SELFTEST', f"{res['passed']}/{res['tests']}", 'PASS' if ok else 'FAIL', [(t['name'], t['detail']) for t in res['failedTests']])
