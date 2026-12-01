"""Write the LP2-B2.1-WP2-R2 HOLD record for the renewed pilot (read-only on the run records; one JSON). It identifies the candidate, the failure
stage, the consumed mesh budget, the not-launched candidates, every failed MATLAB check and audit check with its attribution, the hard
evidence of the generated mesh (hashes, counts, quality, conformity, block, integration, clearance, seeds, sizes, time, memory) and the
informative diagnostics, separately.
usage: python -I lp2b2v2b_pilot_hold.py <execRepo> <scratchR2Dir> <out.json>"""
import hashlib, json, os, sys
R, SP, OUT = sys.argv[1:4]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
o = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'pilot_v2b'); J = lambda p: json.load(open(p, encoding='utf-8'))
A = J(os.path.join(o, 'H', 'ATTEMPT.json')); K = J(os.path.join(o, 'H_driver', 'PILOT_CALLS.json')); Q = J(os.path.join(o, 'H_driver', 'PROFILE_DETAIL.json'))
AU = J(os.path.join(SP, 'AUDIT_H.json')); AC = J(os.path.join(SP, 'ACCEPT_H.json')); PR = J(os.path.join(SP, 'PILOT_PROTECTED_after_H.json'))
DG = J(os.path.join(SP, 'DIAG_H_RING1_vs_S11.json'))
assert AC['pass'] is False and AC['failed'] == ['4_matlab64', '5_independentAudit'] and Q['generateMeshMethodCalls'] == 1
assert sorted(A['failedChecks']) == sorted(['A04_phaseAuditProtectedCollar', 'A06_chords76', 'L04_legacyClearanceTipGuideAsPredicted', 'L05_legacyClassificationAsFrozen', 'C_P0_copy3p3', 'C_P5_ownerMap'])
assert AU['failed'] == ['R_ringHoleConforming'] and DG['H_nodes'] == 78 and DG['S11_nodes'] == 76
later = [c for c in ('stiff13', 'soft2', 'soft1') if os.path.exists(os.path.join(o, c)) or os.path.exists(os.path.join(o, c + '_driver'))]
assert not later, later
pin = lambda p: {'path': os.path.relpath(p, R).replace('\\', '/'), 'sha256': fsha(p)}
ROOT = ('ring-1 interface discretization: the H mesh places 78 nodes on the exact ring-1 circle (S11 parent and all previous accepted meshes: 76). '
        '38 nodes on the arc facing the envelope boundary (angles 274.6-85.4 deg about c1; the envelope arc of D(c1,20.05) runs 1 mm outside) differ from the S11 '
        '76-gon; the 38 on the tip side are identical. The ring circles are exact decsg circles without an edge-size control (holes, rim and lips have Hedge), '
        'so their discretization is chosen by generateMesh; the analytic v2/v2b readiness could not test it (no mesh before the pilot)')
att = {'A06_chords76': 'phase map interfaces have [78 76 76] chords, criterion [76 76 76]',
       'A04_phaseAuditProtectedCollar': '3.3 mm phase audit: interfaceIdsOneToOne and chordsConforming fail on ring 1 (78 vertices) for all four masks',
       'C_P0_copy3p3': 'phase contract P0 = the same 3.3 mm audit copy (interfaceIdsOneToOne, chordsConforming)',
       'C_P5_ownerMap': 'phase contract P5 owner map on the 78-vertex ring-1 interface',
       'L04_legacyClearanceTipGuideAsPredicted': 'legacy 15 mm diagnostic on the actual mesh ring polygons: g2_lp0_clearance rejects the 78-vertex ring-1 polygon at its input guard (expectedChords 76, status HOLD_OWNER_MASK, reasons {}), so HOLD_TIP_GUIDE (predicted true) is not reported',
       'L05_legacyClassificationAsFrozen': 'same input-guard rejection: classification NUMERICAL_HOLD instead of the frozen PASSIVE_CONTOUR_APPROACH (guard gap -0.0618 mm exactly as predicted)',
       'audit R_ringHoleConforming': 'independent audit: ring nodes [78, 76, 76], criterion [76, 76, 76]; holes [152, 152, 152] and 0 straddling T3 pass'}
info = AU['info']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.PilotHold.v2b', 'status': 'HOLD_LP2B2_1_V2B_PILOT_H_RING1_INTERFACE',
       'candidate': 'H', 'failureStage': 'post-mesh verification: MATLAB checks 58/64 and independent audit (R_ringHoleConforming); geometry construction and the join passed',
       'meshBudget': {'cumulativeMaximum': 4, 'historicalWP2': 0, 'renewedPilot': Q['generateMeshMethodCalls'], 'cumulativeConsumed': Q['generateMeshMethodCalls'], 'remaining': 4 - Q['generateMeshMethodCalls']},
       'notLaunched': ['stiff13', 'soft2', 'soft1'], 'globalStop': True, 'retryOrRepair': False, 'physicalSolves': 0,
       'rootCause': ROOT, 'failedChecksAttribution': att,
       'acceptance': {k: AC['checks'][k] for k in AC['checks']},
       'hardEvidence': {'hashes': {'canonicalSHA256': A['canonicalSHA256'], 'metadataSHA256': A['metadataSHA256'], 'arraysFileSHA256': A['arraysFileSHA256'], 'cadFileSHA256': A['cadFileSHA256']},
                        'counts': {'T3': A['T3'], 'T3nodes': info['quality']['T3nodes'], 'T6nodes': A['T6nodes'], 'estimatedDOF': info['quality']['estimatedDOF'], 'nativeT3': A['exterior']['summary']['nativeT3']},
                        'quality': {'minAngle_deg': info['quality']['minAngle_deg'], 'maxNeighborRatio': info['quality']['maxNeighborRatio'], 'minSignedArea_mm2': info['jacobian']['minArea_mm2'],
                                    'minDetJ_mm2': info['jacobian']['minDetJ_mm2'], 'midsideMaxError_mm': info['jacobian']['midsideMaxError_mm'], 'jacobianValid': AU['checks']['A_straightT6PositiveJacobian'],
                                    'euler': info['quality']['euler'], 'boundaryLoops': info['quality']['boundaryLoops']},
                        'envelope': info['envelope'], 'rings': info['rings'], 'phase': info['phase'], 'block': {**info['block'], 'matlab': {k: A['block'][k] for k in ('pass', 'passed', 'total')}},
                        'integration': info['integration'], 'clearance': info['clearance'], 'seeds': {**info['seeds'], 'matlabSeedSpacing': A.get('seed')},
                        'timeMemory': {'joinSeconds': A['joinSeconds'], 'nativeMeshingSeconds': A['exterior']['summary']['nativeMeshingSeconds'], 'driverWall_s': K['wall_s'],
                                       'availableBefore_GiB': A['memoryBefore_GiB'], 'availableAfter_GiB': A['memoryAfter_GiB'], 'matlabPeakWorkingSet_GiB': Q['peakWorkingSet_GiB']},
                        'calls': {**K['calls'], 'generateMeshMethodCalls': Q['generateMeshMethodCalls'], 'profilerRows': Q['rows']}},
       'informative': {'sizes': info['sizes'], 'Z_refinedRegionsAtMostHface': AU['checks']['Z_refinedRegionsAtMostHface'], 'auditorG10K9': A['auditor']['failedGates'],
                       'legacyDiagnostics15mm': {'L01..L07': {k: A['checks'][k] for k in A['checks'] if k.startswith('L0')}, 'clearance': A['clearance'], 'predictions': A['design']['predictions'],
                                                 'phaseAudits': {k: A['phaseAudits'][k] for k in ('legacy15', 'inherited', 'ring1VerticesWithin15mm', 'ringPolygonsIdenticalToParent_informative')}},
                       'ring1Comparison': {'H_nodes': DG['H_nodes'], 'S11_nodes': DG['S11_nodes'], 'changedOrNew': len(DG['extraInH_deg']), 'missingFromS11': len(DG['missingInH_deg']), 'gaps_deg': DG['H_gaps_deg']}},
       'records': {k: pin(v) for k, v in (('attempt', os.path.join(o, 'H', 'ATTEMPT.json')), ('arrays', os.path.join(o, 'H', 'ATTEMPT_ARRAYS.mat')), ('cad', os.path.join(o, 'H', 'ATTEMPT_CAD.mat')),
                                          ('calls', os.path.join(o, 'H_driver', 'PILOT_CALLS.json')), ('profile', os.path.join(o, 'H_driver', 'PROFILE_DETAIL.json')), ('rawIndex', os.path.join(o, 'H_export', 'RAW_INDEX.json')))},
       'scratchRecords': {f: fsha(os.path.join(SP, f)) for f in ('AUDIT_H.json', 'ACCEPT_H.json', 'PILOT_PROTECTED_after_H.json', 'DIAG_H_RING1_vs_S11.json', 's_run_pilot_H.log')},
       'protectedAfterH': {'pass': PR['pass'], 'unionFiles': PR['unionFiles'], 'unionManifestSHA256': PR['unionManifestSHA256'], 'unchangedSincePre': PR.get('unchangedSincePrevious')},
       'nextRequires': 'independent scientific review; any change (for example a ring-edge discretization control) is a design amendment needing a new preregistration, readiness and release; no FEM, GO, STATE, S13'}
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print(res['status'], 'budget', res['meshBudget'])
