"""LP2-B2.1-WP2-R5A: PREREGISTERED acceptance of the v2d hole-boundary experiment (soft1 S11 fixture, Hgrad 1.10; read-only; JSON verdicts
only). Two arms, run in this order in separate clean MATLAB sessions; E4 may run only after E4CAD_PASS. Not run in R5A.
 --cad  E4CAD_PASS only if: identity (arm E4CAD, reviewed head, full readiness SHA-256, initialization, no exception, fixture STATE); accounting
        generateMesh method 0, regex 0, decsg 2, geometryFromEdges 2, solver 0; stage CAD_ONLY_READY; the exact preregistered E4CAD boolean set
        all true (ring 76 and hole 152 subdivision <= 1e-12 mm, parent holes exact, CAD exact, five faces, 76 ring and 152 distinct hole edges
        (456), other edges as v2c, +444 edges / vertices, face IDs as v2c, Hedge_ring 1.75, Hedge_hole 0.31 above the longest parent sub-arc);
        protected union unchanged
 --mesh E4_PASS only if EVERY criterion holds (anything missing, failed or inconsistent -> E4_HOLD; no retry, tuning, fallback or repair):
  identity     ARM arm = ARM_CALLS arm = 'E4'; reviewed head; full readiness SHA-256; initialization with its four checks; no exception; STATE pin
  controls     ARM.hgrad 1.10 and exterior controls.Hgrad 1.10; ARM.holeHedge_mm 0.31 and exterior summary holeHedge_mm 0.31, ringHedge_mm 1.75;
               exterior controls identical to the historical E3 record (no differing key); hface, seed spacing, CAD faces and face IDs as E3;
               hedge-edge counts lips / rim / rings as E3 and holes [152 152 152]; CAD edges and vertices E3 + 444
  accounting   exactly one profiler row EquationModel.generateMesh (M-function, 1 call), method count 1, regex total reconciled, decsg 1,
               geometryFromEdges 1, solver 0
  parents      exported parentRing1..3 and parentHole1..3 byte-identical to the protected R3A exports S11_soft1/stateRing1..3 and stateHole1..3;
               both Python verifiers confirm the STATE pin
  interface    12 ring quadrant keys equal to the parent (MATLAB and independent recomputation); I1-I5 true in MATLAB and Python; both overall
               interface verdicts; max component error <= 1e-12 mm in both
  holes        12 hole quadrant keys equal to the parent (MATLAB and independent recomputation at R = 6.35); H1-H5 true in MATLAB and Python; both
               overall hole verdicts; max component error <= 1e-12 mm in both (bitwise informative)
  checks64     join pass; check set = the 64 preregistered names exactly; checkNamesEqualReadiness; each of the 60 applicable names true; only the
               four informative names may be false
  audit11      each of the 11 audit hard checks true (including R_ringHoleConforming = rings 76 and holes 152), audit pass with an empty failed list;
               audit maxNeighborRatio <= 1.8, minAngle >= 20, T3 <= 40000
  records      ARM_ARRAYS.mat SHA-256 = the arm record; the 21 export arrays, RAW_INDEX.json, PARENT_PINS.json present; protected union unchanged
Comparator (informative): the historical E3 record (same fixture and Hgrad, 156-gon holes).
usage: python -P lp2b2v2d_e4_accept.py --cad  <repo> <armDir> <driverDir> <driverLog> <protected.json> <unionFiles> <unionPrefix> <reviewedHead> <out.json>
       python -P lp2b2v2d_e4_accept.py --mesh <repo> <armDir> <driverDir> <driverLog> <verify.json> <holeVerify.json> <audit.json> <protected.json>
                                              <unionFiles> <unionPrefix> <reviewedHead> <out.json>"""
import hashlib, json, os, sys
import numpy as np
MODE = sys.argv[1]; assert MODE in ('--cad', '--mesh')
if MODE == '--cad':
    REPO, AD, DD, LOG, PJ, UF, UP, HEAD, OUT = sys.argv[2:11]; VJ = HJ = AJ = None
else:
    REPO, AD, DD, LOG, VJ, HJ, AJ, PJ, UF, UP, HEAD, OUT = sys.argv[2:14]
J = lambda p: json.load(open(p, encoding='utf-8')) if p and os.path.isfile(p) else None; fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
RDP = os.path.join(REPO, 'matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json'); RD = J(RDP); RSHA = fsha(RDP)
REF = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); REFIDX = J(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'))
A = J(os.path.join(AD, 'ARM.json')); K = J(os.path.join(DD, 'ARM_CALLS.json')); PR = J(PJ)
raw = open(LOG, 'rb').read() if os.path.isfile(LOG) else b''; log = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', errors='replace')
rows = (K or {}).get('rows', []); rows = [rows] if isinstance(rows, dict) else rows; ini = (A or {}).get('initialization', {}); c = {}
ARM = 'E4CAD' if MODE == '--cad' else 'E4'
c['identity'] = bool(A and K and A.get('arm') == ARM and K.get('arm') == ARM and K.get('head') == HEAD and K.get('readinessSHA256') == RSHA and ini.get('pass') is True
                     and isinstance(ini.get('checks'), dict) and len(ini['checks']) == 4 and all(v is True for v in ini['checks'].values()) and K.get('exception') == '' and 'ARM_DRIVER_ERROR' not in log
                     and str(A.get('stateSHA256', '')).lower() == RD['fixture']['state']['sha256'].lower())
c['protected'] = bool(PR and PR.get('pass') is True and PR.get('unionFiles') == int(UF) and str(PR.get('unionManifestSHA256', '')).startswith(UP))
regexOK = bool(K and K.get('generateMeshRegexTotal') == sum(r['NumCalls'] for r in rows if 'generateMesh' in r['FunctionName']))
if MODE == '--cad':
    e = (A or {}).get('e4cad') or {}; NAMES = RD['e4']['e4cadBooleans']
    c['accounting'] = bool(K and (K.get('generateMeshMethodCalls'), K.get('generateMeshRegexTotal'), K.get('decsg'), K.get('geometryFromEdges'), K.get('solverFunctions'), K.get('physicalSolves')) == (0, 0, 2, 2, 0, 0) and regexOK)
    c['cad'] = bool(A and A.get('stage') == 'CAD_ONLY_READY' and A.get('pass') is True and sorted(e) == sorted(NAMES) and all(e.get(n) is True for n in NAMES))
    res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4CADVerdict.v1', 'checks': c, 'failed': [k for k, v in c.items() if not v], 'verdict': 'E4CAD_PASS' if all(c.values()) else 'E4CAD_HOLD',
           'readinessSHA256': RSHA, 'e4cad': e, 'holeSubArc_mm_informative': (A or {}).get('holeSubArc_mm')}
    json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str); print('E4CAD', res['verdict'], res['failed']); sys.exit(0)
V = J(VJ); HV = J(HJ); AU = J(AJ)
IFN = ['I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings']
HFN = ['H1_count152', 'H2_parentCoordinates', 'H3_noUncontrolledNodes', 'H4_voidSideOwnership', 'H5_equalCountsAllHoles']
APP = RD['e4']['applicable64']; INF = RD['e4']['informative64']; AUH = RD['e4']['auditHard']
E3 = J(os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c_e3', 'E3', 'ARM.json')) or {}
s4 = ((A or {}).get('exterior') or {}).get('summary') or {}; s3 = (E3.get('exterior') or {}).get('summary') or {}; c4 = s4.get('controls') or {}; c3 = s3.get('controls') or {}
diff = sorted(k for k in set(c4) | set(c3) if c4.get(k) != c3.get(k)); h4 = s4.get('hedgeEdges') or {}; h3 = s3.get('hedgeEdges') or {}
c['controls'] = bool(A and A.get('hgrad') == 1.1 and c4.get('Hgrad') == 1.1 and A.get('holeHedge_mm') == 0.31 and s4.get('holeHedge_mm') == 0.31 and s4.get('ringHedge_mm') == 1.75
                     and c4 and diff == [] and all(s4.get(k) == s3.get(k) for k in ('hface', 'seedSpacing_mm', 'cadFaces', 'faceIDs'))
                     and all(h4.get(k) == h3.get(k) for k in ('lipUpper', 'lipLower', 'rim', 'rings')) and h4.get('holes') == [152, 152, 152]
                     and isinstance(s4.get('cadEdges'), (int, float)) and s4.get('cadEdges') == s3.get('cadEdges', -1e9) + 444 and s4.get('cadVertices') == s3.get('cadVertices', -1e9) + 444)
mrows = [r for r in rows if r.get('FunctionName') == 'EquationModel.generateMesh']; mr = (K or {}).get('generateMeshMethodRows'); mr = [mr] if isinstance(mr, str) else mr
c['accounting'] = bool(K and (K.get('generateMeshMethodCalls'), K.get('decsg'), K.get('geometryFromEdges'), K.get('solverFunctions'), K.get('physicalSolves')) == (1, 1, 1, 0, 0) and regexOK
                       and len(mrows) == 1 and mrows[0].get('Type') == 'M-function' and mrows[0].get('NumCalls') == 1 and mr == ['EquationModel.generateMesh'])
xd = os.path.join(AD, 'export'); IX = {x['file'][:-4]: x for x in (J(os.path.join(xd, 'RAW_INDEX.json')) or [])}; rref = {x['file'][:-4]: x for x in REFIDX['S11_soft1']['files']}
same = lambda a, b: os.path.isfile(os.path.join(xd, a + '.f64')) and open(os.path.join(xd, a + '.f64'), 'rb').read() == open(os.path.join(REF, 'S11_soft1', b + '.f64'), 'rb').read() and IX.get(a, {}).get('shape') == rref[b]['shape']
c['parents'] = bool(all(same(f'parentRing{k}', f'stateRing{k}') and same(f'parentHole{k}', f'stateHole{k}') for k in (1, 2, 3))
                    and V and V.get('parentStatePinVerified') is True and HV and HV.get('parentStatePinVerified') is True)
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]])
def indep(radius, prefix):
    try:
        rd = lambda n: np.fromfile(os.path.join(xd, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
        X6 = rd('X6'); T6 = rd('T6').astype(int) - 1; n3 = int(T6[:, :3].max()) + 1; allEq = True
        for k in range(3):
            cc = CEN[k]; v = np.where(np.abs(np.linalg.norm(X6[:n3] - cc, axis=1) - radius) <= 1e-9)[0]; Xm = X6[v]; Pp = rd(f'{prefix}{k + 1}')
            am = np.mod(np.degrees(np.arctan2(Xm[:, 1] - cc[1], Xm[:, 0] - cc[0])), 360); ap = np.mod(np.degrees(np.arctan2(Pp[:, 1] - cc[1], Pp[:, 0] - cc[0])), 360)
            for q0 in (0, 90, 180, 270):
                Am = Xm[np.mod(am - q0 + 1e-9, 360) <= 90 + 2e-9]; Bp = Pp[np.mod(ap - q0 + 1e-9, 360) <= 90 + 2e-9]
                allEq &= len(Am) == len(Bp) and all(np.min(np.max(np.abs(Am - b), axis=1)) <= 1e-12 for b in Bp) and all(np.min(np.max(np.abs(Bp - a), axis=1)) <= 1e-12 for a in Am)
        return bool(allEq)
    except Exception:
        return False
def quad(Q, key):
    Q = [Q] if isinstance(Q, dict) else (Q or []); ks = sorted((q[key], q['quadrant_deg'][0]) for q in Q)
    return ks == sorted((r, a) for r in (1, 2, 3) for a in (0, 90, 180, 270)) and all(q['equal'] for q in Q)
errOK = lambda info: isinstance(info.get('maxComponentDiff_mm'), list) and len(info['maxComponentDiff_mm']) == 3 and all(x is not None and x <= 1e-12 for x in info['maxComponentDiff_mm'])
Ki = (A or {}).get('interface') or {}; mk = Ki.get('checks') or {}; pk = (V or {}).get('checks') or {}
c['interface'] = bool(quad((A or {}).get('quadrants'), 'ring') and indep(19.05, 'parentRing') and all(mk.get(n) is True for n in IFN) and all(pk.get(n) is True for n in IFN)
                      and Ki.get('pass') is True and (V or {}).get('pass') is True and Ki.get('phaseMapPass') is True and errOK(Ki.get('info') or {}) and errOK((V or {}).get('info') or {}))
Kh = (A or {}).get('holes') or {}; hk = Kh.get('checks') or {}; hp = (HV or {}).get('checks') or {}
c['holes'] = bool(quad((A or {}).get('holeQuadrants'), 'ring') and indep(6.35, 'parentHole') and all(hk.get(n) is True for n in HFN) and all(hp.get(n) is True for n in HFN)
                  and Kh.get('pass') is True and (HV or {}).get('pass') is True and errOK(Kh.get('info') or {}) and errOK((HV or {}).get('info') or {}))
ck = (A or {}).get('checks', {})
c['checks64'] = bool(A and A.get('joinPass') is True and len(APP) == 60 and len(INF) == 4 and set(ck) == set(APP) | set(INF) and len(ck) == 64 and A.get('checkNamesEqualReadiness') is True
                     and all(ck.get(n) is True for n in APP) and set((A.get('failedChecks') or [])) <= set(INF))
aq = ((AU or {}).get('info') or {}).get('quality', {})
c['audit11'] = bool(AU and len(AUH) == 11 and 'R_ringHoleConforming' in AUH and all(((AU.get('checks') or {}).get(n)) is True for n in AUH) and AU.get('pass') is True and AU.get('failed') == []
                    and aq.get('maxNeighborRatio', 9) <= 1.8 and aq.get('minAngle_deg', 0) >= 20 and aq.get('T3', 1e9) <= 40000)
xreq = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline'] + \
       [f'parentRing{k}' for k in (1, 2, 3)] + [f'parentHole{k}' for k in (1, 2, 3)]
c['records'] = bool(A and all(r in IX and os.path.isfile(os.path.join(xd, r + '.f64')) for r in xreq) and os.path.isfile(os.path.join(xd, 'PARENT_PINS.json'))
                    and os.path.isfile(os.path.join(AD, 'ARM_ARRAYS.mat')) and fsha(os.path.join(AD, 'ARM_ARRAYS.mat')) == A.get('arraysFileSHA256'))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4Verdict.v1', 'checks': c, 'failed': [k for k, v in c.items() if not v], 'verdict': 'E4_PASS' if all(c.values()) else 'E4_HOLD',
       'readinessSHA256': RSHA, 'controlsDifferingFromE3': diff, 'informativeS12Specific': {n: ck.get(n) for n in INF}, 'applicableFalse': sorted(n for n in APP if ck.get(n) is not True),
       'quality': {k: aq.get(k) for k in ('T3', 'minAngle_deg', 'maxNeighborRatio', 'estimatedDOF')},
       'bitwise_informative': {'interfaceMatlab': (Ki.get('info') or {}).get('bitwise'), 'interfacePython': ((V or {}).get('info') or {}).get('bitwise'),
                               'holesMatlab': (Kh.get('info') or {}).get('bitwise'), 'holesPython': ((HV or {}).get('info') or {}).get('bitwise')},
       'comparatorE3_informative': {'T3': E3.get('T3'), 'maxNeighborRatio': (E3.get('independent') or {}).get('maxNeighborRatio'), 'holeNodes': [156, 156, 156]}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('E4', res['verdict'], res['failed'])
