"""LP2-B2.1-WP3 amendment W3A (review 6128611424): pinned acceptance of ONE arm, derived from lp2b2w3_accept.py. All scientific checks and
tolerances are unchanged; the corrections bind identity end to end. NOT RUN in the preparation. Anything missing -> HOLD.
Changes relative to lp2b2w3_accept.py:
 identity   the W3A release record is valid for THIS arm kind (lp2b2w3a_common.release_check: readiness amendment SHA, input-contract SHA,
            reviewedHead = actual execution head and clean clone, exact order, budget 5 / 9, explicit review and authorization text hash,
            full protection digest); ARM and ARM_CALLS carry the readiness and release SHA-256; ARM_CALLS head = reviewedHead
 protected  the W3A campaign guard passes and its base-union digest equals, in FULL (64 hex), the release digest given on the command line
 verify     (CAD) the W3A independent dl verification passes for this case and contract AND is not stale: every input it declares re-hashes
 binding    (CAD) cad_only2 incl. c12 (export dl = record dl); (MESH) bind2 incl. b13 full dl CAD = MESH exactly and b14 arrays hash (no None==None)
 inputs     the verdict lists the SHA-256 of every input it actually checked (inputsSHA256); the launch gate of the next arm re-hashes them
usage: python -P lp2b2w3a_accept.py --cad  <repo> <readiness> <release.json> <case> <campaignRoot> <driverLog> <cadVerify.json> <protected.json> <digest64> <out.json>
       python -P lp2b2w3a_accept.py --mesh <repo> <readiness> <release.json> <case> <campaignRoot> <driverLog> <interface.json> <holeVerify.json> <audit.json>
                                           <protected.json> <digest64> <out.json>"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lp2b2w3a_binding as B2
from lp2b2w3a_common import J, ab, fsha, is64, rel, release_check, verdict_inputs_ok
MODE = sys.argv[1]; assert MODE in ('--cad', '--mesh')
if MODE == '--cad':
    REPO, RJ, LJ, CASE, ROOT, LOG, VJ, PJ, DIG, OUT = sys.argv[2:12]
else:
    REPO, RJ, LJ, CASE, ROOT, LOG, IJ, HJ, AJ, PJ, DIG, OUT = sys.argv[2:14]
KIND = 'CAD' if MODE == '--cad' else 'MESH'
RD = J(RJ); RSHA = fsha(RJ); REL = J(LJ) or {}; RELSHA = fsha(LJ); CJ = ab(REPO, ((RD or {}).get('contract') or {}).get('path', 'x')); KC = J(CJ)
AD = os.path.join(ROOT, KIND.lower(), CASE); DD = os.path.join(ROOT, KIND.lower(), CASE + '_driver'); XD = os.path.join(AD, 'export')
A = J(os.path.join(AD, 'ARM.json')); K = J(os.path.join(DD, 'ARM_CALLS.json')); PR = J(PJ)
raw = open(LOG, 'rb').read() if os.path.isfile(LOG) else b''; log = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', errors='replace')
ini = (A or {}).get('initialization') or {}; c = {}
okR, relChecks = release_check(REPO, RD, RSHA, REL, RELSHA, KIND)
c['identity'] = bool(okR and A and K and KC and A.get('armKind') == KIND and A.get('caseId') == CASE and K.get('arm') == f'{KIND}:{CASE}' and K.get('head') == REL.get('reviewedHead')
                     and K.get('readinessSHA256') == RSHA == A.get('readinessSHA256') and K.get('releaseSHA256') == RELSHA == A.get('releaseSHA256')
                     and ini.get('pass') is True and isinstance(ini.get('checks'), dict) and len(ini['checks']) == 4 and all(v is True for v in ini['checks'].values())
                     and K.get('exception') == '' and 'ARM_DRIVER_ERROR' not in log and str(A.get('stateSHA256', '')).lower() == RD['campaign']['parentPins'][CASE]['state'])
c['protected'] = bool(PR and PR.get('pass') is True and is64(DIG) and PR.get('baseUnionManifestSHA256') == DIG == (REL.get('protection') or {}).get('unionManifestSHA256')
                      and PR.get('campaignOnly') is True)
ins = {}
for p in [os.path.join(AD, 'ARM.json'), os.path.join(DD, 'ARM_CALLS.json'), LOG, PJ, RJ, CJ, LJ] + ([os.path.join(AD, 'ARM_ARRAYS.mat')] if KIND == 'MESH' else []):
    ins[rel(REPO, p)] = fsha(p)
if os.path.isdir(XD):
    for n in sorted(os.listdir(XD)):
        ins[rel(REPO, os.path.join(XD, n))] = fsha(os.path.join(XD, n))
if MODE == '--cad':
    b = B2.cad_only2(KC, CASE, A, K, XD, REPO); c['binding'] = b['pass']
    e = (A or {}).get('cadChecks') or {}; NAMES = RD['campaign']['cadBooleans']
    c['cad'] = bool(A and A.get('stage') == 'CAD_ONLY_READY' and A.get('pass') is True and sorted(e) == sorted(NAMES) and all(e.get(n) is True for n in NAMES))
    V = J(VJ); fresh, stale = verdict_inputs_ok(REPO, V)
    c['verify'] = bool(V and V.get('verdict') == 'W3A_CAD_VERIFY_PASS' and V.get('case') == CASE and V.get('contractSHA256') == fsha(CJ) and fresh)
    ins[rel(REPO, VJ)] = fsha(VJ)
    okI = all(is64(v) for v in ins.values()); ok = all(c.values()) and okI
    res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ACadVerdict.v1', 'case': CASE, 'armKind': 'CAD', 'checks': c, 'failed': [k for k, v in c.items() if not v] + ([] if okI else ['inputsMissing']),
           'verdict': 'W3A_CAD_PASS' if ok else 'W3A_CAD_HOLD', 'readinessSHA256': RSHA, 'contractSHA256': fsha(CJ), 'releaseSHA256': RELSHA, 'reviewedHead': REL.get('reviewedHead'),
           'stateSHA256': (A or {}).get('stateSHA256'), 'inputsSHA256': ins, 'releaseChecks': relChecks, 'staleVerifyInputs': stale, 'binding': b}
    json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str); print('W3A CAD', CASE, res['verdict'], res['failed']); sys.exit(0)
CAD = os.path.join(ROOT, 'cad', CASE); CDD = os.path.join(ROOT, 'cad', CASE + '_driver'); CA = J(os.path.join(CAD, 'ARM.json')); CK = J(os.path.join(CDD, 'ARM_CALLS.json'))
for p in (os.path.join(CAD, 'ARM.json'), os.path.join(CDD, 'ARM_CALLS.json'), os.path.join(CAD, 'export', 'dl.f64'), IJ, HJ, AJ):
    ins[rel(REPO, p)] = fsha(p)
b = B2.bind2(KC, CASE, CA, CK, A, K, XD, os.path.join(CAD, 'export'), AD, REPO); c['binding'] = b['pass']
IX = {x['file'][:-4]: x for x in (J(os.path.join(XD, 'RAW_INDEX.json')) or [])}; CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]])
rd = lambda n: np.fromfile(os.path.join(XD, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
def indep(radius, prefix):
    try:
        X6 = rd('X6'); T6 = rd('T6').astype(int) - 1; n3 = int(T6[:, :3].max()) + 1; ok = True
        for k in range(3):
            cc = CEN[k]; v = np.where(np.abs(np.linalg.norm(X6[:n3] - cc, axis=1) - radius) <= 1e-9)[0]; Xm = X6[v]; Pp = rd(f'{prefix}{k + 1}')
            am = np.mod(np.degrees(np.arctan2(Xm[:, 1] - cc[1], Xm[:, 0] - cc[0])), 360); ap = np.mod(np.degrees(np.arctan2(Pp[:, 1] - cc[1], Pp[:, 0] - cc[0])), 360)
            for q0 in (0, 90, 180, 270):
                Am = Xm[np.mod(am - q0 + 1e-9, 360) <= 90 + 2e-9]; Bp = Pp[np.mod(ap - q0 + 1e-9, 360) <= 90 + 2e-9]
                ok &= len(Am) == len(Bp) and all(np.min(np.max(np.abs(Am - x), axis=1)) <= 1e-12 for x in Bp) and all(np.min(np.max(np.abs(Bp - x), axis=1)) <= 1e-12 for x in Am)
        return bool(ok)
    except Exception:
        return False
def quad(Q):
    Q = [Q] if isinstance(Q, dict) else (Q or []); ks = sorted((q['ring'], q['quadrant_deg'][0]) for q in Q)
    return ks == sorted((r, a) for r in (1, 2, 3) for a in (0, 90, 180, 270)) and all(q['equal'] for q in Q)
errOK = lambda info: isinstance(info.get('maxComponentDiff_mm'), list) and len(info['maxComponentDiff_mm']) == 3 and all(x is not None and x <= 1e-12 for x in info['maxComponentDiff_mm'])
IFN = ['I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings']
HFN = ['H1_count152', 'H2_parentCoordinates', 'H3_noUncontrolledNodes', 'H4_voidSideOwnership', 'H5_equalCountsAllHoles']
V = J(IJ) or {}; HV = J(HJ) or {}; AU = J(AJ) or {}; Ki = (A or {}).get('interface') or {}; Kh = (A or {}).get('holes') or {}
c['interface'] = bool(quad((A or {}).get('quadrants')) and indep(19.05, 'parentRing') and all((Ki.get('checks') or {}).get(n) is True for n in IFN) and all((V.get('checks') or {}).get(n) is True for n in IFN)
                      and Ki.get('pass') is True and V.get('pass') is True and Ki.get('phaseMapPass') is True and V.get('parentStatePinVerified') is True and errOK(Ki.get('info') or {}) and errOK(V.get('info') or {}))
c['holes'] = bool(quad((A or {}).get('holeQuadrants')) and indep(6.35, 'parentHole') and all((Kh.get('checks') or {}).get(n) is True for n in HFN) and all((HV.get('checks') or {}).get(n) is True for n in HFN)
                  and Kh.get('pass') is True and HV.get('pass') is True and HV.get('parentStatePinVerified') is True and errOK(Kh.get('info') or {}) and errOK(HV.get('info') or {}))
ck = (A or {}).get('checks') or {}; NM = RD['pilot']['checkNames']
c['checks64'] = bool(A and A.get('joinPass') is True and len(NM) == 64 and sorted(ck) == sorted(NM) and A.get('checkNamesEqualReadiness') is True and all(ck.get(n) is True for n in NM)
                     and (A.get('failedChecks') or []) == [] and A.get('pass') is True)
AUH = RD['campaign']['auditHard']; aq = (AU.get('info') or {}).get('quality') or {}; ind = (A or {}).get('independent') or {}
c['audit'] = bool(len(AUH) == 11 and all((AU.get('checks') or {}).get(n) is True for n in AUH) and AU.get('pass') is True and AU.get('failed') == []
                  and aq.get('maxNeighborRatio', 9) <= 1.8 and aq.get('minAngle_deg', 0) >= 20 and aq.get('T3', 1e9) <= 40000
                  and ind.get('maxNeighborRatio', 9) <= 1.8 and ind.get('minAngle_deg', 0) >= 20 and ind.get('violations', 1) == 0 and isinstance((A or {}).get('T3'), int) and A['T3'] <= 40000)
xreq = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline', 'dl'] + \
       [f'parentRing{k}' for k in (1, 2, 3)] + [f'parentHole{k}' for k in (1, 2, 3)]
h = (A or {}).get('arraysFileSHA256'); f = fsha(os.path.join(AD, 'ARM_ARRAYS.mat'))
c['records'] = bool(A and all(r in IX and os.path.isfile(os.path.join(XD, r + '.f64')) for r in xreq) and os.path.isfile(os.path.join(XD, 'PARENT_PINS.json')) and is64(h) and f is not None and f == h)
bc = {}; areaInfo = {}
try:
    X3 = rd('X3'); T3 = rd('T3').astype(int) - 1; own = rd('owner').ravel().astype(int)
    for nm, p in (('pin', (25.4, 0.0)), ('roller', (482.6, 0.0)), ('load', (254.0, 203.2))):
        bc[nm] = int(np.sum(np.linalg.norm(X3 - np.array(p), axis=1) <= 1e-9))
    Pt = X3[T3]; ea = 0.5 * ((Pt[:, 1, 0] - Pt[:, 0, 0]) * (Pt[:, 2, 1] - Pt[:, 0, 1]) - (Pt[:, 2, 0] - Pt[:, 0, 0]) * (Pt[:, 1, 1] - Pt[:, 0, 1])); g = Pt.mean(1)
    pa = lambda Q: 0.5 * abs(float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]))); okA = bool(np.all(ea > 0))
    for k in range(3):
        o = lambda Q: Q[np.argsort(np.mod(np.arctan2(Q[:, 1] - CEN[k][1], Q[:, 0] - CEN[k][0]), 2 * np.pi))]
        want = pa(o(rd(f'parentRing{k + 1}'))) - pa(o(rd(f'parentHole{k + 1}'))); got = float(ea[own == k + 1].sum())
        inside = int(np.sum(np.linalg.norm(g - CEN[k], axis=1) < 6.35 * np.cos(np.pi / 152)))
        areaInfo[f'ring{k + 1}'] = {'ownedArea_mm2': got, 'polygonAnnulus_mm2': want, 'diff_mm2': got - want, 'centroidsInsideHole': inside}
        okA &= abs(got - want) <= 1e-9 and inside == 0
except Exception as ex_:
    okA = False; areaInfo['error'] = str(ex_)
c['bcNodes'] = bc == {'pin': 1, 'roller': 1, 'load': 1}
c['phaseAreas'] = bool(okA)
okI = all(is64(v) for v in ins.values()); ok = all(c.values()) and okI
res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3AMeshVerdict.v1', 'case': CASE, 'armKind': 'MESH', 'checks': c, 'failed': [k for k, v in c.items() if not v] + ([] if okI else ['inputsMissing']),
       'verdict': 'W3A_MESH_PASS' if ok else 'W3A_MESH_HOLD', 'readinessSHA256': RSHA, 'contractSHA256': fsha(CJ), 'releaseSHA256': RELSHA, 'reviewedHead': REL.get('reviewedHead'),
       'stateSHA256': (A or {}).get('stateSHA256'), 'inputsSHA256': ins, 'releaseChecks': relChecks, 'binding': b, 'bcNodes': bc, 'phaseAreas': areaInfo,
       'checksFalse': sorted(n for n in NM if ck.get(n) is not True), 'quality': {k: aq.get(k) for k in ('T3', 'minAngle_deg', 'maxNeighborRatio', 'estimatedDOF')},
       'legacyS12Diagnostics': {n: ck.get(n) for n in ('L01_legacyAuditorK9AsPredicted', 'L04_legacyClearanceTipGuideAsPredicted', 'L05_legacyClassificationAsFrozen', 'E01_designGatesPass')}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('W3A MESH', CASE, res['verdict'], res['failed'])
