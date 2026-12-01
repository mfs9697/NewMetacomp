"""LP2-B2.1-WP2-R5B result record (read-only; JSON only): combines the E4CAD and E4 verdicts and the analysis into E4_RESULT.json with the stop
status. Rule (E4 manifest, frozen before E4CAD): E4_PASS only if the pinned --mesh verdict AND the frozen supplement give E4_PASS; the informative
supplement v2 (derived after E4) is reported but does not change the status.
usage: python -I lp2b2v2d_e4_result.py <scratchR5bDir> <out.json>"""
import json, os, sys
SD, OUT = sys.argv[1:3]; J = lambda n: json.load(open(os.path.join(SD, n), encoding='utf-8'))
PC = J('PINNED_E4CAD.json'); VC = J('VERIFY_E4CAD.json'); GT = J('E4_LAUNCH_GATE.json'); P4 = J('PINNED_E4.json'); S4 = J('SUPPLEMENT_E4.json'); S4v2 = J('SUPPLEMENT_E4_v2_informative.json')
AN = J('E4_ANALYSIS.json'); AU = J('AUDIT_E4.json'); G4 = J('PROTECTED_GUARD_after_E4.json')
e4pass = P4['verdict'] == 'E4_PASS' and S4['verdict'] == 'E4_PASS'
status = 'REVIEW_STOP_LP2B2_1_V2D_E4_PASS' if e4pass else ('HOLD_LP2B2_1_V2D_E4_SUPPLEMENT_CAD_BINDING_RECORD' if P4['verdict'] == 'E4_PASS' and S4['failed'] == ['s_cadBinding'] else 'HOLD_LP2B2_1_V2D_E4')
e4, e3, s11 = AN['E4'], AN['E3'], AN['S11_soft1']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E4Result.v1', 'status': status,
 'e4cad': {'pinned': PC['verdict'], 'independentVerify': VC['pass'], 'launchGate': GT['pass'], 'generations': 0},
 'e4': {'pinned': P4['verdict'], 'pinnedFailed': P4['failed'], 'supplementFrozen': S4['verdict'], 'supplementFrozenFailed': S4['failed'], 'supplementV2Informative': S4v2['verdict'], 'generations': 1},
 'budget': {'consumed': 5, 'cap': 5, 'remaining': 0},
 'holdCause': None if e4pass else {'check': 's_cadBinding (frozen supplement)', 'what': "the CAD-binding key list included summary.controls; the CAD-only E4CAD arm never records it (g2_lp2b2v2d_exterior_mesh returns for CADOnly before R.summary.controls is set), so E4 controls were compared with a missing value",
                                    'allOtherBindingKeysEqual': True, 'e4ControlsEqualE3': S4['checks'].get('s_settingsVsE3'), 'nature': 'safeguard specification defect (missing record by construction), not a geometric or mesh difference',
                                    'decision': 'independent review / investigator: accept the informative v2 re-evaluation or keep the HOLD; no retry, no new generation'},
 'demonstrated': {'holes': [p['nodes'] for p in e4['polygons']['hole']], 'rings': [p['nodes'] for p in e4['polygons']['ring']],
                  'maxDiffToParent_mm': max([p['maxComponentDiffToParent_mm'] for p in e4['polygons']['hole'] + e4['polygons']['ring']]),
                  'ringAnnulusOwned_mm2': [e4['areas'][f'ring{k}']['ownedArea_mm2'] for k in (1, 2, 3)], 'parentAnnulus_mm2': [e4['areas'][f'ring{k}']['parentAnnulus_mm2'] for k in (1, 2, 3)],
                  'T3': {'S11': s11['T3'], 'E3': e3['T3'], 'E4': e4['T3']}, 'maxRatioExterior': {'S11': s11['maxRatioExterior'], 'E3': e3['maxRatioExterior'], 'E4': e4['maxRatioExterior']},
                  'auditQuality': AU['info']['quality'], 'minAngle_deg': {'S11': s11['minAngle_deg'], 'E3': e3['minAngle_deg'], 'E4': e4['minAngle_deg']},
                  'nearHole3mm': {'S11': s11['nearHole3mm'], 'E3': e3['nearHole3mm'], 'E4': e4['nearHole3mm']}, 'cost': AN['cost'], 'protection': {'pass': G4['pass'], 'unionManifestSHA256': G4['unionManifestSHA256']}},
 'hypotheses': ['the mesher placed one segment on every prescribed hole sub-arc at Hedge 0.31 (observed here; not a general guarantee)',
                'the lower T3 and lower exterior ratio of E4 versus E3 follow from the coarser hole edge target (0.31 vs 0.2327 mm) changing the global size field; mechanism not isolated'],
 'notDone': 'no retry, tuning, fallback, repair, S12 CAD or mesh, FEM, SIF, G, GO, STATE, S13, crack extension, merge'}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
print(status, res['e4'])
