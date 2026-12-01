"""LP2-B2.1-WP2-R3C SUPPLEMENTARY read-only verification of ONE arm of LP2B2-V2C-E (review 6102953223). The pinned classifier
lp2b2v2c_experiment_accept.py stays unchanged and is REQUIRED; this record adds the execution safeguards. JSON verdicts only. Frozen before E0.
(a) identity / accounting, every arm: ARM.json arm and ARM_CALLS arm = the arm; ARM_CALLS head = the reviewed head; ARM_CALLS readinessSHA256 = the
    FULL SHA-256 of the readiness file recomputed from the clone; ARM.initialization pass with its four checks true; no exception; ARM.stateSHA256
    = the pinned fixture STATE; profiler rows: generateMesh METHOD calls E0 0 / E1 1 / E2 1, decsg E0 2 / E1 1 / E2 1, geometryFromEdges E0 2 /
    E1 1 / E2 1, solver functions 0 (all arms); regex total = sum of the generateMesh rows (reconciled)
(b) parents (E1, E2): exported parentRing1..3.f64 BYTE-IDENTICAL to the protected R3A exports interface_audit_v2c/S11_soft1/stateRing1..3.f64
    (same shapes); Python parent STATE pin verified
(c) interface agreement (E1, E2): exactly 12 distinct quadrant keys {1,2,3} x {0,90,180,270}; the five interface booleans present in BOTH
    implementations; MATLAB and Python failure sets EXACTLY equal; the quadrant equalities recomputed independently here from the raw export
    (same closed-quadrant rule, <= 1e-12 mm both ways) equal the MATLAB ones
(d) E1: REPRODUCED requires the pinned verdict REPRODUCED AND the phase map passed AND every applicable MATLAB check true EXCEPT failures in the
    frozen set of traced interface consequences, each satisfying its trace rule:
      A06_chords76            chords per interface = [n, 76, 76], n != 76
      A04_phaseAuditProtectedCollar / C_P0_copy3p3   every failing case lists only {interfaceIdsOneToOne, chordsConforming, jumpEdgeCount};
                              map, legacy verifier, legacy negatives (and owner oracle when present) true
      C_P5_ownerMap           the phase map passes (A05 true) and ring 1 has n != 76 chords
      L02_legacyPhase15AsPredicted  no ring vertex within 15 mm of the tip, L03 (copy = inherited) true, ring-1 chords n != 76, 15 mm map true
    AND every independent audit hard check true EXCEPT R_ringHoleConforming when ring nodes = [n != 76, 76, 76], hole nodes [152]*3, 0 straddling.
    NOT_REPRODUCED requires the pinned verdict NOT_REPRODUCED AND all 60 applicable checks, all 11 audit hard checks and I1-I5 in both true.
    Anything else -> UNRELATED (HOLD)
(e) E2: E2_PASS requires the pinned verdict E2_PASS AND each of the 60 preregistered applicable names explicitly true AND the five I checks true
    in both implementations AND the 11 named audit hard checks explicitly true AND (b) AND every failed MATLAB check among the four informative
usage: python -P lp2b2v2c_experiment_supplement.py <arm> <repo> <armDir> <driverDir> <driverLog> <pinnedVerdict.json> <verify.json|-> <audit.json|->
       <reviewedHead> <out.json> [--previous supE0.json [supE1.json]]"""
import hashlib, json, os, sys
import numpy as np
arm, REPO, AD, DD, LOG, PV, VJ, AJ, HEAD, OUT = sys.argv[1:11]; prev = sys.argv[12:] if len(sys.argv) > 11 and sys.argv[11] == '--previous' else []
J = lambda p: json.load(open(p, encoding='utf-8')) if p != '-' and os.path.isfile(p) else None
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
RD_PATH = os.path.join(REPO, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json'); RD = J(RD_PATH); RSHA = fsha(RD_PATH)
REF = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); REFIDX = J(os.path.join(REF, 'INTERFACE_EXPORT_INDEX.json'))
A = J(os.path.join(AD, 'ARM.json')); K = J(os.path.join(DD, 'ARM_CALLS.json')); P = J(PV); V = J(VJ); AU = J(AJ)
raw = open(LOG, 'rb').read() if os.path.isfile(LOG) else b''; log = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8', errors='replace')
IFN = ['I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings']
AUH = RD['e2']['auditHard']; APP = RD['e2']['applicable64']; INF = RD['e2']['informative64']
c = {}; why = {}
# (a)
exp = {'E0': (0, 2, 2), 'E1': (1, 1, 1), 'E2': (1, 1, 1)}[arm]
ini = (A or {}).get('initialization', {})
rows = (K or {}).get('rows', []); rows = [rows] if isinstance(rows, dict) else rows
c['a_armIdentity'] = bool(A and K and A.get('arm') == arm and K.get('arm') == arm)
c['a_reviewedHead'] = bool(K and K.get('head') == HEAD)
c['a_fullReadinessSHA'] = bool(K and K.get('readinessSHA256') == RSHA)
c['a_initialization'] = bool(ini.get('pass') is True and isinstance(ini.get('checks'), dict) and len(ini['checks']) == 4 and all(v is True for v in ini['checks'].values()))
c['a_noException'] = bool(K and K.get('exception') == '' and 'ARM_DRIVER_ERROR' not in log and (A or {}).get('stage') != 'EXCEPTION')
c['a_fixtureState'] = bool(A and str(A.get('stateSHA256', '')).lower() == RD['fixture']['state']['sha256'].lower())
c['a_profiler'] = bool(K and (K.get('generateMeshMethodCalls'), K.get('decsg'), K.get('geometryFromEdges')) == exp and K.get('solverFunctions') == 0 and K.get('physicalSolves') == 0
                       and K.get('generateMeshRegexTotal') == sum(r['NumCalls'] for r in rows if 'generateMesh' in r['FunctionName']))
why['profiler'] = {'expected(method,decsg,geometryFromEdges)': exp, 'observed': K and (K.get('generateMeshMethodCalls'), K.get('decsg'), K.get('geometryFromEdges')), 'solver': K and K.get('solverFunctions')}
res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentSupplement.v1', 'arm': arm, 'readinessSHA256': RSHA, 'pinnedVerdict': (P or {}).get('verdict')}
if arm == 'E0':
    v2c = (A or {}).get('v2c', {}); RS = v2c.get('ringSubdivision', {}); sm = v2c.get('summary', {}); e0 = (A or {}).get('e0', {})
    c['E0_pinnedPass'] = (P or {}).get('verdict') == 'E0_PASS'
    c['E0_allE0Flags'] = bool(e0) and all(v is True for v in e0.values())
    c['E0_subdivisionChecks'] = bool(RS.get('pass') is True and isinstance(RS.get('checks'), dict) and len(RS['checks']) == 11 and all(v is True for v in RS['checks'].values())
                                     and RS.get('subArcs') == [76, 76, 76] and max(RS.get('breakpointMismatch_mm', [1])) <= 1e-12)
    c['E0_exactCounts'] = bool(sm.get('hedgeEdges', {}).get('rings') == [76, 76, 76] and sm.get('ringHedge_mm') == 1.75 and sm.get('cadFaces') == 5
                               and sm.get('cadEdges', 0) - (A or {}).get('v2Reference', {}).get('summary', {}).get('cadEdges', -9) == 216)
    c['E0_cadPartitionExact'] = bool(v2c.get('cad', {}).get('pass') is True and (A or {}).get('v2Reference', {}).get('cad', {}).get('pass') is True)
    c['E0_subdivideCalledOnce'] = sum(r['NumCalls'] for r in rows if r['FunctionName'].endswith('ring_subdivide_v2')) == 1
    res['verdict'] = 'E0_PASS' if all(c.values()) else 'E0_HOLD'
else:
    xd = os.path.join(AD, 'export'); IX = {x['file'][:-4]: x for x in (J(os.path.join(xd, 'RAW_INDEX.json')) or [])}
    rref = {x['file'][:-4]: x for x in REFIDX['S11_soft1']['files']}
    okB = True
    for k in (1, 2, 3):
        a_ = os.path.join(xd, f'parentRing{k}.f64'); b_ = os.path.join(REF, 'S11_soft1', f'stateRing{k}.f64')
        okB &= os.path.isfile(a_) and open(a_, 'rb').read() == open(b_, 'rb').read() and IX.get(f'parentRing{k}', {}).get('shape') == rref[f'stateRing{k}']['shape']
    c['b_parentBytesEqualProtectedR3A'] = bool(okB); c['b_pythonParentPin'] = bool(V and V.get('parentStatePinVerified') is True)
    Q = (A or {}).get('quadrants', []); Q = [Q] if isinstance(Q, dict) else Q
    keys = [(q['ring'], q['quadrant_deg'][0]) for q in Q]
    c['c_twelveDistinctQuadrants'] = sorted(keys) == sorted((r, a) for r in (1, 2, 3) for a in (0, 90, 180, 270)) and len(set(keys)) == 12
    Ki = (A or {}).get('interface', {}); mk = Ki.get('checks', {}); pk = (V or {}).get('checks', {})
    c['c_fiveBooleansBoth'] = all(isinstance(mk.get(n), bool) for n in IFN) and all(isinstance(pk.get(n), bool) for n in IFN)
    mf = sorted(n for n in IFN if mk.get(n) is False); pf = sorted(n for n in IFN if pk.get(n) is False)
    c['c_failureSetsEqual'] = mf == pf and sorted(Ki.get('failed', []) or []) == mf and sorted((V or {}).get('failed', []) or []) == pf
    # independent quadrant recomputation from the raw export
    try:
        rd = lambda n: np.fromfile(os.path.join(xd, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
        X6 = rd('X6'); T6 = rd('T6').astype(int) - 1; n3 = int(T6[:, :3].max()) + 1; CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); indep = {}
        for k in range(3):
            cc = CEN[k]; v = np.where(np.abs(np.linalg.norm(X6[:n3] - cc, axis=1) - 19.05) <= 1e-9)[0]; Xm = X6[v]; Pp = rd(f'parentRing{k + 1}')
            am = np.mod(np.degrees(np.arctan2(Xm[:, 1] - cc[1], Xm[:, 0] - cc[0])), 360); ap = np.mod(np.degrees(np.arctan2(Pp[:, 1] - cc[1], Pp[:, 0] - cc[0])), 360)
            for q0 in (0, 90, 180, 270):
                Am = Xm[np.mod(am - q0 + 1e-9, 360) <= 90 + 2e-9]; Bp = Pp[np.mod(ap - q0 + 1e-9, 360) <= 90 + 2e-9]
                eq = len(Am) == len(Bp) and all(np.min(np.max(np.abs(Am - b), axis=1)) <= 1e-12 for b in Bp) and all(np.min(np.max(np.abs(Bp - a), axis=1)) <= 1e-12 for a in Am)
                indep[(k + 1, q0)] = bool(eq)
        c['c_quadrantsIndependentlyConfirmed'] = c['c_twelveDistinctQuadrants'] and all(indep[(q['ring'], q['quadrant_deg'][0])] == bool(q['equal']) for q in Q)
        res['quadrantsIndependent'] = {f'{k[0]}/{k[1]}': v for k, v in indep.items()}
    except Exception as ex:
        c['c_quadrantsIndependentlyConfirmed'] = False; res['quadrantError'] = repr(ex)
    ck = (A or {}).get('checks', {}); appVals = {n: ck.get(n) for n in APP}; auv = {n: ((AU or {}).get('checks') or {}).get(n) for n in AUH}
    res['applicableFalse'] = sorted(n for n, v in appVals.items() if v is not True); res['auditFalse'] = sorted(n for n, v in auv.items() if v is not True)
    base = all(c.values())
    if arm == 'E1':
        PA = (A or {}).get('phaseAudits', {}); CT = (A or {}).get('contract', {}); chords = Ki.get('info', {}).get('chords', [0, 0, 0])
        n1 = chords[0] if isinstance(chords, list) and len(chords) == 3 else 76; ring1Changed = isinstance(chords, list) and len(chords) == 3 and chords[1:] == [76, 76] and n1 != 76
        CH = {'interfaceIdsOneToOne', 'chordsConforming', 'jumpEdgeCount'}
        def caseOK(S):
            if not isinstance(S, dict) or S.get('map') is not True or S.get('legacyVerifier') is not True or S.get('legacyNegatives') is not True or S.get('ownerOracle', True) is not True:
                return False
            cs = S.get('cases', {}) or {}
            return all(set([x['failed']] if isinstance(x.get('failed'), str) else (x.get('failed') or [])) <= CH for x in cs.values())
        rules = {'A06_chords76': ring1Changed,
                 'A04_phaseAuditProtectedCollar': ring1Changed and caseOK(PA.get('protectedCollar3p3')),
                 'C_P0_copy3p3': ring1Changed and caseOK(CT.get('copy3p3')),
                 'C_P5_ownerMap': ring1Changed and ck.get('A05_ownerReMap') is True,
                 'L02_legacyPhase15AsPredicted': ring1Changed and PA.get('ring1VerticesWithin15mm') == 0 and ck.get('L03_legacyPhaseCopyEqualsInherited') is True and (PA.get('legacy15') or {}).get('map') is True}
        unexplained = [n for n in res['applicableFalse'] if not rules.get(n, False)]
        ri = ((AU or {}).get('info') or {}).get('rings', {})
        audOK = all(n == 'R_ringHoleConforming' and isinstance(ri.get('ringNodes'), list) and ri['ringNodes'][1:] == [76, 76] and ri['ringNodes'][0] != 76 and ri.get('holeNodes') == [152, 152, 152]
                    and ri.get('straddlingT3') == 0 for n in res['auditFalse'])
        pmOK = Ki.get('phaseMapPass') is True and ck.get('A05_ownerReMap') is True
        res['traceRules'] = rules; res['unexplainedApplicableFailures'] = unexplained; res['auditFailuresAttributable'] = audOK; res['phaseMapPass'] = pmOK
        e0ok = bool(prev and J(prev[0]) and J(prev[0]).get('verdict') == 'E0_PASS')
        if base and e0ok and pmOK and P.get('verdict') == 'REPRODUCED' and not unexplained and audOK and set(mf) & {'I1_count76', 'I2_parentCoordinates'}:
            res['verdict'] = 'REPRODUCED'
        elif base and e0ok and pmOK and P.get('verdict') == 'NOT_REPRODUCED' and not res['applicableFalse'] and not res['auditFalse'] and not mf and not pf:
            res['verdict'] = 'NOT_REPRODUCED'
        else:
            res['verdict'] = 'UNRELATED'
    else:
        pre = len(prev) >= 2 and J(prev[0]) and J(prev[0]).get('verdict') == 'E0_PASS' and J(prev[1]) and J(prev[1]).get('verdict') == 'REPRODUCED'
        c['e_prerequisites'] = bool(pre); c['e_pinnedPass'] = (P or {}).get('verdict') == 'E2_PASS'
        c['e_all60NamedTrue'] = len(APP) == 60 and all(v is True for v in appVals.values())
        c['e_fiveInterfaceBoth'] = all(mk.get(n) is True for n in IFN) and all(pk.get(n) is True for n in IFN)
        c['e_elevenAuditHardTrue'] = len(AUH) == 11 and all(v is True for v in auv.values())
        c['e_onlyInformativeFailures'] = set((A or {}).get('failedChecks', []) or []) <= set(INF)
        res['verdict'] = 'E2_PASS' if all(c.values()) else 'E2_HOLD'
res['checks'] = c; res['failed'] = [k for k, v in c.items() if not v]; res['notes'] = why
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('SUPPLEMENT', arm, res['verdict'], res['failed'])
