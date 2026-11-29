"""LP2-B2.1-WP2-R4A: PREREGISTERED acceptance of the single E3 arm (v2c engine, Hgrad 1.10, soft1 S11 fixture) of LP2B2-V2C-E (read-only;
JSON verdicts only). E3_PASS only if EVERY criterion holds; anything else is E3_HOLD (no retry, tuning or fallback). Not run in R4A.
 identity  ARM.json arm = ARM_CALLS arm = 'E3'; ARM_CALLS head = reviewed head; ARM_CALLS readinessSHA256 = FULL SHA-256 of the E3 readiness file;
           initialization pass with its four checks; no exception; ARM.stateSHA256 = the pinned fixture STATE
 hgrad     ARM.hgrad = 1.10 AND the exterior record summary.controls.Hgrad = 1.10 (the parameter actually used)
 accounting  generateMesh METHOD calls 1, decsg 1, geometryFromEdges 1, solver functions 0, regex total reconciled with the profiler rows
 parents   exported parentRing1..3 byte-identical to the protected R3A exports interface_audit_v2c/S11_soft1/stateRing1..3; Python pin verified
 interface 12 distinct quadrant keys all equal to the parent (recomputed independently here from the raw export); the five I booleans true in
           BOTH MATLAB and Python
 checks    join pass; each of the 60 preregistered applicable names explicitly true (includes Q03 min angle >= 20, Q04 neighbour ratio <= 1.8,
           Q09 q annuli in the core, Q11 T3 <= 40000, the 16 protected-block checks B_* and B_nearTipStations57); only the four informative
           names may be false
 audit     each of the 11 hard audit checks explicitly true; audit quality maxNeighborRatio <= 1.8, minAngle >= 20, T3 <= 40000
 records   ARM_ARRAYS.mat SHA-256 = the arm record; the 18 export arrays, RAW_INDEX.json, PARENT_PINS.json present; protected union unchanged
Comparator (informative): the historical E2 record (same fixture, Hgrad 1.12).
usage: python -P lp2b2v2c_e3_accept.py <repo> <armDir> <driverDir> <driverLog> <verify.json> <audit.json> <protected.json> <unionFiles> <unionPrefix>
       <reviewedHead> <out.json>"""
import hashlib, json, os, sys
import numpy as np
REPO, AD, DD, LOG, VJ, AJ, PJ, UF, UP, HEAD, OUT = sys.argv[1:12]
J = lambda p: json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else None; fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
RDP = os.path.join(REPO, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_E3_READINESS.json'); RD = J(RDP); RSHA = fsha(RDP)
REF = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); REFIDX = J(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'))
A = J(os.path.join(AD, 'ARM.json')); K = J(os.path.join(DD, 'ARM_CALLS.json')); V = J(VJ); AU = J(AJ); PR = J(PJ)
raw = open(LOG, 'rb').read() if os.path.isfile(LOG) else b''; log = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', errors='replace')
IFN = ['I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings']; APP = RD['e2']['applicable64']; INF = RD['e2']['informative64']; AUH = RD['e2']['auditHard']
rows = (K or {}).get('rows', []); rows = [rows] if isinstance(rows, dict) else rows; ini = (A or {}).get('initialization', {}); c = {}
c['identity'] = bool(A and K and A.get('arm') == 'E3' and K.get('arm') == 'E3' and K.get('head') == HEAD and K.get('readinessSHA256') == RSHA and ini.get('pass') is True
                     and isinstance(ini.get('checks'), dict) and len(ini['checks']) == 4 and all(v is True for v in ini['checks'].values()) and K.get('exception') == '' and 'ARM_DRIVER_ERROR' not in log
                     and str(A.get('stateSHA256', '')).lower() == RD['fixture']['state']['sha256'].lower())
c['hgrad110'] = bool(A and A.get('hgrad') == 1.1 and ((A.get('exterior') or {}).get('summary') or {}).get('controls', {}).get('Hgrad') == 1.1)
c['accounting'] = bool(K and (K.get('generateMeshMethodCalls'), K.get('decsg'), K.get('geometryFromEdges'), K.get('solverFunctions'), K.get('physicalSolves')) == (1, 1, 1, 0, 0)
                       and K.get('generateMeshRegexTotal') == sum(r['NumCalls'] for r in rows if 'generateMesh' in r['FunctionName']))
xd = os.path.join(AD, 'export'); IX = {x['file'][:-4]: x for x in (J(os.path.join(xd, 'RAW_INDEX.json')) or [])}; rref = {x['file'][:-4]: x for x in REFIDX['S11_soft1']['files']}
okP = all(os.path.isfile(os.path.join(xd, f'parentRing{k}.f64')) and open(os.path.join(xd, f'parentRing{k}.f64'), 'rb').read() == open(os.path.join(REF, 'S11_soft1', f'stateRing{k}.f64'), 'rb').read()
          and IX.get(f'parentRing{k}', {}).get('shape') == rref[f'stateRing{k}']['shape'] for k in (1, 2, 3))
c['parents'] = bool(okP and V and V.get('parentStatePinVerified') is True)
Q = (A or {}).get('quadrants', []); Q = [Q] if isinstance(Q, dict) else Q; keys = sorted((q['ring'], q['quadrant_deg'][0]) for q in Q)
indepOK = False
try:
    rd = lambda n: np.fromfile(os.path.join(xd, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
    X6 = rd('X6'); T6 = rd('T6').astype(int) - 1; n3 = int(T6[:, :3].max()) + 1; CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); allEq = True
    for k in range(3):
        cc = CEN[k]; v = np.where(np.abs(np.linalg.norm(X6[:n3] - cc, axis=1) - 19.05) <= 1e-9)[0]; Xm = X6[v]; Pp = rd(f'parentRing{k + 1}')
        am = np.mod(np.degrees(np.arctan2(Xm[:, 1] - cc[1], Xm[:, 0] - cc[0])), 360); ap = np.mod(np.degrees(np.arctan2(Pp[:, 1] - cc[1], Pp[:, 0] - cc[0])), 360)
        for q0 in (0, 90, 180, 270):
            Am = Xm[np.mod(am - q0 + 1e-9, 360) <= 90 + 2e-9]; Bp = Pp[np.mod(ap - q0 + 1e-9, 360) <= 90 + 2e-9]
            allEq &= len(Am) == len(Bp) and all(np.min(np.max(np.abs(Am - b), axis=1)) <= 1e-12 for b in Bp) and all(np.min(np.max(np.abs(Bp - a), axis=1)) <= 1e-12 for a in Am)
    indepOK = bool(allEq)
except Exception:
    indepOK = False
mk = ((A or {}).get('interface') or {}).get('checks', {}); pk = (V or {}).get('checks', {})
c['interface'] = bool(keys == sorted((r, a) for r in (1, 2, 3) for a in (0, 90, 180, 270)) and all(q['equal'] for q in Q) and indepOK and all(mk.get(n) is True for n in IFN) and all(pk.get(n) is True for n in IFN))
ck = (A or {}).get('checks', {})
c['checks60'] = bool(A and A.get('joinPass') is True and len(APP) == 60 and all(ck.get(n) is True for n in APP) and set((A.get('failedChecks') or [])) <= set(INF))
aq = ((AU or {}).get('info') or {}).get('quality', {})
c['audit11'] = bool(AU and len(AUH) == 11 and all(((AU.get('checks') or {}).get(n)) is True for n in AUH) and aq.get('maxNeighborRatio', 9) <= 1.8 and aq.get('minAngle_deg', 0) >= 20 and aq.get('T3', 1e9) <= 40000)
xreq = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline', 'parentRing1', 'parentRing2', 'parentRing3']
c['records'] = bool(A and all(r in IX and os.path.isfile(os.path.join(xd, r + '.f64')) for r in xreq) and os.path.isfile(os.path.join(xd, 'PARENT_PINS.json'))
                    and os.path.isfile(os.path.join(AD, 'ARM_ARRAYS.mat')) and fsha(os.path.join(AD, 'ARM_ARRAYS.mat')) == A.get('arraysFileSHA256'))
c['protected'] = bool(PR and PR.get('pass') is True and PR.get('unionFiles') == int(UF) and str(PR.get('unionManifestSHA256', '')).startswith(UP))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentE3Verdict.v1', 'checks': c, 'failed': [k for k, v in c.items() if not v], 'verdict': 'E3_PASS' if all(c.values()) else 'E3_HOLD',
       'readinessSHA256': RSHA, 'informativeS12Specific': {n: ck.get(n) for n in INF}, 'applicableFalse': sorted(n for n in APP if ck.get(n) is not True),
       'quality': {k: aq.get(k) for k in ('T3', 'minAngle_deg', 'maxNeighborRatio', 'estimatedDOF')}, 'bitwiseInterface_informative': ((V or {}).get('info') or {}).get('bitwise')}
E2 = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c', 'E2', 'ARM.json')
if os.path.isfile(E2):
    e2 = J(E2); res['comparatorE2_informative'] = {'T3': e2.get('T3'), 'maxNeighborRatio': (e2.get('independent') or {}).get('maxNeighborRatio'), 'joinStage': e2.get('stage')}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('E3', res['verdict'], res['failed'])
