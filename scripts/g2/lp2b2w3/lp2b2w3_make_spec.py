"""LP2-B2.1-WP3-PREP: write the W3 preparation specification matlab/g2/lp2b2w3/G2_LP2B2_1_W3_PREP_SPEC.json (input of g2_lp2b2w3_reproduce and of
the readiness). Every value is COPIED from an accepted record and cross-checked; nothing is searched or tuned:
 - order and frozen candidates: the v2 readiness (wp0.freeze, Issue #85 order)
 - parent STATE / TERMINAL pins: the frozen record; soft2 parent = the corrected Issue #87 value 77f0916d...a51c1a (Issue #85 transcription with
   63 hex digits preserved as a disclosure)
 - controls: the v2b readiness pilot controls with the two accepted amendments only: Hgrad 1.12 -> 1.10 (R4A gradation design, used by E3 and
   E4) and the boundary Hedges ring 1.75 (R3A) / hole 0.31 (R5A); each value is asserted equal to the E4 arm record (exterior summary controls,
   ringHedge_mm, holeHedge_mm, seedSpacing_mm)
 - paired-bank seed spacing: SeedSpacing_mm 0.40 EXPLICIT (the exterior falls back to Hedge_mm = 0.45 when it is omitted; the two are distinct)
usage: python -I lp2b2w3_make_spec.py <execRepo> <out.json>"""
import hashlib, json, os, sys
R, OUT = sys.argv[1:3]
P = lambda *a: os.path.join(R, *a); J = lambda p: json.load(open(p, encoding='utf-8')); fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
V2 = 'matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json'; V2B = 'matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json'; E4R = 'matlab/g2/lp2b2v2d/G2_LP2B2_1_V2D_E4_READINESS.json'
GR = 'matlab/g2/lp2b2v2c/G2_LP2B2_1_GRADATION_DESIGN.json'; BC = 'matlab/g2/lp2b2v2d/G2_LP2B2_1_BOUNDARY_CONTRACT.json'
pv2, pv2b, pe4 = J(P(*V2.split('/'))), J(P(*V2B.split('/'))), J(P(*E4R.split('/')))
E4 = J(P('outputs', 'g2_lp2b2_1_v2', 'experiment_v2d_e4', 'E4', 'ARM.json')); s4 = E4['exterior']['summary']; c4 = s4['controls']
F = J(P(*pv2['wp0']['freeze']['record']['path'].split('/')))
assert fsha(P(*pv2['wp0']['freeze']['record']['path'].split('/'))) == pv2['wp0']['freeze']['record']['sha256']
op = dict(pv2b['pilot']['controls']); assert op['Hgrad'] == 1.12 and op['SeedSpacing_mm'] == 0.4 and op['Hedge_mm'] == 0.45
op['Hgrad'] = 1.1; op['RingHedge_mm'] = pe4['ringHedge_mm']; op['HoleHedge_mm'] = pe4['holeHedge_mm']
assert (op['Hgrad'], op['RingHedge_mm'], op['HoleHedge_mm']) == (c4['Hgrad'], s4['ringHedge_mm'], s4['holeHedge_mm']) == (1.1, 1.75, 0.31)
assert (op['Hmin_mm'], op['Hmax_mm'], op['Hedge_mm'], op['GuideHface_mm'], op['TipGuideHface_mm'], op['EnvelopeHface_mm']) == \
       (c4['Hmin_mm'], c4['Hmax_mm'], c4['lipHedge_mm'], c4['guideHface_mm'], c4['tipGuideHface_mm'], c4['envelopeHface_mm']) == (0.12, 6, 0.45, 1.5, 1.5, 1.5)
assert op['SeedSpacing_mm'] == s4['seedSpacing_mm'] == 0.4 and op['ChannelHalfWidth_mm'] == s4['channelHalfWidth_mm'] == 0.02 and op['MaxT3Elements'] == 40000
order = pv2b['pilot']['order']; assert order == ['H', 'stiff13', 'soft2', 'soft1'] == F['order']
pins = {c: {'state': F['cases'][c]['stateSHA256'], 'terminal': F['cases'][c]['terminalSHA256']} for c in order}
assert pins['soft2']['state'] == pv2['wp0']['soft2ParentSHA256'] == '77f0916df6b2d8f42c007836ab163065c0bebaecd94f333ac7fb0fb791d51c1a'
spec = {'schema': 'NewMetacomp.G2.LP2B2_1.W3PrepSpec.v1', 'scope': 'WP3 preparation only: analytic reproduction, static gates and synthetic non-meshing controls; NO S12 CAD, NO mesh, NO FEM',
        'authority': {'authorization': 'https://github.com/mfs9697/NewMetacomp/pull/86#issuecomment-7302904926', 'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6126198385',
                      'startHead': 'ab1bba443f4426d38f9eced3f86c3e4df96c8209', 'issues': ['https://github.com/mfs9697/NewMetacomp/issues/85', 'https://github.com/mfs9697/NewMetacomp/issues/87']},
        'order': order, 'parentPins': pins,
        'soft2PinDisclosure': {'issue85Transcription63hex': F['cases']['soft2']['parentPinIssue'], 'correctedIssue87': pins['soft2']['state']},
        'controls': op,
        'controlsProvenance': {'base': {'path': V2B, 'sha256': fsha(P(*V2B.split('/'))), 'field': 'pilot.controls'},
                               'amendments': {'Hgrad': {'from': 1.12, 'to': 1.1, 'record': {'path': GR, 'sha256': fsha(P(*GR.split('/')))}},
                                              'RingHedge_mm': {'value': 1.75, 'record': {'path': E4R, 'sha256': fsha(P(*E4R.split('/')))}},
                                              'HoleHedge_mm': {'value': 0.31, 'record': {'path': BC, 'sha256': fsha(P(*BC.split('/')))}}},
                               'equalToE4ArmRecord': True},
        'seedSpacing': {'nominal_mm': 0.4, 'rule': 'm_k = ceil(L_k/0.40 - 1e-9) common parametric stations on both banks, analytic envelope / guide crossings, common-index forced replacement (inherited LP2-A2 / LP2-B1 paired seeding)',
                        'qualified': 'LP2-B1 geometry (0.40 mm selected 19/19) and every later accepted state; E4 summary.seedSpacing_mm = 0.4',
                        'notLipHedge': 'Hedge_mm (lip) = 0.45 mm is a mesher edge target; the exterior uses Hedge_mm as seed spacing ONLY if SeedSpacing_mm is omitted, so 0.40 is passed explicitly and bound in both records'},
        'sources': {'v2Readiness': {'path': V2, 'sha256': fsha(P(*V2.split('/')))}, 'v2bReadiness': {'path': V2B, 'sha256': fsha(P(*V2B.split('/')))},
                    'e4Readiness': {'path': E4R, 'sha256': fsha(P(*E4R.split('/')))}, 'freeze': pv2['wp0']['freeze']['record']}}
assert not os.path.exists(OUT), OUT
json.dump(spec, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print('W3 SPEC', fsha(OUT))
