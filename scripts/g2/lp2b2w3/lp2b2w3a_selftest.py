"""LP2-B2.1-WP3 amendment W3A: ZERO-CAD / ZERO-MESH self-test of the three corrections (review 6128611424). No MATLAB. Everything runs in a
temporary folder on COPIES of the actual E4CAD / E4 records (soft1 S11 fixture). Declared synthetic elements: W3 identity fields on the copies,
the W3 CAD boolean set, the MESH record's exterior.dl (= the E4CAD dl; E4 did not record dl), release / authorization / protection records,
verdict files and campaign folder states. The actual execution clone head is used as reviewedHead (it must be clean).
 V  cad verify v2: E4CAD PASS (tangent segments, arc spans, dl export); displaced / shortened / missing tangent segment, changed dl export
 B  binding v2: b13 exact dl CAD = MESH (pass), changed MESH dl value with unchanged metadata, changed MESH dl export bytes, permuted columns;
    b14 arrays hash present / None with missing file
 A  accept v2: --cad PASS; stale verification, protection digest mismatch, wrong release kind, wrong reviewedHead, wrong authorization text hash;
    --mesh on E4: HOLD only on checks64 (fixture exceptions not carried over), binding incl. b13 / b14 true
 G  gates v2: cad-acceptance PASS / stale verdict input / independent HOLD / wrong caseId / wrong state pin / mesh folder; launch CAD H PASS,
    CAD stiff13 after H PASS, prior driver-only folder, prior MATLAB pass with independent HOLD, own driver-only folder, unexpected entry,
    MESH H PASS, changed accepted CAD input, wrong reviewed head, protection digest mismatch, MESH stiff13 after a started-but-unverdicted H
usage: python -P lp2b2w3a_selftest.py <execRepo> <out.json>"""
import copy, hashlib, json, os, shutil, subprocess, sys, tempfile
import numpy as np
R, OUT = [os.path.abspath(a) for a in sys.argv[1:3]]
H = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable; sys.path.insert(0, H)
import lp2b2w3_binding_selftest_fixture as FX  # noqa: E402
import lp2b2w3a_binding as B2  # noqa: E402
from lp2b2w3a_common import fsha, head, rel  # noqa: E402
J = lambda p: json.load(open(p, encoding='utf-8'))
W = lambda p, d: (os.makedirs(os.path.dirname(p), exist_ok=True), json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), indent=1))
E = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2d_e4'); EV = os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r5b', 'post')
REF = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c', 'S11_soft1')
T = tempfile.mkdtemp(prefix='w3a_'); tests = []; HEAD, CLEAN = head(R); assert CLEAN, 'execution clone must be clean'
def rec(n, ok, d): tests.append({'name': n, 'ok': bool(ok), 'detail': d})
def run(args, cwd=T):
    r = subprocess.run([PY, '-P'] + args, capture_output=True, text=True, cwd=cwd); return r.stdout + r.stderr[-1500:]
def V_(p): return J(p) if os.path.isfile(p) else {'verdict': 'NO_OUTPUT'}
CASE = FX.CASE; K0 = FX.contract(R); CJ = os.path.join(T, 'contract.json'); W(CJ, K0); CSHA = fsha(CJ)
ORDER = ['H', 'stiff13', 'soft2', 'soft1']
PINS = {c: {'state': K0['cases'][CASE]['stateSHA256']} for c in ORDER}; PINS[CASE] = {'state': K0['cases'][CASE]['stateSHA256']}
CADB = ['stageReady', 'ringSubdivision', 'holeSubdivision', 'ringParentsExact', 'holeParentsExact', 'cadExact', 'fiveFaces', 'ringEdges76', 'holeEdges152', 'oneEnvelopeCrossingPair',
        'seedSpacing040', 'seedRecordEqualsReadiness', 'ringHedge175', 'holeHedge031', 'holeHedgeAboveLongestSubArc', 'ringHedgeAboveLongestSubArc']
RD = {'schema': 'fixture', 'status': 'W3A_PREPARED_NOT_RELEASED', 'contract': {'path': rel(R, CJ), 'sha256': CSHA},
      'campaign': {'order': ORDER, 'parentPins': PINS, 'cadBooleans': CADB, 'auditHard': J(os.path.join(R, 'matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json'))['e4']['auditHard']},
      'pilot': {'checkNames': J(os.path.join(R, 'matlab', 'g2', 'lp2b2v2b', 'G2_LP2B2_1_V2B_READINESS.json'))['pilot']['checkNames']}}
RJ = os.path.join(T, 'readiness.json'); W(RJ, RD); RSHA = fsha(RJ)
AUTH = os.path.join(T, 'AUTH.md'); open(AUTH, 'w').write('CONTROL authorization text (synthetic)\n'); DIG = 'd' * 64
def release(kind, **kw):
    r = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ARelease.v1', 'released': True, 'kind': kind, 'readinessSHA256': RSHA, 'contractSHA256': CSHA, 'reviewedHead': HEAD, 'authorizedOrder': ORDER,
         'meshBudget': {'consumedBefore': 5, 'cap': 9}, 'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-CONTROL', 'reviewedCommit': HEAD},
         'investigatorAuthorization': {'url': 'https://github.com/mfs9697/NewMetacomp/issues/CONTROL', 'textPath': rel(R, AUTH), 'textSHA256': fsha(AUTH)},
         'protection': {'unionFiles': 1, 'unionManifestSHA256': DIG}}
    r.update(kw); return r
def relfile(name, r):
    p = os.path.join(T, 'rel_' + name + '.json'); W(p, r); return p, fsha(p)
PJ = os.path.join(T, 'protected.json'); W(PJ, {'pass': True, 'campaignOnly': True, 'baseUnionManifestSHA256': DIG})
CA_E4 = J(os.path.join(E, 'E4CAD', 'ARM.json')); DL = np.asarray(CA_E4['v2d']['dl'], dtype='<f8')
def dlfile(path, a): a.ravel(order='F').tofile(path)
def make_cad(root, case, relsha, mut=None):
    d = os.path.join(root, 'cad', case); os.makedirs(os.path.join(d, 'export'), exist_ok=True)
    A = FX.augment(CA_E4, 'CAD', R); A.update({'caseId': case, 'readinessSHA256': RSHA, 'releaseSHA256': relsha, 'cadChecks': {n: True for n in CADB}})
    if mut: mut(A)
    W(os.path.join(d, 'ARM.json'), A); dlfile(os.path.join(d, 'export', 'dl.f64'), np.asarray(A['v2d']['dl'], dtype='<f8'))
    for k in ('Ring', 'Hole'):
        for i in (1, 2, 3):
            shutil.copyfile(os.path.join(REF, f'state{k}{i}.f64'), os.path.join(d, 'export', f'parent{k}{i}.f64'))
    K = J(os.path.join(E, 'E4CAD_driver', 'ARM_CALLS.json')); K.update({'arm': f'CAD:{case}', 'head': HEAD, 'readinessSHA256': RSHA, 'releaseSHA256': relsha})
    W(os.path.join(root, 'cad', case + '_driver', 'ARM_CALLS.json'), K); return d
# ---------------- V: cad verify v2
VR = os.path.join(T, 'vroot'); RELC, RELCS = relfile('cad', release('CAD'))
def cadver(name, d, cj=CJ):
    o = os.path.join(T, name + '.json'); run([os.path.join(H, 'lp2b2w3a_cad_verify.py'), R, cj, CASE, d, o]); return V_(o)
d0 = make_cad(VR, CASE, RELCS); v = cadver('V00', d0); rec('V00_cadVerifyPass', v['verdict'] == 'W3A_CAD_VERIFY_PASS', v.get('failed'))
def tangcol(A):
    D = np.asarray(A['v2d']['dl'], dtype=float); T_ = np.array(K0['cases'][CASE]['envelope']['tip_mm']); C1 = np.array([152.4, 69.85]); dd = np.linalg.norm(C1 - T_); u = (C1 - T_) / dd
    up = np.array([-u[1], u[0]]); sa = (20.05 - 15) / dd; nu = -sa * u + np.sqrt(1 - sa * sa) * up; a = T_ + 15 * nu
    j = next(j for j in range(D.shape[1]) if D[0, j] == 2 and min(np.linalg.norm(D[[1, 3], j] - a), np.linalg.norm(D[[2, 4], j] - a)) <= 1e-9); return D, j, nu
def m_disp(A):
    D, j, nu = tangcol(A); D[1:3, j] += 1e-6 * nu[0]; D[3:5, j] += 1e-6 * nu[1]; A['v2d']['dl'] = D.tolist()
def m_short(A):
    D, j, nu = tangcol(A); p0, p1 = D[[1, 3], j].copy(), D[[2, 4], j].copy(); q = p1 + 1e-6 * (p0 - p1) / np.linalg.norm(p0 - p1); D[2, j], D[4, j] = q; A['v2d']['dl'] = D.tolist()
def m_miss(A):
    D, j, nu = tangcol(A); A['v2d']['dl'] = np.delete(D, j, axis=1).tolist()
for nm, mu in (('V01_tangentDisplaced', m_disp), ('V02_tangentShortened', m_short), ('V03_tangentMissing', m_miss)):
    v = cadver(nm, make_cad(os.path.join(T, nm), CASE, RELCS, mu)); rec(nm, 'v06b_tangentSegments' in (v.get('failed') or []), v.get('failed'))
d4 = make_cad(os.path.join(T, 'V04'), CASE, RELCS); b = bytearray(open(os.path.join(d4, 'export', 'dl.f64'), 'rb').read()); b[8] ^= 1; open(os.path.join(d4, 'export', 'dl.f64'), 'wb').write(bytes(b))
v = cadver('V04', d4); rec('V04_dlExportChanged', 'v11_dlExport' in (v.get('failed') or []), v.get('failed'))
# ---------------- B: binding v2
CK = J(os.path.join(E, 'E4CAD_driver', 'ARM_CALLS.json')); MK = J(os.path.join(E, 'E4_driver', 'ARM_CALLS.json'))
MD = os.path.join(T, 'mesh_fixture'); shutil.copytree(os.path.join(E, 'E4'), MD)
MA = FX.augment(J(os.path.join(E, 'E4', 'ARM.json')), 'MESH', R); MA['exterior']['dl'] = DL.tolist(); dlfile(os.path.join(MD, 'export', 'dl.f64'), DL)
CA = J(os.path.join(d0, 'ARM.json'))
def bind(ma=MA, mx=os.path.join(MD, 'export'), md=MD):
    return B2.bind2(K0, CASE, CA, CK, ma, MK, mx, os.path.join(d0, 'export'), md, R)
r = bind(); rec('B00_bindingV2Pass', r['pass'], r['failed'])
m1 = copy.deepcopy(MA); m1['exterior']['dl'][1][5] += 1e-12; r = bind(m1); rec('B01_meshDlValueChanged', 'b13_dlExact' in r['failed'] and r['failed'] == ['b13_dlExact'], r['failed'])
mx2 = os.path.join(T, 'mx2'); shutil.copytree(os.path.join(MD, 'export'), mx2); bb = bytearray(open(os.path.join(mx2, 'dl.f64'), 'rb').read()); bb[16] ^= 1; open(os.path.join(mx2, 'dl.f64'), 'wb').write(bytes(bb))
r = bind(mx=mx2); rec('B02_meshDlExportChanged', 'b13_dlExact' in r['failed'], r['failed'])
m3 = copy.deepcopy(MA); a = np.asarray(m3['exterior']['dl']); a[:, [0, 1]] = a[:, [1, 0]]; m3['exterior']['dl'] = a.tolist(); r = bind(m3)
rec('B03_meshDlColumnsPermuted', 'b13_dlExact' in r['failed'] and r['info'].get('dlCanonicalEqual_informative') is True, {'failed': r['failed'], 'canonical': r['info'].get('dlCanonicalEqual_informative')})
m4 = copy.deepcopy(MA); m4['arraysFileSHA256'] = None; md4 = os.path.join(T, 'md4'); os.makedirs(md4); r = bind(m4, md=md4); rec('B04_arraysHashNoneMissingFile', 'b14_arraysHash' in r['failed'], r['failed'])
# ---------------- A: accept v2 (CAD on a campaign-shaped root)
AR = os.path.join(T, 'aroot'); LOG = os.path.join(T, 'driver.log'); open(LOG, 'w').write('ARM_CALLS ok\n')
make_cad(AR, CASE, RELCS); VJ = os.path.join(T, 'A_verify.json'); run([os.path.join(H, 'lp2b2w3a_cad_verify.py'), R, CJ, CASE, os.path.join(AR, 'cad', CASE), VJ])
def acad(name, lj=RELC, pj=PJ, dig=DIG, vj=VJ):
    o = os.path.join(T, name + '.json'); out = run([os.path.join(H, 'lp2b2w3a_accept.py'), '--cad', R, RJ, lj, CASE, AR, LOG, vj, pj, dig, o]); v = V_(o); v['_out'] = out[-300:]; return v
RD2 = copy.deepcopy(RD); RD2['campaign']['order'] = ORDER  # same
v = acad('A00'); rec('A00_acceptCadPass', v.get('verdict') == 'W3A_CAD_PASS', v.get('failed') or v.get('_out'))
v = acad('A02', dig='e' * 64); rec('A02_protectionDigestMismatch', 'protected' in (v.get('failed') or []), v.get('failed'))
p, s = relfile('meshkind', release('MESH', cadAcceptanceSHA256='a' * 64, cadReleaseSHA256='b' * 64)); v = acad('A03', lj=p); rec('A03_wrongReleaseKind', 'identity' in (v.get('failed') or []), v.get('failed'))
p, s = relfile('head', release('CAD', reviewedHead='0' * 40)); v = acad('A04', lj=p); rec('A04_wrongReviewedHead', 'identity' in (v.get('failed') or []), v.get('failed'))
rr = release('CAD'); rr['investigatorAuthorization']['textSHA256'] = '1' * 64; p, s = relfile('auth', rr); v = acad('A05', lj=p); rec('A05_authorizationTextHashWrong', 'identity' in (v.get('failed') or []), v.get('failed'))
A1 = J(os.path.join(AR, 'cad', CASE, 'ARM.json')); A1['seconds'] = 1.0; W(os.path.join(AR, 'cad', CASE, 'ARM.json'), A1)
v = acad('A01'); rec('A01_staleVerification', 'verify' in (v.get('failed') or []), v.get('failed'))
# mesh acceptance on E4 (synthetic identity), CAD arm = fresh fixture copy
MR = os.path.join(T, 'mroot'); make_cad(MR, CASE, None)
RELM, RELMS = relfile('mesh', release('MESH', cadAcceptanceSHA256='a' * 64, cadReleaseSHA256=RELCS))
ca = J(os.path.join(MR, 'cad', CASE, 'ARM.json')); ca['releaseSHA256'] = RELMS; W(os.path.join(MR, 'cad', CASE, 'ARM.json'), ca)
mdir = os.path.join(MR, 'mesh', CASE); shutil.copytree(MD, mdir); ma = copy.deepcopy(MA); ma.update({'readinessSHA256': RSHA, 'releaseSHA256': RELMS}); W(os.path.join(mdir, 'ARM.json'), ma)
ix = J(os.path.join(mdir, 'export', 'RAW_INDEX.json')); ix.append({'file': 'dl.f64', 'shape': list(DL.shape), 'class': 'double'}); W(os.path.join(mdir, 'export', 'RAW_INDEX.json'), ix)
mk = copy.deepcopy(MK); mk.update({'arm': f'MESH:{CASE}', 'head': HEAD, 'readinessSHA256': RSHA, 'releaseSHA256': RELMS}); W(os.path.join(MR, 'mesh', CASE + '_driver', 'ARM_CALLS.json'), mk)
o = os.path.join(T, 'A10.json'); out = run([os.path.join(H, 'lp2b2w3a_accept.py'), '--mesh', R, RJ, RELM, CASE, MR, LOG, os.path.join(EV, 'VERIFY_E4.json'), os.path.join(EV, 'HOLE_VERIFY_E4.json'),
                                           os.path.join(EV, 'AUDIT_E4.json'), PJ, DIG, o]); v = V_(o)
rec('A10_acceptMeshE4HoldsOnlyOnChecks64', v.get('verdict') == 'W3A_MESH_HOLD' and v.get('failed') == ['checks64'] and (v.get('binding') or {}).get('checks', {}).get('b13_dlExact') is True
    and (v.get('binding') or {}).get('checks', {}).get('b14_arraysHash') is True, {'failed': v.get('failed'), 'checksFalse': v.get('checksFalse'), 'out': out[-300:]})
# ---------------- G: gates v2
G = os.path.join(H, 'lp2b2w3a_gates.py')
def gate(name, *a):
    o = os.path.join(T, name + '.json'); out = run([G] + list(a) + [o]); v = V_(o); v['_out'] = out[-300:]; return v
def campaign(name):
    root = os.path.join(T, name); os.makedirs(os.path.join(root, 'verdicts'), exist_ok=True)
    for cs in ORDER:
        d = make_cad(root, cs, RELCS); vf = os.path.join(root, 'verdicts', f'CAD_VERIFY_{cs}.json'); run([os.path.join(H, 'lp2b2w3a_cad_verify.py'), R, CJ, CASE, d, vf])
        W2 = J(vf); W2['case'] = cs; W(vf, W2)
        ins = {rel(R, os.path.join(d, 'ARM.json')): fsha(os.path.join(d, 'ARM.json')), rel(R, os.path.join(root, 'cad', cs + '_driver', 'ARM_CALLS.json')): fsha(os.path.join(root, 'cad', cs + '_driver', 'ARM_CALLS.json'))}
        W(os.path.join(root, 'verdicts', f'CAD_{cs}.json'), {'verdict': 'W3A_CAD_PASS', 'case': cs, 'readinessSHA256': RSHA, 'contractSHA256': CSHA, 'releaseSHA256': RELCS,
                                                            'stateSHA256': PINS[cs]['state'], 'inputsSHA256': ins})
    return root
C0 = campaign('g0'); v = gate('G00', 'cad-acceptance', R, RJ, RELC, C0); rec('G00_cadAcceptancePass', v.get('verdict') == 'W3A_CAD_ALL_PASS', v.get('failed'))
C1 = campaign('g1'); a = J(os.path.join(C1, 'cad', 'soft2', 'ARM.json')); a['note'] = 'changed after verdict'; W(os.path.join(C1, 'cad', 'soft2', 'ARM.json'), a)
v = gate('G01', 'cad-acceptance', R, RJ, RELC, C1); rec('G01_cadAcceptanceStaleInput', v.get('verdict') == 'W3A_CAD_HOLD' and 'soft2' in v.get('failed', []), v.get('failed'))
C2 = campaign('g2'); vv = J(os.path.join(C2, 'verdicts', 'CAD_H.json')); vv['verdict'] = 'W3A_CAD_HOLD'; W(os.path.join(C2, 'verdicts', 'CAD_H.json'), vv)
v = gate('G02', 'cad-acceptance', R, RJ, RELC, C2); rec('G02_cadAcceptanceIndependentHold', v.get('verdict') == 'W3A_CAD_HOLD' and 'H' in v.get('failed', []), v.get('failed'))
C3 = campaign('g3'); a = J(os.path.join(C3, 'cad', 'stiff13', 'ARM.json')); a['caseId'] = 'soft1'; W(os.path.join(C3, 'cad', 'stiff13', 'ARM.json'), a)
v = gate('G03', 'cad-acceptance', R, RJ, RELC, C3); rec('G03_cadAcceptanceWrongCaseId', v.get('verdict') == 'W3A_CAD_HOLD' and 'stiff13' in v.get('failed', []), v.get('failed'))
C4 = campaign('g4'); vv = J(os.path.join(C4, 'verdicts', 'CAD_soft1.json')); vv['stateSHA256'] = '0' * 64; W(os.path.join(C4, 'verdicts', 'CAD_soft1.json'), vv)
v = gate('G04', 'cad-acceptance', R, RJ, RELC, C4); rec('G04_cadAcceptanceWrongStatePin', v.get('verdict') == 'W3A_CAD_HOLD' and 'soft1' in v.get('failed', []), v.get('failed'))
C5 = campaign('g5'); os.makedirs(os.path.join(C5, 'mesh', 'H_driver')); v = gate('G05', 'cad-acceptance', R, RJ, RELC, C5)
rec('G05_cadAcceptanceMeshFolderExists', v.get('verdict') == 'W3A_CAD_HOLD' and 'meshFolderExists' in v.get('failed', []), v.get('failed'))
# launch gates
E0 = os.path.join(T, 'l0'); os.makedirs(E0)
v = gate('G10', 'launch', R, RJ, RELC, 'CAD', 'H', E0, PJ); rec('G10_launchCadHPass', v.get('pass') is True, v.get('failed') or v.get('_out'))
L1 = campaign('l1')
for cs in ('stiff13', 'soft2', 'soft1'):
    shutil.rmtree(os.path.join(L1, 'cad', cs)); shutil.rmtree(os.path.join(L1, 'cad', cs + '_driver'))
v = gate('G11', 'launch', R, RJ, RELC, 'CAD', 'stiff13', L1, PJ); rec('G11_launchCadStiff13AfterHPass', v.get('pass') is True and len(v.get('precedingFiles') or []) >= 3, v.get('failed') or v.get('_out'))
L2 = os.path.join(T, 'l2'); os.makedirs(os.path.join(L2, 'cad', 'H_driver')); v = gate('G12', 'launch', R, RJ, RELC, 'CAD', 'stiff13', L2, PJ)
rec('G12_priorDriverOnlyFolder', v.get('pass') is False and 'previousIndependentPass' in v['failed'], v.get('failed'))
vv = J(os.path.join(L1, 'verdicts', 'CAD_H.json')); vv['verdict'] = 'W3A_CAD_HOLD'; W(os.path.join(L1, 'verdicts', 'CAD_H.json'), vv)
v = gate('G13', 'launch', R, RJ, RELC, 'CAD', 'stiff13', L1, PJ); rec('G13_priorMatlabPassIndependentHold', v.get('pass') is False and 'previousIndependentPass' in v['failed'], v.get('failed'))
L3 = os.path.join(T, 'l3'); os.makedirs(os.path.join(L3, 'cad', 'H_driver')); v = gate('G14', 'launch', R, RJ, RELC, 'CAD', 'H', L3, PJ)
rec('G14_ownDriverOnlyFolder', v.get('pass') is False and 'ownAndLaterAbsent' in v['failed'], v.get('failed'))
L4 = os.path.join(T, 'l4'); os.makedirs(os.path.join(L4, 'cad', 'stray')); v = gate('G15', 'launch', R, RJ, RELC, 'CAD', 'H', L4, PJ)
rec('G15_unexpectedEntry', v.get('pass') is False and 'noUnexpectedEntries' in v['failed'], v.get('failed'))
M0 = campaign('m0'); acc = gate('Gacc', 'cad-acceptance', R, RJ, RELC, M0); shutil.copyfile(os.path.join(T, 'Gacc.json'), os.path.join(M0, 'cad', 'CAD_ACCEPTANCE.json'))
RELM2, RELM2S = relfile('mesh2', release('MESH', cadAcceptanceSHA256=fsha(os.path.join(M0, 'cad', 'CAD_ACCEPTANCE.json')), cadReleaseSHA256=RELCS))
v = gate('G20', 'launch', R, RJ, RELM2, 'MESH', 'H', M0, PJ); rec('G20_launchMeshHPass', v.get('pass') is True and v.get('meshesAfterIfRun') == 6, v.get('failed') or v.get('_out'))
RELM3, _ = relfile('mesh3', release('MESH', cadAcceptanceSHA256=fsha(os.path.join(M0, 'cad', 'CAD_ACCEPTANCE.json')), cadReleaseSHA256=RELCS, reviewedHead='1' * 40))
v = gate('G22', 'launch', R, RJ, RELM3, 'MESH', 'H', M0, PJ); rec('G22_wrongReviewedHead', v.get('pass') is False and 'release' in v['failed'], v.get('failed'))
PJ2 = os.path.join(T, 'protected2.json'); W(PJ2, {'pass': True, 'campaignOnly': True, 'baseUnionManifestSHA256': 'f' * 64})
v = gate('G23', 'launch', R, RJ, RELM2, 'MESH', 'H', M0, PJ2); rec('G23_protectionDigestMismatch', v.get('pass') is False and 'protection' in v['failed'], v.get('failed'))
os.makedirs(os.path.join(M0, 'mesh', 'H_driver')); v = gate('G24', 'launch', R, RJ, RELM2, 'MESH', 'stiff13', M0, PJ)
rec('G24_meshAfterStartedUnverdictedH', v.get('pass') is False and 'previousIndependentPass' in v['failed'] and v.get('startedMeshAttemptsBefore') == 1, {'failed': v.get('failed'), 'started': v.get('startedMeshAttemptsBefore')})
os.rmdir(os.path.join(M0, 'mesh', 'H_driver'))
a = J(os.path.join(M0, 'cad', 'soft1', 'ARM.json')); a['note'] = 'changed after acceptance'; W(os.path.join(M0, 'cad', 'soft1', 'ARM.json'), a)
v = gate('G21', 'launch', R, RJ, RELM2, 'MESH', 'H', M0, PJ); rec('G21_acceptedCadInputChanged', v.get('pass') is False and 'cadAcceptance' in v['failed'], v.get('failed'))
ok = all(t['ok'] for t in tests)
srcs = ['lp2b2w3a_common.py', 'lp2b2w3a_binding.py', 'lp2b2w3a_cad_verify.py', 'lp2b2w3a_accept.py', 'lp2b2w3a_gates.py', 'lp2b2w3_binding.py', 'lp2b2w3_binding_selftest_fixture.py']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ASelftest.v1', 'zeroCad': True, 'zeroMesh': True, 'matlab': 0, 'executionHead': HEAD, 'tests': len(tests), 'passed': sum(t['ok'] for t in tests),
       'failedTests': [t for t in tests if not t['ok']], 'results': tests, 'sourcesSHA256': {n: fsha(os.path.join(H, n)) for n in srcs},
       'syntheticDeclared': ['W3 identity fields on copies of E4CAD / E4', 'W3 CAD boolean set', 'MESH exterior.dl = E4CAD dl (E4 recorded no dl)', 'release, authorization text, protection and verdict records',
                             'campaign folder states'], 'pass': ok}
shutil.rmtree(T, ignore_errors=True)
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('W3A SELFTEST', f"{res['passed']}/{res['tests']}", 'PASS' if ok else 'FAIL', [(t['name'], t['detail']) for t in res['failedTests']])
