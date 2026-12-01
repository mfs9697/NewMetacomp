"""Write matlab/g2/lp2b2/G2_LP2B2_1_PREREG_v1.json: the WP1 design record of LP2-B2.1 (parameters, family rule, construction, design gates,
pilot controls, checks, legacy-gate predictions, stop rules, pins) and its outcome. Reads the exec clone; writes one file (never overwrites).
The inherited mesh controls are CONFIRMED from the source of the unchanged g2_lp2a2_exterior_mesh (inputParser defaults) and the S11 policy.
usage: python -I lp2b2_make_prereg.py <execRepo> <designRecords.json> <designIndependent.json> <testsJson> <out.json>"""
import hashlib, json, os, re, sys
R, DRF, DIF, TJ, OUT = sys.argv[1:6]


def fsha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


P = lambda r: os.path.join(R, *r.split('/'))
pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
DR = json.load(open(DRF, encoding='utf-8')); DI = json.load(open(DIF, encoding='utf-8')); TS = json.load(open(TJ, encoding='utf-8'))
src = open(P('matlab/g2/lp2a2/g2_lp2a2_exterior_mesh.m'), encoding='utf-8').read()
dflt = {k: float(re.search(r"addParameter\(ip,'%s',([0-9.]+)," % k, src).group(1)) for k in ('Hmin_mm', 'Hmax_mm', 'Hgrad', 'Hedge_mm', 'GuideHface_mm', 'TipGuideHface_mm', 'ChannelHalfWidth_mm', 'RimRadius_mm', 'MaxT3Elements')}
s11 = json.load(open(P('matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json'), encoding='utf-8'))['meshFamily']
controls = {'Hmin_mm': 0.12, 'Hmax_mm': 6, 'Hgrad': 1.12, 'Hedge_mm': 0.45, 'GuideHface_mm': 1.5, 'TipGuideHface_mm': 1.5, 'EnvelopeHface_mm': 1.5,
            'SeedSpacing_mm': 0.40, 'MaxT3Elements': 40000, 'BottomVertices_mm': [25.4, 482.6], 'TopVertices_mm': 254, 'MaxArcSpan_rad': 1.5707963267948966}
confirmed = (dflt['Hmin_mm'] == 0.12 and dflt['Hmax_mm'] == 6 and dflt['Hgrad'] == 1.12 and dflt['Hedge_mm'] == 0.45 and dflt['GuideHface_mm'] == 1.5
             and dflt['TipGuideHface_mm'] == 1.5 and dflt['MaxT3Elements'] == 40000 and s11['seedSpacing_mm'] == 0.4
             and s11['ExteriorOptions']['TipGuideHface_mm'] == 1.5 and s11['ExteriorOptions']['MaxT3Elements'] == 40000
             and s11['ExteriorOptions']['BottomVertices_mm'] == [25.4, 482.6] and s11['ExteriorOptions']['TopVertices_mm'] == 254)
blockNames = ['A1_layout', 'A2_frame', 'A3_collarOuter', 'A4_innerRing', 'A5_collarTopology', 'A6_kernel', 'A7_blockT6', 'A8_nodalQ', 'A9_qActive', 'A10_banks',
              'X1_blockTopology', 'X2_blockLocal', 'X3_blockT6Local', 'X4_qRows', 'X5_qLocal', 'X6_nearTipBanks']
checkNames = (['Q01_independentAgreesWithJoin', 'Q02_join13', 'Q03_minAngleAtLeast20', 'Q04_maxNeighborRatioAtMost1p8', 'Q05_allAreasPositive', 'Q06_noNonmanifoldEdges',
               'Q07_eulerMinus2', 'Q08_fourBoundaryLoops', 'Q09_allQAnnuliInsideCore', 'Q10_exactPolylineTangent', 'Q11_T3Budget']
              + ['B_' + b for b in blockNames] + ['B_nearTipStations57']
              + ['A01_pairingP1toP10', 'A02_auditorAllButLegacyG10', 'A03_stateAdapter', 'A04_phaseAuditProtectedCollar', 'A05_ownerReMap', 'A06_chords76',
                 'A07_phase_positiveAreas', 'A08_phase_ringAnnuliTiled', 'A09_phase_totalArea', 'A10_phase_activeAreaEqualsActiveAnnuli', 'A11_phase_counts', 'A12_physicalClearance']
              + ['L01_legacyAuditorK9AsPredicted', 'L02_legacyPhase15AsPredicted', 'L03_legacyPhaseCopyEqualsInherited', 'L04_legacyClearanceTipGuideAsPredicted', 'L05_legacyClassificationAsFrozen']
              + ['E01_designGatesPass', 'E02_cadExactPartition', 'E03_fiveFacesIdentified', 'E04_oneEnvelopeCrossingPair', 'E05_hface1p5EnvelopeAndRings',
                 'E06_noMaterialOwnerFromEnvelope', 'E07_qSupportOwnerFree', 'E08_bothOriginalRegionsInRefinedFaces'])
order = ['H', 'stiff13', 'soft2', 'soft1']
FZ = 'outputs/g2_lp2b2_1_v1/wp0_freeze_v1'
Fr = json.load(open(P(FZ + '/S12_CANDIDATES.json'), encoding='utf-8'))
designRecords, predictions = {}, {}
for c in order:
    d = DR['cases'][c]; i = d['info']
    designRecords[c] = {'family': d['family'], 'pass': d['pass'], 'failedGates': d['failedGates'], 'gateNames': sorted(d['gates']),
                        'envelopeArea_mm2': i['envelopeArea_mm2'], 'minJoinDistance_mm': i['minJoinDistance_mm'],
                        'crossingToPolylineVertex_mm': i['crossingToPolylineVertex_mm'], 'crossingStations_mm': i['crossingStations_mm'],
                        'predictedMismatch_mm': i['predictedMismatch_mm'], 'additionalRefinedArea_mm2': i['additionalRefinedArea_mm2'],
                        'additionalT3Estimate': i['additionalT3Estimate'], 'otherRingMargins_mm': i['otherRingMargins_mm'], 'plateMargins_mm': i['plateMargins_mm']}
    pr = d['predictions']
    predictions[c] = {'K9': pr['K9_tip15_vs_3R'], 'clearanceHoldTipGuide': pr['clearanceHoldTipGuide'], 'legacyClassification': Fr['cases'][c]['legacy']['classification'],
                      'legacyPhase15Pass_ifRingPolygonsUnchanged': pr['legacyOwnerFree15_pass_ifPolygonsUnchanged'],
                      'ring1VerticesWithin15mm_parentPolygon': pr['ring1VerticesWithin15mm_parentPolygon'], 'guardGap_mm': pr['guardGap_mm']}
allD13 = all(DR['cases'][c]['failedGates'] == ['D13_crossingAwayFromPolylineVertices'] for c in order)
lp2b2 = sorted(f for f in os.listdir(P('matlab/g2/lp2b2')) if f.endswith('.m'))
digest = hashlib.sha256('\n'.join(f'{n} {fsha(P("matlab/g2/lp2b2/" + n))}' for n in lp2b2).encode()).hexdigest()
pre = {
 'schema': 'NewMetacomp.G2.LP2B2_1.Preregistration.v1',
 'status': 'HOLD_LP2B2_1_DESIGN' if allD13 else 'DESIGN_RECORD',
 'statusDetail': ('Design gate D13 fails for all four frozen candidates: with the provisional buffer b = 1 mm the tip arc radius r1 = 16 mm equals four '
                  '4-mm increments, so both crack banks cross the envelope boundary within 0.0011-0.0101 mm of the polyline vertex at s = 57.4 mm, below '
                  'the inherited forced-seed spacing Hmin = 0.12 mm. Per Issue #85 the analytic reason is recorded and WP2 is NOT started (no S12 CAD, no '
                  'mesh); no alternative buffer, radius or seed rule is chosen here.') if allD13 else '',
 'authority': {'issue': 'https://github.com/mfs9697/NewMetacomp/issues/85', 'acceptance': 'https://github.com/mfs9697/NewMetacomp/pull/84#pullrequestreview-6101782170',
               'startHead': '94b0f554c88bc7a61e1dc828dadbf0b5efb84c80'},
 'scope': 'geometry-only design and bounded pilot; no FEM, GO, admission, STATE, S13, B2.2, B2.3, B2.4 or merge',
 'wp0': {'freeze': {'record': pin(FZ + '/S12_CANDIDATES.json'), 'polylines': {c: pin(f'{FZ}/raw/{c}_S12_poly.f64') for c in order}},
         'issuePinNote': 'Issue #85 gives the soft2 parent SHA with 63 hex digits (one character omitted); the 64-digit record SHA 77f0916d...bebaecd... is used'},
 'wp1': {
  'parameters': DR['parameters'],
  'familyRule': 'envelope family iff the ORIGINAL 1 mm guard (g2_lp2a3_guard) fails for exactly one ring i; separated -> legacy family unchanged; two or more failing rings -> unsupported (HOLD)',
  'construction': {'envelope': 'E = conv(D(T,15) U D(c_i,19.05)) (+) D(0,b) = conv(D(T,15+b) U D(c_i,19.05+b)); boundary = ring arc (span pi+2alpha), tangent B+->A+, tip arc (span pi-2alpha), tangent A-->B-; sin(alpha) = (r2-r1)/d; nu+- = -sin(alpha) u +- cos(alpha) u_perp',
                   'cad': 'decsg of the unchanged base (polygon with paired seeds, holes, ring contours, NO tip-guide circle); the envelope boundary is inserted as exact arcs (<= 90 deg pieces) and tangent segments; the channel piece is dropped; every edge relabelled geometrically; exact Green areas; five faces identified by analytic probes',
                   'meshControls': 'Hface 1.5 on the envelope face and on the three ring faces; all other controls inherited',
                   'bankCrossings': 'analytic segment-arc / segment-segment crossings of both bank paths, paired by component and segment, forced seeds as the inherited guide crossings (mismatch <= 2w, min seed spacing >= Hmin); a crossing at a join is a HOLD'},
  'designGates': sorted(DR['cases']['H']['gates']),
  'designRecords': designRecords,
  'independentCheck': {'pass': DI['pass'], 'vertexDistance_mm': {c: DI['cases'][c]['vertexDistance_mm'] for c in order},
                       'sweepNote': 'distance of the bank crossing to the nearest polyline vertex vs r1: period 4 mm (the increment), zero near r1 = 16 and 20 mm, about 1 mm at r1 = 15 (legacy guide) and about 2 mm at r1 = 14 and 18 mm'},
  'controls': {'passed': TS['passed'], 'total': TS['total'], 'pass': TS['pass']}},
 'pilot': {'started': False, 'order': order, 'controls': controls, 'inheritedDefaults': dflt, 'inheritedControlsConfirmed': confirmed,
           'limits': {'minAngle_deg': 20, 'maxNeighborRatio': 1.8, 'maxT3': 40000, 'eulerCharacteristic': -2, 'boundaryLoops': 4},
           'blockTolerances': {'rigid_mm': 1e-09, 'analytic_mm': 1e-12, 'innerRing_mm': 1e-08, 'q_abs': 1e-14, 'node_mm': 1e-09, 'nearTip_mm': 3.3},
           'phaseAreaRelTol': 1e-10, 'nearTipStations': 57, 'reference': pin('outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/MESH.mat'),
           'checkNames': checkNames, 'checksTotal': len(checkNames), 'predictions': predictions,
           'stopRules': ['one generation per candidate; order H, stiff13, soft2, soft1; global stop at the first failed check, CAD or mesh HOLD',
                         'no threshold, buffer, seed, Hface or radius change; no fallback, retry, repair or tuning; failures diagnosed and preserved',
                         'a design gate failure is a HOLD before any CAD (HOLD_DESIGN)', 'any legacy-gate outcome different from its prediction is a HOLD']},
 'legacyGates': [
  {'id': 'L-K9', 'where': 'g2_kinked_mesh_auditor G10_kinkAdmissibilityK1toK10 (K9: dT > 15 + 3R) and g2_kink_admissibility K9', 'treatment': 'recorded unchanged; prediction exact'},
  {'id': 'L-GUARD', 'where': 'g2_lp2a3_guard 1 mm (classification)', 'treatment': 'unchanged in the legacy family; classification reproduced = frozen TERMINAL'},
  {'id': 'L-CLEAR', 'where': 'g2_lp0_clearance HOLD_TIP_GUIDE (guideRingMargin, guidePlateMargin)', 'treatment': 'recorded; every other clearance reason must be absent'},
  {'id': 'L-PHASE15', 'where': 'g2_m4b_activation_verify qSupportOwnerFree and g2_material_phase_verify tipGuideMatrixOnly with tipGuideRadius 15 (via g2_lp0_phase_audit)', 'treatment': 'recorded with the unchanged audit; the physical condition is the derived copy with the protected-collar radius 3.3 mm (q clearance >= 1 mm unchanged); reviewer decision point'}],
 'sourcePins': {'lp2b2Digest': digest, 'lp2b2Files': {n: pin('matlab/g2/lp2b2/' + n) for n in lp2b2},
                'inherited': {k: pin(v) for k, v in {'lp2a2Exterior': 'matlab/g2/lp2a2/g2_lp2a2_exterior_mesh.m', 'lp2a2Join': 'matlab/g2/lp2a2/g2_lp2a2_join.m',
                              'lp0PhaseAudit': 'matlab/g2/g2_lp0_phase_audit.m', 'kinkedAuditor': 'matlab/g2/g2_kinked_mesh_auditor.m', 'kinkedBlock': 'matlab/g2/g2_kinked_regular_block.m',
                              'kinkAdmissibility': 'matlab/g2/g2_kink_admissibility.m', 'lp0Clearance': 'matlab/g2/g2_lp0_clearance.m', 'a3Guard': 'matlab/g2/lp2a3/g2_lp2a3_guard.m',
                              'materialPolicy': 'matlab/g2/G2_MATERIAL_POLICY_v1.json', 's11Policy': 'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json'}.items()},
                'derivation': pin('scripts/g2/lp2b2/lp2b2_derive_sources.py')}}
assert not os.path.exists(OUT), OUT
json.dump(pre, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('prereg', pre['status'], 'controls confirmed', confirmed, 'checks', len(checkNames), 'lp2b2 digest', digest[:12], 'tests', TS['passed'], '/', TS['total'])
