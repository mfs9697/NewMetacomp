"""LP2-B2.1-WP2-R4B: the E3 RESULT / HOLD record (read-only on the arm, driver, verifier, audit, pinned verdict, supplement and analysis records).
usage: python -I lp2b2v2c_e3_result.py <execRepo> <scratchR4bDir> <out.json>"""
import hashlib, json, os, sys
R, SD, OUT = sys.argv[1:4]
J = lambda p: json.load(open(p, encoding='utf-8')); fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
O = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c_e3')
A = J(os.path.join(O, 'E3', 'ARM.json')); K = J(os.path.join(O, 'E3_driver', 'ARM_CALLS.json')); P = J(os.path.join(SD, 'PINNED_E3.json')); S = J(os.path.join(SD, 'SUPPLEMENT_E3.json'))
V = J(os.path.join(SD, 'VERIFY_E3.json')); AU = J(os.path.join(SD, 'AUDIT_E3.json')); AN = J(os.path.join(SD, 'E3_ANALYSIS.json'))
assert P['verdict'] == 'E3_HOLD' and P['failed'] == ['audit11'] and S['verdict'] == 'E3_HOLD' and S['failed'] == ['s_pinned', 's_audit'] and AU['failed'] == ['R_ringHoleConforming']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E3Result.v1', 'status': 'HOLD_LP2B2_1_V2C_E3_HOLE_DISCRETIZATION',
 'verdicts': {'pinned': {'verdict': P['verdict'], 'failed': P['failed']}, 'supplement': {'verdict': S['verdict'], 'failed': S['failed']}},
 'measuredViolation': {'check': 'independent audit hard check R_ringHoleConforming', 'expected': 'ring nodes [76, 76, 76] AND hole nodes [152, 152, 152], 0 straddling',
                       'measured': AU['info']['rings'], 'cause': 'every hole circle carries 4 x 39 = 156 boundary nodes (E2: 4 x 38 = 152); the hole edges keep their Hedge target but the mesher chose one more segment per quadrant under Hgrad 1.10',
                       'ringsUnaffected': 'rings 76 / 76 / 76 equal the parent (I1-I5 pass, max component error <= 2.8e-14 mm)'},
 'passed': {'pinnedChecks': [k for k, v in P['checks'].items() if v], 'supplementChecks': [k for k, v in S['checks'].items() if v and k not in ('s_pinned',)],
            'matlab64': {'evaluated': 64, 'applicableTrue': 60, 'informativeFalse': A['failedChecks']}, 'notEvaluatedBecauseOfUpstreamHold': 'none (the join passed; every check was evaluated)'},
 'controlsVsE2': {'differing': S['controlsDifferingFromE2'], 'E3Hgrad': A['hgrad']},
 'accounting': {k: K[k] for k in ('generateMeshMethodCalls', 'generateMeshRegexTotal', 'decsg', 'geometryFromEdges', 'solverFunctions')}, 'budget': {'before': 3, 'E3': K['generateMeshMethodCalls'], 'cumulative': 3 + K['generateMeshMethodCalls'], 'cap': 4, 'remaining': 4 - 3 - K['generateMeshMethodCalls']},
 'comparison': {'T3': {'E2': AN['E2']['T3'], 'E3': AN['E3']['T3'], 'forecast': AN['forecast']['T3_forecast_E2fixture'], 'relativeErrorToForecast': AN['forecast']['relativeError']},
                'estimatedDOF': {'E3': AN['forecast']['DOF_measured_estimate'], 'forecast': AN['forecast']['DOF_forecast']},
                'maxNeighborRatioExterior': {'E2': AN['E2']['maxRatioExterior'], 'E3': AN['E3']['maxRatioExterior'], 'heuristic_notABound': 1.761},
                'locationE3': AN['E3']['top'][0], 'locationE2': AN['E2']['top'][0],
                'wakeBand': {'E2_6_8': AN['E2']['regions']['wake_6_8mm'], 'E3_6_8': AN['E3']['regions']['wake_6_8mm'], 'E2_8_10': AN['E2']['regions']['wake_8_10mm'], 'E3_8_10': AN['E3']['regions']['wake_8_10mm']},
                'exteriorAbove1p5': {'E2': AN['E2']['exteriorAbove1.5'], 'E3': AN['E3']['exteriorAbove1.5']}, 'minAngle_deg': {'E2': AN['quality']['E2']['minAngle_deg'], 'E3': AN['quality']['E3']['minAngle_deg']},
                'memory': AN['memory'], 'holes': {'E2': AN['E2']['boundaries']['hole'], 'E3': AN['E3']['boundaries']['hole']}, 'rings': {'E3': AN['E3']['boundaries']['ring']},
                'interfaceE3': AN['interfaceE3'], 'phaseE3': AN['phaseE3'], 'blockE3': AN['blockE3'], 'integrationE3': AN['integrationE3']},
 'demonstrated': ['Hgrad 1.10 removes the E2 neighbour-ratio violation on the fixture: max exterior ratio 1.678 (E2 1.870), band 6-8 mm max 1.482 (E2 1.870, 4 -> 0 pairs above 1.5); min angle 23.98 deg; 31,060 T3 (7.4 percent below the forecast)',
                  'the v2c interface stays exact under Hgrad 1.10: 76/76/76, I1-I5 in MATLAB and Python, <= 2.8e-14 mm (not bitwise); ownership and phase areas consistent; protected block identical; integration domains unchanged',
                  'all 60 applicable MATLAB checks pass; the actual exterior controls differ from E2 only by Hgrad; exactly one generateMesh method call; zero solver calls',
                  'Hgrad also changes the HOLE boundary discretization from 152 to 156 nodes per hole, which fails the inherited independent-audit criterion R (152 hole nodes)'],
 'hypotheses': ['the hole segment count is chosen by the mesher from the combined Hedge / size field and is therefore sensitive to Hgrad, as the ring count was to the narrow gap',
                'a deterministic hole subdivision analogous to the v2c rings (prescribed parent hole vertices) would fix the count; this is a new design amendment, not tested'],
 'records': {k: fsha(os.path.join(SD, k)) for k in sorted(os.listdir(SD)) if k.endswith('.json') and (k.startswith(('PINNED_E3', 'SUPPLEMENT_E3', 'VERIFY_E3', 'AUDIT_E3', 'E3_ANALYSIS', 'PROTECTED_GUARD', 'R4A_DIRECT')))},
 'preservedFailedChecks': 'first post-run protection guard and verdicts with D: unplugged (archive copies unreadable) kept as *_run1_D_absent; rerun with D: connected',
 'next': 'independent scientific review; no retry, alternative Hgrad, fallback or repair; the cumulative budget of 4 is exhausted; any further mesh needs a new design decision, readiness, review, budget extension and release'}
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1, default=float)
print(res['status'], res['budget'])
