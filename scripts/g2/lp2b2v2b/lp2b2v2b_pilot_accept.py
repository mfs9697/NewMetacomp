"""LP2-B2.1-WP2-R2 per-candidate ACCEPTANCE record (read-only; JSON verdicts inspected explicitly, never process exit codes).
A candidate passes only if ALL hold (release section 4, accounting fixed in the execution manifest before the first S12 geometry):
 1 initialization: ATTEMPT.initialization.pass and its four checks true
 2 geometry: ATTEMPT.joinPass true, stage KINKED_PROTECTED_MESH_JOIN_PASS, design equal to the preregistration, ATTEMPT_CAD.mat present
 3 exactly one mesh generation: PROFILE_DETAIL.generateMeshMethodCalls == 1 (+pde/@EquationModel/generateMesh.m method row), PILOT_CALLS
   g2_lp2b2v2_join == 1 and g2_lp2b2v2_exterior_mesh == 1; the template's aggregate regex count PILOT_CALLS.calls.generateMesh must equal
   PROFILE_DETAIL.generateMeshRegexTotal (it also counts nested/local/helper rows such as getValidLocalSizes and generateMeshFacettedAnalytic)
 4 MATLAB: checksPassed == checksTotal == 64, checkNamesEqualPreregistration, ATTEMPT.pass true, no failed checks
 5 independent Python audit: JSON pass true, failed == [] (every hard check)
 6 records: ATTEMPT.json, ATTEMPT_ARRAYS.mat and ATTEMPT_CAD.mat (SHA-256 equal to the attempt record), PILOT_CALLS.json, PROFILE_DETAIL.json,
   export with the 15 required arrays and RAW_INDEX.json, driver log; no driver exception
 7 zero physical-solver calls (PILOT_CALLS.physicalSolves, solverFunctions, profiler rows)
 8 protected records unchanged (the protected check given passes and its union equals the pre-execution union)
usage: python -I lp2b2v2b_pilot_accept.py <execRepo> <caseId> <audit.json> <protected.json> <driverLog> <out.json> [--previous prevAcceptance.json]"""
import hashlib, json, os, sys
R, CID, AUD, PRO, LOG, OUT = sys.argv[1:7]; PREV = sys.argv[8] if len(sys.argv) > 8 and sys.argv[7] == '--previous' else None
U1127 = '2c039bb3a33c'
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
o = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'pilot_v2b'); ad = os.path.join(o, CID); dd = os.path.join(o, CID + '_driver'); xd = os.path.join(o, CID + '_export')
J = lambda p: json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else None
A = J(os.path.join(ad, 'ATTEMPT.json')); K = J(os.path.join(dd, 'PILOT_CALLS.json')); Q = J(os.path.join(dd, 'PROFILE_DETAIL.json'))
AU = J(AUD); PR = J(PRO); IX = J(os.path.join(xd, 'RAW_INDEX.json'))
log = open(LOG, 'rb').read().decode('utf-16' if open(LOG, 'rb').read(2) in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', errors='replace') if os.path.isfile(LOG) else ''
req = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'qActiveT6Rows', 'crackPolyline', 'nodalQ', 'owner', 'coreLast', 'seedStationsUL', 'refBlockX3', 'refBlockT3', 'refPolyline']
g = lambda d, *k: (lambda x: x)(__import__('functools').reduce(lambda a, b: a.get(b) if isinstance(a, dict) else None, k, d))
c = {}
ini = g(A, 'initialization') or {}
c['1_initialization'] = bool(ini.get('pass') is True and all(v is True for v in (ini.get('checks') or {'x': False}).values()))
c['2_geometry'] = bool(A and A.get('joinPass') is True and A.get('stage') == 'KINKED_PROTECTED_MESH_JOIN_PASS' and A.get('designEqualsPreregistration') is True and os.path.isfile(os.path.join(ad, 'ATTEMPT_CAD.mat')))
calls = g(K, 'calls') or {}
c['3_exactlyOneMeshGeneration'] = bool(Q and Q.get('generateMeshMethodCalls') == 1 and calls.get('g2_lp2b2v2_join') == 1 and calls.get('g2_lp2b2v2_exterior_mesh') == 1
                                      and calls.get('generateMesh') == Q.get('generateMeshRegexTotal'))
c['4_matlab64'] = bool(A and A.get('checksPassed') == 64 and A.get('checksTotal') == 64 and A.get('checkNamesEqualPreregistration') is True and A.get('pass') is True and not A.get('failedChecks'))
c['5_independentAudit'] = bool(AU and AU.get('pass') is True and AU.get('failed') == [] and AU.get('caseId') == CID)
recs = {'ATTEMPT.json': A is not None, 'ATTEMPT_ARRAYS.mat': bool(A and os.path.isfile(os.path.join(ad, 'ATTEMPT_ARRAYS.mat')) and fsha(os.path.join(ad, 'ATTEMPT_ARRAYS.mat')) == A.get('arraysFileSHA256')),
        'ATTEMPT_CAD.mat': bool(A and os.path.isfile(os.path.join(ad, 'ATTEMPT_CAD.mat')) and fsha(os.path.join(ad, 'ATTEMPT_CAD.mat')) == A.get('cadFileSHA256')),
        'PILOT_CALLS.json': K is not None, 'PROFILE_DETAIL.json': Q is not None, 'RAW_INDEX.json': IX is not None,
        'exportArrays': bool(IX and all(any(x['file'] == r + '.f64' for x in IX) and os.path.isfile(os.path.join(xd, r + '.f64')) for r in req)),
        'driverLog': bool(log), 'noDriverException': bool(K and K.get('exception') == '' and 'PILOT_DRIVER_ERROR' not in log and 'PROFILE_DETAIL_ERROR' not in log)}
c['6_records'] = all(recs.values())
solverRows = [r for r in (g(Q, 'rows') or []) if any(s in r['FunctionName'] for s in ('sif', 'elasticity', 'admit_state'))]
c['7_zeroSolver'] = bool(K and K.get('physicalSolves') == 0 and calls.get('solverFunctions') == 0 and A and A.get('physicalSolves') == 0 and not any(r['NumCalls'] for r in solverRows))
c['8_protectedUnchanged'] = bool(PR and PR.get('pass') is True and PR.get('unionManifestSHA256', '').startswith(U1127) and PR.get('unionFiles') == 1127)
prevOK = True
if PREV:
    P = J(PREV); prevOK = bool(P and P.get('pass') is True)
res = {'schema': 'NewMetacomp.G2.LP2B2_1.PilotAcceptance.v2b', 'caseId': CID, 'checks': c, 'records': recs, 'previousAccepted': prevOK if PREV else None,
       'meshGenerationsThisCandidate': g(Q, 'generateMeshMethodCalls'), 'auditFailed': g(AU, 'failed'), 'matlabFailedChecks': g(A, 'failedChecks'),
       'stage': g(A, 'stage'), 'exception': g(K, 'exception'), 'inputs': {k: (fsha(v) if os.path.isfile(v) else None) for k, v in
       (('ATTEMPT.json', os.path.join(ad, 'ATTEMPT.json')), ('PILOT_CALLS.json', os.path.join(dd, 'PILOT_CALLS.json')), ('PROFILE_DETAIL.json', os.path.join(dd, 'PROFILE_DETAIL.json')),
        ('audit', AUD), ('protected', PRO))}}
res['pass'] = all(c.values()) and prevOK; res['failed'] = [k for k, v in c.items() if not v]
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print('ACCEPT', CID, 'PASS' if res['pass'] else 'HOLD', res['failed'], 'meshes', res['meshGenerationsThisCandidate'])
