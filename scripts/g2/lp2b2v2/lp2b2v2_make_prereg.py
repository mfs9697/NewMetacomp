"""Write matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2.json: preregistration v2 of LP2-B2.1-A1 (asymmetric envelope), committed BEFORE the
four-candidate analytic verification. Pins the v2 sources, the reused v1 sources, the frozen candidates, the reference mesh, the controls
result, the parameters, the amended design gates, the pre-CAD seed checks, the phase/clearance contract, the prospective pilot contract and
the stop rules. Reads the exec clone; writes one file (never overwrites).
usage: python -I lp2b2v2_make_prereg.py <execRepo> <controlsJson> <out.json>"""
import hashlib, json, os, sys
R, TJ, OUT = sys.argv[1:4]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
P = lambda r: os.path.join(R, *r.split('/'))
pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
TS = json.load(open(TJ, encoding='utf-8'))
dig = lambda d: hashlib.sha256('\n'.join(f'{n} {fsha(P(d + "/" + n))}' for n in sorted(x for x in os.listdir(P(d)) if x.endswith('.m'))).encode()).hexdigest()
v1 = json.load(open(P('matlab/g2/lp2b2/G2_LP2B2_1_PREREG_v1.json'), encoding='utf-8'))
order = ['H', 'stiff13', 'soft2', 'soft1']
FZ = 'outputs/g2_lp2b2_1_v1/wp0_freeze_v1'
Fr = json.load(open(P(FZ + '/S12_CANDIDATES.json'), encoding='utf-8'))
contractNames = ['C_P0_copy3p3', 'C_P1_blockMatrix', 'C_P2_qSupportMatrix', 'C_P3_ringClearance', 'C_P4_wholeElements', 'C_P5_ownerMap', 'C_P6_singleRing',
                 'C_P7_physical', 'L06_legacyStageAttribution', 'L07_legacyCopy15EqualsInherited', 'S01_actualSeedSpacingBothBanks']
pre = {
 'schema': 'NewMetacomp.G2.LP2B2_1.Preregistration.v2',
 'status': 'PREREGISTERED_V2_ANALYSIS_PENDING',
 'authority': {'issue': 'https://github.com/mfs9697/NewMetacomp/issues/87', 'designReview': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6102059572',
               'startHead': '476a380658dda0e00ad0d80b4ca847aac81a6c40', 'v1Status': v1['status'], 'v1Preregistration': pin('matlab/g2/lp2b2/G2_LP2B2_1_PREREG_v1.json')},
 'scope': 'analytic readiness only: no S12 CAD, no mesh generation, no FEM, no GO, no admission/STATE, no S13, no B2.2-B2.4, no merge; the four pilot meshes need a separate independent review and an explicit investigator release',
 'wp0': {'freeze': v1['wp0']['freeze'], 'soft2ParentSHA256': '77f0916df6b2d8f42c007836ab163065c0bebaecd94f333ac7fb0fb791d51c1a',
         'issuePinNote': 'Issue #85 transcribed the soft2 parent SHA with 63 hex digits; the record SHA above is used (accepted in review 6102059572)'},
 'wp1': {
  'decision': 'asymmetric convex hull E = conv(D(T,15) U D(c1,20.05)): tip-side buffer 0, ring-side buffer 1 mm; NOT a uniform Minkowski buffer; no 18 mm alternative, no fallback, no radius search, no seed tuning',
  'parameters': {'tipGuideRadius_mm': 15, 'tipBuffer_mm': 0, 'ringBuffer_mm': 1, 'collarMargin_mm': 1, 'minGap_mm': 1, 'minCadEdge_mm': 1.5, 'channelHalfWidth_mm': 0.02,
                 'rimRadius_mm': 3.3, 'Hmin_mm': 0.12, 'maxArcSpan_rad': 1.5707963267948966, 'plateMargin_mm': 1, 'otherRingMargin_mm': 1},
  'construction': 'g2_lp2b2v2_envelope: the unchanged v1 hull construction with r1 = rT + bT = 15, r2 = rR + bR = 20.05; validation rT, rR > 0, bT >= 0, bR > 0',
  'designGates': {
   'D03_tipGuideInsideWithBuffer': 'AMENDED: original 15 mm tip disk contained with tip buffer 0 (dist(T, boundary) - 15 >= 0)',
   'D04_ringDiskInsideWithBuffer': 'ring outer disk >= 1 mm inside (unchanged)', 'D05_ringContourToBoundaryAtLeastBuffer': 'ring circle and actual polygon >= 1 mm from the boundary (unchanged)',
   'D08_collarInsideWithBuffer': 'collar disk inside with margin >= 1 mm', 'D13_crossingAwayFromPolylineVertices': 'STRENGTHENED: both individual bank crossing stations and their mean >= Hmin from every polyline vertex',
   'others': 'D01, D02, D06, D07, D09-D12, D14-D19 unchanged from v1'},
  'seedChecks': {'function': 'g2_lp2b2v2_seedcheck -> g2_lp2b2v2_exterior_mesh(...,SeedOnly=true): the ACTUAL inherited seeding (mitred offsets, m_k = ceil(L_k/0.40), all guide and envelope crossings, common-index forced replacement, inherited mismatch <= 2w and min spacing >= Hmin HOLD), returned before decsg/CAD',
                 'required': ['inheritedSeedingPassed', 'minSpacingBothBanksAtLeastHmin', 'forcedMismatchAtMost2w', 'oneEnvelopeCrossingPair', 'noGuideCrossing',
                              'forcedAreExactCrossings', 'forcedNotAtVertex', 'stationsStrictlyOrdered', 'pairedSegments'],
                 'reported': 'actual minimum spacing and location on each bank, forced seeds, mismatch'},
  'independentCheck': 'scripts/g2/lp2b2v2/lp2b2v2_design_check.py (Python + numpy: hull, tangents, joins, containment, separations, individual crossings, a re-implementation of the inherited seeding with its minimum spacing)',
  'reviewPredictions_informative': {'meanVertexDistance_mm': [0.9960453245919112, 0.9990276311905077, 0.9958841645110255, 0.9911060808511252],
                                    'minIndividualVertexDistance_mm': [0.9952463623824883, 0.9985769836290501, 0.9950702465702008, 0.9899621555677456],
                                    'pairMismatch_mm': [0.0015979244188457642, 0.0009012951229152577, 0.00162783588164217, 0.00228785056675207],
                                    'minJoinDistance_mm': [4.4828911534070865, 4.107336780702626, 4.661401701074224, 4.742428136213272],
                                    'envelopeArea_mm2': [2189.35432759619, 2191.087564446175, 2177.7675695354965, 2198.182555359838],
                                    'note': 'independent predictions of the review; NOT acceptance targets'},
  'analysisStopRule': 'any design gate, seed check or independent disagreement (> 1e-9 mm) for any candidate -> HOLD; no alternative parameters'},
 'wp3': {'phaseContract': {
   'function': 'g2_lp2b2v2_phase_contract',
   'legacy': 'the unchanged g2_lp0_phase_audit and g2_material_phase_stage (15 mm) are evaluated and recorded with exact failed-check attribution; the derived copy at 15 mm must equal the unchanged audit; never silently passed',
   'envelopeFamily': ['P0 derived copy at the protected-collar radius 3.3 mm passes (owner oracle, conforming chords, four masks, q radii and minQClearance 1 mm unchanged, negatives)',
                      'P1 every protected-block element owner 0 and label 1 in all four masks',
                      'P2 every element with any T6 node inside any q-support outer radius owner 0 and label 1 in all four masks',
                      'P3 actual ring polygons: tip outside, dist - 3.3 >= 1 mm and dist - max q radius >= 1 mm',
                      'P4 every T6 node of block and q-support elements within 3.3 mm of the tip, none inside any ring polygon (whole elements inside the collar disk)',
                      'P5 owner map passes with 76 chords on every ring', 'P6 at most one ring fails the original 1 mm guard (multi-ring conflict fails closed)',
                      'P7 every g2_lp0_clearance reason except the legacy HOLD_TIP_GUIDE absent'],
   'statement': 'the 3.3 mm radius is a numerical applicability condition of the envelope family, not a fracture criterion and not permission to advance through an active interface; the original guard and phase audit are untouched'},
  'controls': {'result': {'passed': TS['passed'], 'total': TS['total'], 'pass': TS['pass']}, 'names': [t['name'] for t in TS['tests']],
               'awaitingPilot': 'P0-P7, L06, L07 and S01 on an ACTUAL S12 mesh can only be evaluated after a released pilot'}},
 'pilot': {'released': False, 'order': order, 'oneGenerationPerCandidate': True, 'globalStopOnFirstFailure': True,
           'controls': {**v1['pilot']['controls']}, 'limits': v1['pilot']['limits'], 'blockTolerances': v1['pilot']['blockTolerances'],
           'phaseAreaRelTol': v1['pilot']['phaseAreaRelTol'], 'nearTipStations': 57, 'reference': v1['pilot']['reference'],
           'checkNames': v1['pilot']['checkNames'] + contractNames, 'checksTotal': len(v1['pilot']['checkNames']) + len(contractNames),
           'predictions': {c: {**v1['pilot']['predictions'][c],
                               'legacyStage15FailedIfRingPolygonsUnchanged': (['tipGuideMatrixOnly'] if not v1['pilot']['predictions'][c]['legacyPhase15Pass_ifRingPolygonsUnchanged'] else []),
                               'originalGuardPass': False} for c in order},
           'invocation': 'g2_lp2b2v2_pilot with a readiness record = this preregistration + the analytic v2 design records (pr.wp1.designRecords), after release'},
 'sourcePins': {'lp2b2v2Digest': dig('matlab/g2/lp2b2v2'), 'lp2b2v2Files': {n: pin('matlab/g2/lp2b2v2/' + n) for n in sorted(os.listdir(P('matlab/g2/lp2b2v2'))) if n.endswith('.m')},
                'lp2b2v1Digest': dig('matlab/g2/lp2b2'), 'lp2b2v1Files': {n: pin('matlab/g2/lp2b2/' + n) for n in sorted(os.listdir(P('matlab/g2/lp2b2'))) if n.endswith('.m')},
                'derivation': pin('scripts/g2/lp2b2v2/lp2b2v2_derive_sources.py'), 'inherited': v1['sourcePins']['inherited'],
                'independentCheck': pin('scripts/g2/lp2b2v2/lp2b2v2_design_check.py'), 'analysisDriver': pin('matlab/g2/lp2b2v2/g2_lp2b2v2_analysis.m'),
                'controlsRecord': {'path': os.path.relpath(TJ, R).replace('\\', '/'), 'sha256': fsha(TJ)}}}
assert not os.path.exists(OUT), OUT
json.dump(pre, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('prereg v2', pre['status'], 'checks', pre['pilot']['checksTotal'], 'lp2b2v2', pre['sourcePins']['lp2b2v2Digest'][:12], 'v1', pre['sourcePins']['lp2b2v1Digest'][:12], 'controls', TS['passed'], '/', TS['total'])
