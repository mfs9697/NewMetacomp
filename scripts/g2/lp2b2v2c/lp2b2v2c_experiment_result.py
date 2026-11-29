"""LP2-B2.1-WP2-R3C: the RESULT / HOLD record of LP2B2-V2C-E (read-only on the arm, driver, verifier, audit, classifier and supplement
records): verdicts of E0, E1, E2, the comparative E1 / E2 table, the attribution of the E2 failure and the demonstrated versus hypothesized
statements. usage: python -I lp2b2v2c_experiment_result.py <execRepo> <scratchR3cDir> <out.json>"""
import hashlib, json, os, sys
R, SD, OUT = sys.argv[1:4]
O = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c'); J = lambda p: json.load(open(p, encoding='utf-8')); fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
arm = {a: J(os.path.join(O, a, 'ARM.json')) for a in ('E0', 'E1', 'E2')}; calls = {a: J(os.path.join(O, a + '_driver', 'ARM_CALLS.json')) for a in ('E0', 'E1', 'E2')}
pin = {a: J(os.path.join(SD, f'PINNED_{a}.json')) for a in ('E0', 'E1', 'E2')}; sup = {a: J(os.path.join(SD, f'SUPPLEMENT_{a}.json')) for a in ('E0', 'E1', 'E2')}
ver = {a: J(os.path.join(SD, f'VERIFY_{a}.json')) for a in ('E1', 'E2')}; aud = {a: J(os.path.join(SD, f'AUDIT_{a}.json')) for a in ('E1', 'E2')}
assert pin['E0']['verdict'] == sup['E0']['verdict'] == 'E0_PASS' and pin['E1']['verdict'] == sup['E1']['verdict'] == 'REPRODUCED' and pin['E2']['verdict'] == sup['E2']['verdict'] == 'E2_HOLD'
def row(a):
    A, V, U, K = arm[a], ver[a], aud[a], calls[a]; q = U['info']['quality']; Ki = A['interface']
    return {'stage': A['stage'], 'joinPass': A['joinPass'], 'joinMessage': A.get('message'), 'T3': q['T3'], 'T3nodes': q['T3nodes'], 'T6nodes': q['T6nodes'], 'estimatedDOF': q['estimatedDOF'],
            'minAngle_deg': q['minAngle_deg'], 'maxNeighborRatio': q['maxNeighborRatio'], 'ratioViolationsAbove1p8': A['independent']['violations'], 'minSignedArea_mm2': U['info']['jacobian']['minArea_mm2'],
            'ring1QuadrantSegments': [x['segmentsMesh'] for x in A['quadrants'] if x['ring'] == 1], 'chordsPerRing': Ki['info']['chords'], 'interfaceFailedMatlab': Ki['failed'], 'interfaceFailedPython': V['failed'],
            'interfaceMaxComponentDiff_mm': V['info']['maxComponentDiff_mm'], 'interfaceBitwise_informative': V['info']['bitwise'], 'centroidOffset_mm': V['info']['centroidOffset_mm'],
            'auditFailed': U['failed'], 'ringNodes': U['info']['rings']['ringNodes'], 'phaseOwnerCounts': U['info']['phase']['ownerCounts'], 'ownerAreas_mm2': U['info']['phase']['ownerAreas_mm2'],
            'polygonAnnuli_mm2': U['info']['phase']['polygonAnnuli_mm2'], 'blockLocalMaxDiff_mm': U['info']['block']['localMaxDiff_mm'],
            'integrationDomains': {k: v['trianglesIntersectingDisk'] for k, v in U['info']['integration'].items()}, 'integrationPass': U['checks']['I_integrationDomainsExact'],
            'collarMargin_mm': U['info']['clearance']['collarMargin_mm'], 'ratioAcrossRing1Contour': U['info']['sizes']['maxRatioAcrossRing1Contour'],
            'ratioAcrossEnvelopeBoundary': U['info']['sizes']['maxRatioAcrossEnvelopeBoundary'], 'applicableFailed': A.get('applicable64Failed'), 'joinSeconds': A['joinSeconds'],
            'nativeMeshingSeconds': A['exterior']['summary'].get('nativeMeshingSeconds'), 'driverWall_s': K['wall_s'], 'peakWorkingSet_GiB': K['peakWorkingSet_GiB'],
            'generateMeshMethodCalls': K['generateMeshMethodCalls'], 'solverCalls': K['solverFunctions']}
wp = arm['E2']['worstPairs'][0] if isinstance(arm['E2']['worstPairs'], list) else arm['E2']['worstPairs']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CExperimentResult.v1', 'status': 'HOLD_LP2B2_1_V2C_E2_GLOBAL_NEIGHBOR_RATIO',
 'verdicts': {'E0': 'E0_PASS (pinned + supplement)', 'E1': 'REPRODUCED (pinned + supplement)', 'E2': 'E2_HOLD (pinned + supplement)'},
 'budget': {'before': 1, 'thisAssignment': calls['E1']['generateMeshMethodCalls'] + calls['E2']['generateMeshMethodCalls'], 'cumulative': 1 + calls['E1']['generateMeshMethodCalls'] + calls['E2']['generateMeshMethodCalls'], 'cap': 4},
 'E0': {'e0': arm['E0']['e0'], 'subArcs': arm['E0']['v2c']['ringSubdivision']['subArcs'], 'breakpointMismatch_mm': arm['E0']['v2c']['ringSubdivision']['breakpointMismatch_mm'],
        'cadEdges': [arm['E0']['v2c']['summary']['cadEdges'], arm['E0']['v2Reference']['summary']['cadEdges']], 'cadVertices': [arm['E0']['v2c']['summary']['cadVertices'], arm['E0']['v2Reference']['summary']['cadVertices']],
        'calls': {k: calls['E0'][k] for k in ('generateMeshMethodCalls', 'decsg', 'geometryFromEdges', 'solverFunctions')}},
 'E1': row('E1'), 'E2': row('E2'),
 'E1Attribution': {'traced': sup['E1']['traceRules'], 'informativeS11': ['L05_legacyClassificationAsFrozen', 'E01_designGatesPass'], 'audit': 'R_ringHoleConforming: ring nodes [78, 76, 76]'},
 'E2Failure': {'joinGate': 'globalNeighborRatioAtMost1p8 (the only failed join gate; stage HOLD_KINKED_PROTECTED_MESH_JOIN)', 'maxNeighborRatio': wp['ratio'], 'location_mm': wp['midpoint_mm'], 'region': wp['face'],
               'distanceToRing1_mm': wp['signedToRing_mm'][0], 'distanceToTip_mm': wp['distTip_mm'], 'distanceToPolyline_mm': wp['distPolyline_mm'], 'pairEdgeLengths_mm': [wp['hSmall_mm'], wp['hLarge_mm']],
               'violationsAbove1p8': arm['E2']['independent']['violations'], 'auditFailed': aud['E2']['failed'],
               'gatedNotEvaluated': 'the A, L, E06/E07 and C_P* checks are evaluated only after a passing join (g2_lp2b2_checks / g2_lp2b2v2_checks gate on D.pass); their false values are consequences of the join HOLD, not separate findings',
               'interfaceIndependentOfFailure': 'I1-I5 pass in MATLAB and Python; the independent audit passes R (76 / 152), P, B, I, C, S, E, A, M; only Q_quality fails (same ratio)'},
 'demonstrated': ['E0: the v2c CAD keeps exact circular ring contours split into 228 sub-arcs at the parent vertices (decsg breakpoints within 2.8e-14 mm), face areas and face identities unchanged, lip / rim / hole edges unchanged',
                  'E1: on the non-S12 S11 fixture the unchanged engine reproduces the H S12 interface defect exactly: ring 1 with 20/19/19/20 segments (78 nodes) on the two narrow-gap quadrants, rings 2 and 3 unchanged; all other failures traced',
                  'E2: the v2c engine preserves the parent interface: 76/76/76 chords, coordinates within 2.8e-14 mm (I2 hard 1e-12; not bitwise), one segment per prescribed sub-arc, ownership and phase areas correct, protected block and integration domains valid',
                  'E2 fails the inherited global quality limit: one element pair with neighbour ratio 1.8703 > 1.8 in the free graded exterior, 52.5 mm from ring 1 and 6.5 mm from the crack polyline; the ratio across the ring-1 contour (1.37) and the envelope boundary (1.38) is within limits'],
 'hypotheses': ['the narrow-gap mechanism inside generateMesh (E1 supports the correlation, not a unique internal mechanism)',
                'the remote ratio violation as a non-local response of the global triangulation to the changed ring boundary discretization (only the ring edges differ between E1 and E2); the inherited family already operates near the limit (accepted S11 1.764, E1 1.697, H S12 1.655)'],
 'records': {k: fsha(os.path.join(SD, k)) for k in sorted(os.listdir(SD)) if k.startswith(('PINNED_', 'SUPPLEMENT_E', 'VERIFY_', 'AUDIT_'))},
 'next': 'independent scientific review; no retry, tuning, fallback or repair; any change (e.g. of exterior grading) is a new design decision; corrected S12 pilots not authorized'}
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1, default=float)
for a in ('E1', 'E2'):
    r = res[a]; print(a, r['stage'], 'T3', r['T3'], 'minAng %.3f ratio %.4f' % (r['minAngle_deg'], r['maxNeighborRatio']), 'quad', r['ring1QuadrantSegments'], 'chords', r['chordsPerRing'], 'Ifail', r['interfaceFailedPython'], 'audit', r['auditFailed'])
print(res['status'], res['budget'])
