"""INFORMATIVE v2 of lp2b2v2d_e4_supplement.py, derived AFTER E4 (make_supplement_v2.py): the CAD-binding key list no longer contains
'controls' (never recorded by the CAD-only E4CAD arm); instead the E4CAD summary must have no controls field and the E4 controls must equal E3.
It does NOT replace the frozen supplement verdict.
LP2-B2.1-WP2-R5B SUPPLEMENTARY read-only verification of E4 (review 6104196364). The pinned lp2b2v2d_e4_accept.py --mesh verdict is REQUIRED
and unchanged; this record adds the execution safeguards. JSON only. Frozen before E4CAD. E4_PASS only if every check holds; anything missing,
failed or inconsistent -> E4_HOLD.
 s_pinned          pinned verdict E4_PASS with the full readiness SHA-256
 s_gate            the E4 launch gate passed and every hash it recorded still matches its file (E4CAD record, profiler, verdict, verification, guard)
 s_cadBinding      the E4 CAD equals the qualified E4CAD v2d CAD: summary cadEdges, cadVertices, cadFaces, cadPolygonSignedArea, faceIDs, hedgeEdges,
                   holeEdgeIDs, ringEdgeIDs, hface, envelopeProbe, seedsPerSegment, controls, holeHedge_mm, ringHedge_mm; the cad record; the ring and hole
                   subdivision records (pass, checks, subArcs, breakpoint mismatch, matches, face areas, parent polygons)
 s_settingsVsE3    every E4 summary key equals the historical E3 record except the planned hole differences {cadEdges, cadVertices (+444 each),
                   hedgeEdges (holes only: [152 152 152] vs [4 4 4]), holeHedge_mm (new, 0.31), holeEdgeIDs (new), ringEdgeIDs (renumbered)} and the
                   mesh-outcome keys {native*, lip*, pair*, rim node count / deviation, seedMaxDeviation_mm}; controls identical (Hgrad 1.10)
 s_profiler        exactly one profiler row EquationModel.generateMesh, Type M-function, NumCalls 1, FileName ending in +pde/@EquationModel/generateMesh.m;
                   method count 1 and method rows ['EquationModel.generateMesh']; regex total = the generateMesh rows; decsg 1; geometryFromEdges 1; solver 0
 s_bcNodes         exactly one mesh node within 1e-9 mm of each of the pin (25.4, 0), roller (482.6, 0) and load (254, 203.2)
 s_interfaceHoles  I1-I5 and H1-H5 true in MATLAB and Python; both overall interface and both overall hole verdicts true; EXACT failure sets empty in all
                   four; phase map passed; both Python STATE pins verified; max component error <= 1e-12 mm in all four
 s_checks64        the check set equals the 64 preregistered names exactly; checkNamesEqualReadiness; each of the 60 applicable names true
 s_audit           each of the 11 audit hard booleans true; audit overall pass; audit failed list empty
 s_quality         audit and MATLAB: max edge-neighbour ratio <= 1.8 (0 violations), min angle >= 20 deg, T3 <= 40000
 s_blockIntegration audit protected-block local difference <= 1e-9 mm, the four integration domains pass, all 17 B_* and Q09 true
 s_phaseAreas      per ring k: sum of the areas of the elements owned by k = area(parent ring 76-gon) - area(parent hole 152-gon) (<= 1e-9 mm2);
                   no element centroid inside a hole polygon; matrix + rings + holes = plate area minus the crack channel (informative)
 s_protectedDigest R5B guard after E4 passes with the FULL 1762 digest and experiment_v2d_e4 = [E4, E4CAD, E4CAD_driver, E4_driver]
usage: python -P lp2b2v2d_e4_supplement.py <execRepo> <E4armDir> <E4driverDir> <pinned.json> <verify.json> <holeVerify.json> <audit.json> <guard.json>
                                           <gate.json> <E4CADarmDir> <out.json>"""
import hashlib, json, os, sys
import numpy as np
R, AD, DD, PV, VJ, HJ, AJ, GJ, GT, CAD, OUT = sys.argv[1:12]
J = lambda p: json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else None; fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None
RDP = os.path.join(R, 'matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json'); RD = J(RDP); RSHA = fsha(RDP)
E3 = J(os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c_e3', 'E3', 'ARM.json')) or {}
A = J(os.path.join(AD, 'ARM.json')) or {}; K = J(os.path.join(DD, 'ARM_CALLS.json')) or {}; P = J(PV) or {}; V = J(VJ) or {}; HV = J(HJ) or {}; AU = J(AJ) or {}; G = J(GJ) or {}; GA = J(GT) or {}
C4 = J(os.path.join(CAD, 'ARM.json')) or {}; U1762 = '662f82bc48341735fff7b5d2d3807b50e2cdd5751cb70ae562401e5a363f9fc8'
IFN = ['I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings']
HFN = ['H1_count152', 'H2_parentCoordinates', 'H3_noUncontrolledNodes', 'H4_voidSideOwnership', 'H5_equalCountsAllHoles']
APP = RD['e4']['applicable64']; INF = RD['e4']['informative64']; AUH = RD['e4']['auditHard']; c = {}
lst = lambda x: x if isinstance(x, list) else ([] if x is None else [x])
c['s_pinned'] = P.get('verdict') == 'E4_PASS' and P.get('readinessSHA256') == RSHA
hp = {'E4CAD/ARM.json': os.path.join(CAD, 'ARM.json'), 'E4CAD_driver/ARM_CALLS.json': os.path.join(os.path.dirname(CAD), 'E4CAD_driver', 'ARM_CALLS.json')}
c['s_gate'] = (GA.get('pass') is True and GA.get('e4Permitted') is True and all(fsha(p) == (GA.get('hashes') or {}).get(k) for k, p in hp.items())
               and all((GA.get('hashes') or {}).get(k) for k in ('pinnedVerdict', 'independentVerify', 'protectionGuard')))
ex = A.get('exterior') or {}; s4 = ex.get('summary') or {}; cd = C4.get('v2d') or {}; sc = cd.get('summary') or {}
CADK = ['cadEdges', 'cadVertices', 'cadFaces', 'cadPolygonSignedArea', 'faceIDs', 'hedgeEdges', 'holeEdgeIDs', 'ringEdgeIDs', 'hface', 'envelopeProbe', 'seedsPerSegment', 'holeHedge_mm', 'ringHedge_mm']
SUBK = ['pass', 'checks', 'subArcs', 'breakpointMismatch_mm', 'matches', 'faceAreas_mm2', 'parentOrdered']
c['s_cadBinding'] = (bool(sc) and 'controls' not in sc and s4.get('controls') == ((E3.get('exterior') or {}).get('summary') or {}).get('controls') and all(k in s4 and s4.get(k) == sc.get(k) for k in CADK) and ex.get('cad') == cd.get('cad') and ex.get('cad') is not None
                     and all((ex.get(n) or {}).get(k) == (cd.get(n) or {}).get(k) and (cd.get(n) or {}).get(k) is not None for n in ('ringSubdivision', 'holeSubdivision') for k in SUBK))
s3 = (E3.get('exterior') or {}).get('summary') or {}
OUTK = {'nativeMeshingSeconds', 'nativeT3', 'nativeNodes', 'lipInteriorNodesPerSegment', 'lipMaxStationGap_mm', 'lipNodesPerBank', 'lipOffsetMaxDistance_mm', 'lipPairs', 'lipStationMismatch_mm',
        'pairCollapseResidual_mm', 'pairStationResidual_mm', 'rimNodeCount', 'rimVertexMaxDeviation_mm', 'seedMaxDeviation_mm'}
PLAN = {'cadEdges', 'cadVertices', 'hedgeEdges', 'holeHedge_mm', 'holeEdgeIDs', 'ringEdgeIDs'}
diff = sorted(k for k in set(s4) | set(s3) if s4.get(k) != s3.get(k)); h4 = s4.get('hedgeEdges') or {}; h3 = s3.get('hedgeEdges') or {}
c['s_settingsVsE3'] = (bool(s4) and bool(s3) and set(diff) <= PLAN | OUTK and s4.get('controls') == s3.get('controls') and (s4.get('controls') or {}).get('Hgrad') == 1.1
                       and lst(h4.get('holes')) == [152, 152, 152] and lst(h3.get('holes')) == [4, 4, 4] and all(h4.get(k) == h3.get(k) for k in set(h4) | set(h3) if k != 'holes')
                       and s4.get('cadEdges') == s3.get('cadEdges', -1e9) + 444 and s4.get('cadVertices') == s3.get('cadVertices', -1e9) + 444 and s4.get('holeHedge_mm') == 0.31 and 'holeHedge_mm' not in s3)
rows = lst(K.get('rows')); mrows = [r for r in rows if r.get('FunctionName') == 'EquationModel.generateMesh']; mr = lst(K.get('generateMeshMethodRows'))
fn = lambda r: str(r.get('FileName', '')).replace('\\', '/')
c['s_profiler'] = (len(mrows) == 1 and mrows[0].get('Type') == 'M-function' and mrows[0].get('NumCalls') == 1 and fn(mrows[0]).endswith('+pde/@EquationModel/generateMesh.m')
                   and K.get('generateMeshMethodCalls') == 1 and mr == ['EquationModel.generateMesh'] and K.get('generateMeshRegexTotal') == sum(r['NumCalls'] for r in rows if 'generateMesh' in r['FunctionName'])
                   and K.get('decsg') == 1 and K.get('geometryFromEdges') == 1 and K.get('solverFunctions') == 0 and K.get('physicalSolves') == 0)
xd = os.path.join(AD, 'export'); IX = {x['file'][:-4]: x for x in (J(os.path.join(xd, 'RAW_INDEX.json')) or [])}
def rd(n):
    return np.fromfile(os.path.join(xd, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
bc = {}; areaInfo = {}
try:
    X3 = rd('X3'); T3 = rd('T3').astype(int) - 1; own = rd('owner').ravel().astype(int)
    for nm, p in (('pin', (25.4, 0.0)), ('roller', (482.6, 0.0)), ('load', (254.0, 203.2))):
        bc[nm] = int(np.sum(np.linalg.norm(X3 - np.array(p), axis=1) <= 1e-9))
    Pt = X3[T3]; ea = 0.5 * ((Pt[:, 1, 0] - Pt[:, 0, 0]) * (Pt[:, 2, 1] - Pt[:, 0, 1]) - (Pt[:, 2, 0] - Pt[:, 0, 0]) * (Pt[:, 1, 1] - Pt[:, 0, 1])); g = Pt.mean(1)
    pa = lambda Q: 0.5 * abs(float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])))
    CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); okA = True
    for k in range(3):
        Pr = rd(f'parentRing{k + 1}'); Ph = rd(f'parentHole{k + 1}'); o = lambda Q: Q[np.argsort(np.mod(np.arctan2(Q[:, 1] - CEN[k][1], Q[:, 0] - CEN[k][0]), 2 * np.pi))]
        want = pa(o(Pr)) - pa(o(Ph)); got = float(ea[own == k + 1].sum()); inside = int(np.sum(np.linalg.norm(g - CEN[k], axis=1) < 6.35 * np.cos(np.pi / 152)))
        areaInfo[f'ring{k + 1}'] = {'ownedArea_mm2': got, 'polygonAnnulus_mm2': want, 'diff_mm2': got - want, 'centroidsInsideHole': inside}
        okA &= abs(got - want) <= 1e-9 and inside == 0 and bool(np.all(ea > 0))
    areaInfo['matrixArea_mm2'] = float(ea[own == 0].sum()); areaInfo['totalMeshArea_mm2'] = float(ea.sum())
except Exception as ex_:
    okA = False; areaInfo['error'] = str(ex_)
c['s_bcNodes'] = bc == {'pin': 1, 'roller': 1, 'load': 1}
Ki = A.get('interface') or {}; Kh = A.get('holes') or {}
err = lambda info: isinstance(info.get('maxComponentDiff_mm'), list) and len(info['maxComponentDiff_mm']) == 3 and all(x is not None and x <= 1e-12 for x in info['maxComponentDiff_mm'])
c['s_interfaceHoles'] = (all((Ki.get('checks') or {}).get(n) is True for n in IFN) and all((V.get('checks') or {}).get(n) is True for n in IFN)
                         and all((Kh.get('checks') or {}).get(n) is True for n in HFN) and all((HV.get('checks') or {}).get(n) is True for n in HFN)
                         and Ki.get('pass') is True and V.get('pass') is True and Kh.get('pass') is True and HV.get('pass') is True
                         and lst(Ki.get('failed')) == [] and lst(V.get('failed')) == [] and lst(Kh.get('failed')) == [] and lst(HV.get('failed')) == []
                         and Ki.get('phaseMapPass') is True and V.get('parentStatePinVerified') is True and HV.get('parentStatePinVerified') is True
                         and err(Ki.get('info') or {}) and err(V.get('info') or {}) and err(Kh.get('info') or {}) and err(HV.get('info') or {}))
ck = A.get('checks') or {}
c['s_checks64'] = len(APP) == 60 and len(INF) == 4 and set(ck) == set(APP) | set(INF) and len(ck) == 64 and A.get('checkNamesEqualReadiness') is True and all(ck.get(n) is True for n in APP)
c['s_audit'] = len(AUH) == 11 and all((AU.get('checks') or {}).get(n) is True for n in AUH) and AU.get('pass') is True and AU.get('failed') == []
aq = (AU.get('info') or {}).get('quality') or {}; ind = A.get('independent') or {}
c['s_quality'] = (aq.get('maxNeighborRatio', 9) <= 1.8 and aq.get('minAngle_deg', 0) >= 20 and aq.get('T3', 1e9) <= 40000 and ind.get('maxNeighborRatio', 9) <= 1.8 and ind.get('violations', 1) == 0
                  and ind.get('minAngle_deg', 0) >= 20 and isinstance(A.get('T3'), (int, float)) and A['T3'] <= 40000)
ab = (AU.get('info') or {}).get('block') or {}; ai = (AU.get('info') or {}).get('integration') or {}
c['s_blockIntegration'] = (ab.get('localMaxDiff_mm', 1) <= 1e-9 and len(ai) == 4 and all(v.get('pass') is True for v in ai.values()) and len([n for n in ck if n.startswith('B_')]) == 17
                           and all(ck.get(n) is True for n in ck if n.startswith('B_')) and ck.get('Q09_allQAnnuliInsideCore') is True)
c['s_phaseAreas'] = bool(okA)
c['s_protectedDigest'] = G.get('pass') is True and G.get('unionManifestSHA256') == U1762 and G.get('unionFiles') == 1762 and G.get('experimentV2dE4Folders') == ['E4', 'E4CAD', 'E4CAD_driver', 'E4_driver']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4Supplement.r5b.v2informative', 'informativeOnly': True, 'checks': {k: bool(v) for k, v in c.items()}, 'failed': [k for k, v in c.items() if not v],
       'verdict': 'E4_PASS' if all(c.values()) else 'E4_HOLD', 'summaryKeysDifferingFromE3': diff, 'bcNodes': bc, 'phaseAreas': areaInfo, 'pinnedVerdict': P.get('verdict'),
       'informativeS12Specific': {n: ck.get(n) for n in INF},
       'bitwise_informative': {'interfaceMatlab': (Ki.get('info') or {}).get('bitwise'), 'interfacePython': (V.get('info') or {}).get('bitwise'), 'holesMatlab': (Kh.get('info') or {}).get('bitwise'), 'holesPython': (HV.get('info') or {}).get('bitwise')}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('E4 SUPPLEMENT v2 (INFORMATIVE)', res['verdict'], res['failed'], 'differing from E3:', diff)
