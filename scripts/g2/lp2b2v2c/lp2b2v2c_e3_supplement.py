"""LP2-B2.1-WP2-R4B SUPPLEMENTARY read-only verification of E3 (review 6103176058). The pinned lp2b2v2c_e3_accept.py verdict is REQUIRED and
unchanged; this record adds the execution safeguards. JSON only. Frozen before E3. E3_PASS only if every check holds; anything missing,
failed or inconsistent -> E3_HOLD.
 s_pinned             pinned verdict E3_PASS
 s_64names            the arm check set equals the 64 preregistered names exactly (60 applicable + 4 informative) and checkNamesEqualReadiness
 s_60true             each of the 60 applicable names explicitly true
 s_interface          the five I booleans true in MATLAB and Python, BOTH overall interface verdicts true, phase map passed, Python parent pin verified
 s_interfaceError     max component interface coordinate error <= 1e-12 mm in MATLAB and Python, all rings (bitwise recorded, not judged)
 s_audit              each of the 11 audit hard booleans true, audit overall pass true, audit failed list empty
 s_quality            audit and MATLAB: max edge-neighbour ratio <= 1.8 (0 violations), min angle >= 20 deg, T3 <= 40000
 s_blockIntegration   audit protected-block local difference <= 1e-9 mm, every integration domain pass, all B_* and Q09 true
 s_protectedDigest    R4B guard pass with the FULL 1617 digest 271861c2...9126 and experiment_v2c_e3 = [E3, E3_driver]
 s_controlsVsE2       every actual exterior control (summary.controls) equals the historical E2 record except Hgrad (E3 1.10, E2 1.12); Hface, ring Hedge,
                      seed spacing, hedge-edge counts, CAD faces / edges / vertices and face IDs equal to E2
 s_profiler           exactly one profiler row 'EquationModel.generateMesh' of type M-function with NumCalls 1 and the method count 1; regex total =
                      the sum of the generateMesh rows; decsg 1; geometryFromEdges 1; solver 0
usage: python -I lp2b2v2c_e3_supplement.py <repo> <armDir> <driverDir> <pinned.json> <verify.json> <audit.json> <protected.json> <out.json>"""
import json, os, sys
REPO, AD, DD, PV, VJ, AJ, PJ, OUT = sys.argv[1:9]
J = lambda p: json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else None
RD = J(os.path.join(REPO, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_E3_READINESS.json')); E2 = J(os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c', 'E2', 'ARM.json'))
A = J(os.path.join(AD, 'ARM.json')) or {}; K = J(os.path.join(DD, 'ARM_CALLS.json')) or {}; P = J(PV) or {}; V = J(VJ) or {}; AU = J(AJ) or {}; PR = J(PJ) or {}
IFN = ['I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings']; APP = RD['e2']['applicable64']; INF = RD['e2']['informative64']; AUH = RD['e2']['auditHard']
U1617 = '271861c230bcb41f138b0bd2ff211ea1db1869da5c4556033c4d28b083eb9126'
ck = A.get('checks') or {}; Ki = A.get('interface') or {}; mk = Ki.get('checks') or {}; pk = V.get('checks') or {}; aq = (AU.get('info') or {}).get('quality') or {}; c = {}
c['s_pinned'] = P.get('verdict') == 'E3_PASS'
c['s_64names'] = len(APP) == 60 and len(INF) == 4 and set(ck) == set(APP) | set(INF) and len(ck) == 64 and A.get('checkNamesEqualReadiness') is True
c['s_60true'] = all(ck.get(n) is True for n in APP)
c['s_interface'] = all(mk.get(n) is True for n in IFN) and all(pk.get(n) is True for n in IFN) and Ki.get('pass') is True and V.get('pass') is True and Ki.get('phaseMapPass') is True and V.get('parentStatePinVerified') is True
md = (Ki.get('info') or {}).get('maxComponentDiff_mm'); pd = (V.get('info') or {}).get('maxComponentDiff_mm')
c['s_interfaceError'] = isinstance(md, list) and isinstance(pd, list) and len(md) == 3 and len(pd) == 3 and all(x is not None and x <= 1e-12 for x in md + pd)
c['s_audit'] = len(AUH) == 11 and all((AU.get('checks') or {}).get(n) is True for n in AUH) and AU.get('pass') is True and AU.get('failed') == []
ind = A.get('independent') or {}
c['s_quality'] = (aq.get('maxNeighborRatio', 9) <= 1.8 and aq.get('minAngle_deg', 0) >= 20 and aq.get('T3', 1e9) <= 40000 and ind.get('maxNeighborRatio', 9) <= 1.8 and ind.get('violations', 1) == 0
                  and ind.get('minAngle_deg', 0) >= 20 and isinstance(A.get('T3'), (int, float)) and A['T3'] <= 40000)
ab = (AU.get('info') or {}).get('block') or {}; ai = (AU.get('info') or {}).get('integration') or {}
c['s_blockIntegration'] = (ab.get('localMaxDiff_mm', 1) <= 1e-9 and len(ai) == 4 and all(v.get('pass') is True for v in ai.values()) and all(ck.get(n) is True for n in ck if n.startswith('B_'))
                           and len([n for n in ck if n.startswith('B_')]) == 17 and ck.get('Q09_allQAnnuliInsideCore') is True)
c['s_protectedDigest'] = PR.get('pass') is True and PR.get('unionManifestSHA256') == U1617 and PR.get('unionFiles') == 1617 and PR.get('experimentE3Folders') == ['E3', 'E3_driver']
s3 = (A.get('exterior') or {}).get('summary') or {}; s2 = ((E2 or {}).get('exterior') or {}).get('summary') or {}; c3 = s3.get('controls') or {}; c2 = s2.get('controls') or {}
diff = sorted(k for k in set(c3) | set(c2) if c3.get(k) != c2.get(k))
c['s_controlsVsE2'] = (bool(c3) and diff == ['Hgrad'] and c3.get('Hgrad') == 1.1 and c2.get('Hgrad') == 1.12
                       and all(s3.get(k) == s2.get(k) for k in ('hface', 'ringHedge_mm', 'seedSpacing_mm', 'hedgeEdges', 'cadFaces', 'cadEdges', 'cadVertices', 'faceIDs')))
rows = K.get('rows') or []; rows = [rows] if isinstance(rows, dict) else rows
mrows = [r for r in rows if r.get('FunctionName') == 'EquationModel.generateMesh']; mr = K.get('generateMeshMethodRows'); mr = [mr] if isinstance(mr, str) else mr
c['s_profiler'] = (len(mrows) == 1 and mrows[0].get('Type') == 'M-function' and mrows[0].get('NumCalls') == 1 and K.get('generateMeshMethodCalls') == 1 and mr == ['EquationModel.generateMesh']
                   and K.get('generateMeshRegexTotal') == sum(r['NumCalls'] for r in rows if 'generateMesh' in r['FunctionName']) and K.get('decsg') == 1 and K.get('geometryFromEdges') == 1
                   and K.get('solverFunctions') == 0 and K.get('physicalSolves') == 0)
res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CE3Supplement.v1', 'checks': c, 'failed': [k for k, v in c.items() if not v], 'verdict': 'E3_PASS' if all(c.values()) else 'E3_HOLD',
       'controlsDifferingFromE2': diff, 'informativeS12Specific': {n: ck.get(n) for n in INF}, 'applicableFalse': sorted(n for n in APP if ck.get(n) is not True),
       'bitwiseInterface_informative': {'matlab': (Ki.get('info') or {}).get('bitwise'), 'python': (V.get('info') or {}).get('bitwise')}, 'pinnedVerdict': P.get('verdict')}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('E3 SUPPLEMENT', res['verdict'], res['failed'], 'controls differing from E2:', diff)
