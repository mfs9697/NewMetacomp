"""LP2-B2.1-WP3 PROSPECTIVE pinned acceptance of ONE arm of the four-candidate S12 campaign (read-only; JSON verdicts only). NOT RUN in WP3-PREP.
Anything missing, failed or inconsistent -> HOLD (no retry, tuning, fallback or repair). ALL 64 checks are applicable on S12 (the four
diagnostics that were informative on the E4 S11 fixture, L01 / L04 / L05 / E01, are evaluated against the S12 predictions and the S12 design).
 --cad   W3_CAD_PASS only if:
  identity    armKind CAD; caseId; ARM_CALLS arm 'CAD:<case>'; reviewed head; readiness and release SHA-256 in both records; initialization with
              its four checks; no exception / driver error; STATE = the W3 parent pin
  binding     the CAD-only part of the corrected safeguard (lp2b2w3_binding.cad_only): CAD-only schema (mesh-only fields absent), planned CAD
              summary values, subdivisions, parents = contract exports, envelope = contract, identity, accounting (generateMesh 0, decsg 1,
              geometryFromEdges 1, solver 0, complete profiler rows, no generateMesh / solver row)
  cad         stage CAD_ONLY_READY, arm pass, the exact readiness CAD boolean set all true
  verify      the independent dl verification lp2b2w3_cad_verify.py is W3_CAD_VERIFY_PASS for this case and this contract
  protected   the W3 protection guard passes with the given union count / digest prefix
 --mesh  W3_MESH_PASS only if:
  identity    as --cad for armKind MESH, ARM_CALLS arm 'MESH:<case>'
  binding     the FULL corrected safeguard lp2b2w3_binding.bind(CAD arm, mesh arm, contract) incl. byte-identical mesh parent exports
  interface   12 ring quadrant keys equal (MATLAB and independent recomputation); I1-I5 true in MATLAB and Python; both verdicts; max error <= 1e-12
  holes       the same for the 12 hole quadrants and H1-H5 (bitwise informative)
  checks64    join pass; check names = the 64 readiness names exactly; checkNamesEqualReadiness; EVERY one of the 64 true
  audit       each readiness audit-hard check true, audit pass, empty failed list; ratio <= 1.8, min angle >= 20, T3 <= 40000 (audit and MATLAB)
  records     ARM_ARRAYS.mat SHA-256 = arm record; the 21 exports, RAW_INDEX.json and PARENT_PINS.json present
  bcNodes     exactly one mesh node within 1e-9 mm of each of the pin (25.4, 0), roller (482.6, 0) and load (254, 203.2) (independent, exports)
  phaseAreas  per ring k: area of the elements owned by k = area(parent ring 76-gon) - area(parent hole 152-gon) (<= 1e-9 mm2); no element
              centroid inside a hole polygon; every signed area > 0 (independent, exports)
  protected   as --cad
usage: python -P lp2b2w3_accept.py --cad  <repo> <readiness> <contract> <case> <cadArmDir> <cadDriverDir> <driverLog> <cadVerify.json> <protected.json>
                                          <unionFiles> <unionPrefix> <reviewedHead> <releaseSHA> <out.json>
       python -P lp2b2w3_accept.py --mesh <repo> <readiness> <contract> <case> <meshArmDir> <meshDriverDir> <driverLog> <cadArmDir> <cadDriverDir>
                                          <interface.json> <holeVerify.json> <audit.json> <protected.json> <unionFiles> <unionPrefix> <reviewedHead> <releaseSHA> <out.json>"""
import hashlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lp2b2w3_binding as B
MODE = sys.argv[1]; assert MODE in ('--cad', '--mesh')
if MODE == '--cad':
    REPO, RJ, CJ, CASE, AD, DD, LOG, VJ, PJ, UF, UP, HEAD, RELSHA, OUT = sys.argv[2:16]
else:
    REPO, RJ, CJ, CASE, AD, DD, LOG, CAD, CDD, IJ, HJ, AJ, PJ, UF, UP, HEAD, RELSHA, OUT = sys.argv[2:20]
J = lambda p: json.load(open(p, encoding='utf-8')) if p and os.path.isfile(p) else None
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if p and os.path.isfile(p) else None
RD = J(RJ); RSHA = fsha(RJ); KC = J(CJ); A = J(os.path.join(AD, 'ARM.json')); K = J(os.path.join(DD, 'ARM_CALLS.json')); PR = J(PJ)
raw = open(LOG, 'rb').read() if os.path.isfile(LOG) else b''; log = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', errors='replace')
KIND = 'CAD' if MODE == '--cad' else 'MESH'; ini = (A or {}).get('initialization') or {}; c = {}
c['identity'] = bool(A and K and RD and A.get('armKind') == KIND and A.get('caseId') == CASE and K.get('arm') == f'{KIND}:{CASE}' and K.get('head') == HEAD
                     and K.get('readinessSHA256') == RSHA == A.get('readinessSHA256') and K.get('releaseSHA256') == RELSHA == A.get('releaseSHA256')
                     and ini.get('pass') is True and isinstance(ini.get('checks'), dict) and len(ini['checks']) == 4 and all(v is True for v in ini['checks'].values())
                     and K.get('exception') == '' and 'ARM_DRIVER_ERROR' not in log and str(A.get('stateSHA256', '')).lower() == RD['campaign']['parentPins'][CASE]['state'])
c['protected'] = bool(PR and PR.get('pass') is True and PR.get('unionFiles') == int(UF) and str(PR.get('unionManifestSHA256', '')).startswith(UP))
if MODE == '--cad':
    b = B.cad_only(KC, CASE, A, K, REPO); c['binding'] = b['pass']
    e = (A or {}).get('cadChecks') or {}; NAMES = RD['campaign']['cadBooleans']
    c['cad'] = bool(A and A.get('stage') == 'CAD_ONLY_READY' and A.get('pass') is True and sorted(e) == sorted(NAMES) and all(e.get(n) is True for n in NAMES))
    V = J(VJ); c['verify'] = bool(V and V.get('verdict') == 'W3_CAD_VERIFY_PASS' and V.get('case') == CASE and V.get('contractSHA256') == fsha(CJ))
    res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3CadVerdict.v1', 'case': CASE, 'checks': c, 'failed': [k for k, v in c.items() if not v],
           'verdict': 'W3_CAD_PASS' if all(c.values()) else 'W3_CAD_HOLD', 'readinessSHA256': RSHA, 'contractSHA256': fsha(CJ), 'binding': b}
    json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str); print('W3 CAD', CASE, res['verdict'], res['failed']); sys.exit(0)
CA = J(os.path.join(CAD, 'ARM.json')); CK = J(os.path.join(CDD, 'ARM_CALLS.json')); xd = os.path.join(AD, 'export')
b = B.bind(KC, CASE, CA, CK, A, K, xd, REPO); c['binding'] = b['pass']
IX = {x['file'][:-4]: x for x in (J(os.path.join(xd, 'RAW_INDEX.json')) or [])}; CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]])
def indep(radius, prefix):
    try:
        rd = lambda n: np.fromfile(os.path.join(xd, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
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
xreq = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline'] + \
       [f'parentRing{k}' for k in (1, 2, 3)] + [f'parentHole{k}' for k in (1, 2, 3)]
c['records'] = bool(A and all(r in IX and os.path.isfile(os.path.join(xd, r + '.f64')) for r in xreq) and os.path.isfile(os.path.join(xd, 'PARENT_PINS.json'))
                    and fsha(os.path.join(AD, 'ARM_ARRAYS.mat')) == A.get('arraysFileSHA256'))
bc = {}; areaInfo = {}
try:
    rd = lambda n: np.fromfile(os.path.join(xd, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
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
res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3MeshVerdict.v1', 'case': CASE, 'checks': c, 'bcNodes': bc, 'phaseAreas': areaInfo, 'failed': [k for k, v in c.items() if not v],
       'verdict': 'W3_MESH_PASS' if all(c.values()) else 'W3_MESH_HOLD', 'readinessSHA256': RSHA, 'contractSHA256': fsha(CJ), 'binding': b,
       'checksFalse': sorted(n for n in NM if ck.get(n) is not True), 'quality': {k: aq.get(k) for k in ('T3', 'minAngle_deg', 'maxNeighborRatio', 'estimatedDOF')},
       'legacyS12Diagnostics': {n: ck.get(n) for n in ('L01_legacyAuditorK9AsPredicted', 'L04_legacyClearanceTipGuideAsPredicted', 'L05_legacyClassificationAsFrozen', 'E01_designGatesPass')},
       'bitwise_informative': {'interfaceMatlab': (Ki.get('info') or {}).get('bitwise'), 'holesMatlab': (Kh.get('info') or {}).get('bitwise')}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('W3 MESH', CASE, res['verdict'], res['failed'])
