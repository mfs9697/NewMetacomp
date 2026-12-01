"""LP2-B2.1-WP2-R3B: verdict / classification of ONE arm of the non-S12 interface experiment LP2B2-V2C-E (read-only; JSON verdicts only,
never process exit codes). PREREGISTERED in the v2c experiment readiness record; not run in R3B.
 E0  E0_PASS only if ARM.json pass with every e0 criterion true, no exception, generateMesh method calls == 0, records complete, protected
     unchanged; otherwise E0_HOLD (design HOLD; no E1).
 E1  (requires E0_PASS)
     REPRODUCED      exactly one generateMesh method call, no exception, join pass, arrays and export complete, rings 2 and 3 equal to the parent
                     in all four quadrants, ring 1 equal to the parent on the quadrants [90,180] and [180,270], ring 1 different on at least one
                     narrow-gap quadrant [270,360] / [0,90], AND I1 or I2 failed in BOTH the MATLAB check and the independent Python verifier,
                     protected unchanged
     NOT_REPRODUCED  same completeness, every quadrant of every ring equal to the parent, and I1 and I2 pass in both implementations
     UNRELATED       anything else (exception, count != 1, no mesh or join HOLD, a change outside the narrow-gap quadrants of ring 1, phase-map
                     failure, disagreement between the implementations, missing record, protected change) -> HOLD
     Only REPRODUCED permits E2 (under a future release). REPRODUCED supports the correlation and the fixture relevance, not a unique internal
     mechanism of the mesher.
 E2  (requires E0_PASS and E1 REPRODUCED) E2_PASS only if: one generateMesh method call, no exception, join pass, the 60 applicable of the 64
     checks pass and the 64 names equal the readiness, MATLAB I1-I5 pass, Python I1-I5 pass, the independent audit passes every hard check,
     zero solver calls, records complete, protected unchanged. The four S12-specific checks (L01, L04, L05, E01) are reported, not judged.
     Bitwise interface reproduction is reported separately (not a criterion; investigator decision: I2 hard = 1e-12 mm). Otherwise E2_HOLD.
usage: python -I lp2b2v2c_experiment_accept.py <arm> <armDir> <driverDir> <driverLog> <verify.json|-> <audit.json|-> <protected.json>
       <unionFiles> <unionPrefix> <out.json> [--previous E0.json [E1.json]]"""
import hashlib, json, os, sys
arm, AD, DD, LOG, VJ, AJ, PJ, UF, UP, OUT = sys.argv[1:11]; prev = sys.argv[12:] if len(sys.argv) > 11 and sys.argv[11] == '--previous' else []
J = lambda p: json.load(open(p, encoding='utf-8')) if p != '-' and os.path.isfile(p) else None
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
A = J(os.path.join(AD, 'ARM.json')); K = J(os.path.join(DD, 'ARM_CALLS.json')); V = J(VJ); AU = J(AJ); PR = J(PJ)
raw = open(LOG, 'rb').read() if os.path.isfile(LOG) else b''; log = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', errors='replace')
noExc = bool(K and K.get('exception') == '' and 'ARM_DRIVER_ERROR' not in log)
prot = bool(PR and PR.get('pass') is True and PR.get('unionFiles') == int(UF) and str(PR.get('unionManifestSHA256', '')).startswith(UP))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentVerdict.v1', 'arm': arm, 'noException': noExc, 'protectedUnchanged': prot,
       'generateMeshMethodCalls': K and K.get('generateMeshMethodCalls'), 'solverCalls': K and K.get('solverFunctions')}
prevs = [J(p) for p in prev]
if arm == 'E0':
    e0 = (A or {}).get('e0', {}); res['e0'] = e0
    ok = bool(A and A.get('pass') is True and e0 and all(v is True for v in e0.values()) and noExc and K.get('generateMeshMethodCalls') == 0 and prot)
    res['verdict'] = 'E0_PASS' if ok else 'E0_HOLD'
else:
    req = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline',
           'parentRing1', 'parentRing2', 'parentRing3']
    xd = os.path.join(AD, 'export'); IX = J(os.path.join(xd, 'RAW_INDEX.json')); files = {x['file'] for x in (IX or [])}
    recs = bool(A and IX and all(r + '.f64' in files and os.path.isfile(os.path.join(xd, r + '.f64')) for r in req) and os.path.isfile(os.path.join(xd, 'PARENT_PINS.json'))
                and os.path.isfile(os.path.join(AD, 'ARM_ARRAYS.mat')) and fsha(os.path.join(AD, 'ARM_ARRAYS.mat')) == A.get('arraysFileSHA256'))
    one = bool(K and K.get('generateMeshMethodCalls') == 1 and K.get('solverFunctions') == 0)
    joinOK = bool(A and A.get('joinPass') is True)
    Ki = (A or {}).get('interface', {}); mFail = set(Ki.get('failed', []) or []); pFail = set((V or {}).get('failed', []) or [])
    res.update({'recordsComplete': recs, 'oneGeneration': one, 'joinPass': joinOK, 'matlabInterfaceFailed': sorted(mFail), 'pythonInterfaceFailed': sorted(pFail),
                'pythonParentPinVerified': (V or {}).get('parentStatePinVerified')})
    Q = (A or {}).get('quadrants', [])
    if isinstance(Q, dict):
        Q = [Q]
    eq = lambda ring, q0: any(x['ring'] == ring and x['quadrant_deg'][0] == q0 and x['equal'] for x in Q)
    have = len(Q) == 12
    if arm == 'E1':
        base = noExc and one and joinOK and recs and prot and have and bool(V) and V.get('parentStatePinVerified') is True
        rings23 = all(eq(r, q) for r in (2, 3) for q in (0, 90, 180, 270)); tipSide = eq(1, 90) and eq(1, 180); gapChanged = not (eq(1, 270) and eq(1, 0))
        i12m = bool(mFail & {'I1_count76', 'I2_parentCoordinates'}); i12p = bool(pFail & {'I1_count76', 'I2_parentCoordinates'})
        allEq = all(x['equal'] for x in Q) if have else False
        res['signature'] = {'rings23EqualParent': rings23, 'ring1TipSideQuadrantsEqual': tipSide, 'ring1NarrowGapQuadrantChanged': gapChanged,
                            'I1orI2FailedMatlab': i12m, 'I1orI2FailedPython': i12p, 'allQuadrantsEqual': allEq, 'prerequisiteE0': bool(prevs and prevs[0] and prevs[0].get('verdict') == 'E0_PASS')}
        if base and res['signature']['prerequisiteE0'] and rings23 and tipSide and gapChanged and i12m and i12p:
            res['verdict'] = 'REPRODUCED'
        elif base and res['signature']['prerequisiteE0'] and allEq and not i12m and not i12p:
            res['verdict'] = 'NOT_REPRODUCED'
        else:
            res['verdict'] = 'UNRELATED'
        res['permitsE2'] = res['verdict'] == 'REPRODUCED'
    else:
        preOK = len(prevs) >= 2 and prevs[0] and prevs[0].get('verdict') == 'E0_PASS' and prevs[1] and prevs[1].get('verdict') == 'REPRODUCED'
        crit = {'prerequisites': bool(preOK), 'noException': noExc, 'oneGeneration': one, 'joinPass': joinOK,
                'applicable60Pass': bool(A and A.get('checkNamesEqualReadiness') is True and not A.get('applicable64Failed') and len(A.get('applicable64', [])) == 60),
                'matlabI1toI5': bool(Ki.get('pass') is True), 'pythonI1toI5': bool(V and V.get('pass') is True),
                'independentAuditHard': bool(AU and AU.get('pass') is True and AU.get('failed') == []), 'recordsComplete': recs, 'protectedUnchanged': prot}
        res['criteria'] = crit; res['informativeS12Specific'] = dict(zip((A or {}).get('informative64', []), (A or {}).get('informative64Values', [])))
        res['bitwiseInterface_informative'] = {'matlab': (Ki.get('info') or {}).get('bitwise'), 'python': ((V or {}).get('info') or {}).get('bitwise')}
        res['verdict'] = 'E2_PASS' if all(crit.values()) else 'E2_HOLD'; res['failed'] = [k for k, v in crit.items() if not v]
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('EXPERIMENT', arm, res['verdict'])
