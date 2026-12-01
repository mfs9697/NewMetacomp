"""Write matlab/g2/lp2b2v2c/G2_LP2B2_1_GRADATION_DESIGN.json: the R4A gradation DESIGN RECORD (read-only investigation result, strategy
evaluation, recommendation, E3 preregistration pins). It releases nothing.
usage: python -I lp2b2v2c_make_gradation_design.py <execRepo> <scratchR4aDir> <out.json>"""
import hashlib, json, math, os, sys
R, SD, OUT = sys.argv[1:4]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); P = lambda r: os.path.join(R, *r.split('/')); pin = lambda r: {'path': r, 'sha256': fsha(P(r))}; J = lambda p: json.load(open(p, encoding='utf-8'))
G = J(os.path.join(SD, 'GRADATION_AUDIT.json')); ST = J(os.path.join(SD, 'E3_ACCEPT_SELFTEST.json')); SS = J(P('outputs/g2_lp2b2_1_v2/gradation_r4a_static/E3_STATIC.json'))
assert ST['allAsExpected'] and SS['pass']
M = G['meshes']; names = list(M)
ext = {n: max(v['max'] for k, v in M[n]['regions'].items() if k != 'block') for n in names}
band = {n: {k: M[n]['regions'][k] for k in ('wake_6_8mm', 'wake_8_10mm', 'farExterior', 'nearTip', 'ringZone')} for n in names}
rate = lambda q: 1000 * q['above1.5'] / q['pairs']
e2 = M['E2']['topPairs'][0]['decomposition']; scaled = math.exp(e2['sizeTerm_0p5lnAreaRatio'] * (0.10 / 0.12) + e2['shapeTerm_lnShapeRatio'])
d = {'schema': 'NewMetacomp.G2.LP2B2_1.GradationDesign.v1', 'status': 'GRADATION_DESIGN_READY_E3_NOT_RELEASED',
 'authority': {'assignment': 'LP2-B2.1-WP2-R4A Global Mesh-Gradation Investigation (pasted verbatim, r4a/DESIGN_ASSIGNMENT.md)', 'sha256': fsha(os.path.join(SD, 'DESIGN_ASSIGNMENT.md')),
               'startHead': 'f6be128365b7663cebbc9bc4af84a3905c7c2740', 'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103066882'},
 'preserved': {'hold': 'HOLD_LP2B2_1_V2C_E2_GLOBAL_NEIGHBOR_RATIO', 'accepted': 'E0 CAD feasibility, E1 defect reproduction, E2 interface preservation (soft1 S11 only)', 'protectedFiles': 1572, 'archives': 24,
               'consumed': 3, 'criteriaUnchanged': 'the 1.8 edge-neighbour criterion, the 64 S12 checks, I1-I5, exact circular interface subdivision'},
 'audit': {'record': 'r4a/GRADATION_AUDIT.json', 'sha256': fsha(os.path.join(SD, 'GRADATION_AUDIT.json')), 'script': pin('scripts/g2/lp2b2v2c/lp2b2v2c_gradation_audit.py'),
           'metric': G['metric'], 'meshes': names, 'E1E2criticalSeparation_mm': G['E1E2criticalSeparation_mm']},
 'demonstrated': [
   'in all seven meshes (four accepted S11 parents, H S12, E1, E2) the largest EXTERIOR edge-neighbour ratio lies in the crack-wake band 6-10 mm from the crack polyline: ' + ', '.join(f'{n} {ext[n]:.3f}' for n in names),
   'pairs above 1.5 per 1000 pairs: band 6-8 mm ' + ', '.join(f"{n} {rate(band[n]['wake_6_8mm']):.1f}" for n in names) + '; band 8-10 mm ' + ', '.join(f"{n} {rate(band[n]['wake_8_10mm']):.1f}" for n in names)
     + '; far exterior <= ' + f"{max(rate(band[n]['farExterior']) for n in names):.2f}" + '; near tip and ring zones 0',
   'the E1 and E2 maxima are 1.116 mm apart (6.77 and 6.50 mm from the polyline); E2 has one pair above 1.7 (1.8703), the next 1.66; the tails above 1.5 are equal (14 / 14)',
   'the wake size profile (median longest edge) grows about 0.2 mm per mm up to 6 mm and steepens to about 0.3 mm per mm between 6.5 and 7.5 mm in every mesh, where the elevated ratios cluster',
   'the critical ratios are dominated by element size (0.5 ln of the area ratio: 57-78 percent of ln ratio) with a 22-43 percent shape contribution; the large partner is a coarse exterior triangle (h 2.56-3.33 mm) next to the graded wake (h 1.37-1.92 mm)',
   'the protected block pairs (max 1.592) are identical in all meshes and below 1.8; the ring-zone maxima (<= 1.494) are unaffected by the v2c subdivision'],
 'hypotheses': ['the wake band is where the mesher grading front from the crack lips (seeded at 0.4 mm) meets the coarse exterior; the internal mechanism of the PDE Toolbox mesher is not observed',
                'a smaller growth rate reduces the size term of the critical ratios roughly in proportion to (Hgrad - 1): an E2-like pair would move from 1.870 to about %.3f; the shape term and the triangulation itself may change, so the outcome is not guaranteed' % scaled],
 'sizeFieldModel': {'form': 'h(x;g) = kappa * min(Hmax, min_f(h_f + (g - 1) d_f / c)), features: crack lips 0.4, holes 0.2327, collar rim 0.3238, Hface 1.5 regions',
                    'fitted': {n: {k: M[n]['modelFitted'][k] for k in ('c', 'kappa', 'rmsLogError', 'logCorrelation')} for n in names},
                    'predictedT3': {n: M[n]['modelFitted']['predictedT3'] for n in names}, 'note': 'counts scale as the squared ratio of model sizes (calibration-independent); block rows fixed'},
 'strategies': {
  'A_Hgrad_1p10': {'globalRatioEffect': 'size term of graded pairs reduced by about 1/6; tail outcome to be tested (not guaranteed)', 'interfaceRisk': 'low: ring faces keep Hface 1.5 and the sub-arcs Hedge 1.75; I1-I5 detect any change',
                   'protectedBlock': 'unaffected (built separately by the vendor block; join and B_* checks verify)',
                   'expectedT3': {n: M[n]['modelFitted']['predictedT3']['1.1'] for n in names}, 'expectedDOF_approx': {n: int(4.07 * M[n]['modelFitted']['predictedT3']['1.1']) for n in names},
                   'budget40000': 'compatible (about 33.5k-34.9k, margin about 13 percent)', 'reproducibility': 'one global parameter, independent of coordinates; applies identically to every candidate and later trajectory',
                   'verdict': 'RECOMMENDED'},
  'A_Hgrad_1p08': {'globalRatioEffect': 'size term reduced by about 1/3', 'expectedT3': {n: M[n]['modelFitted']['predictedT3']['1.08'] for n in names},
                   'budget40000': 'NOT compatible: about 39.9k (E2) to 41.8k (H S12, S11 parents), i.e. at or above the 40,000 limit with no margin', 'verdict': 'REJECTED (element budget)'},
  'B_localConstrainedQuality': {'description': 'deterministic post-mesh improvement restricted to exterior elements (e.g. longest-edge bisection of the larger element of every violating pair, local flips / smoothing), with ring, hole, lip, rim and protected-block nodes fixed',
                   'globalRatioEffect': 'could enforce <= 1.8 by construction if the algorithm is proven', 'interfaceRisk': 'controlled only if every interface and block node is fixed and re-verified',
                   'costs': 'a new algorithm that changes mesher output: T6 midsides, bank pairing, nodal q, phase map and all 64 checks must be re-qualified; cascading refinement and min-angle effects; separate authorization required',
                   'budget40000': 'small increase', 'reproducibility': 'deterministic, but must be qualified for every trajectory', 'verdict': 'NOT RECOMMENDED now (higher risk and qualification cost than A)'},
  'rejectedPatch': 'no refinement patch tied to the observed coordinates of the failed pair (it would not transfer to other trajectories)'},
 'recommendation': {'strategy': 'A', 'Hgrad': 1.10, 'justification': ['the vulnerable region is a systematic graded crack-wake band, so a global gradation parameter addresses it everywhere without coordinates',
                    'Hgrad 1.08 exceeds the 40,000-element budget by the fitted model, 1.10 leaves about 13 percent margin', 'one parameter, no new algorithm, interface and block untouched; the 1.8 criterion is not relaxed',
                    'success is NOT assumed: E3 is a single positive control'], 'e3Readiness': pin('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json')},
 'e3Qualification': {'acceptSelftest': {'record': 'r4a/E3_ACCEPT_SELFTEST.json', 'sha256': fsha(os.path.join(SD, 'E3_ACCEPT_SELFTEST.json')), 'cases': len(ST['cases']), 'allAsExpected': ST['allAsExpected']},
                     'static': pin('outputs/g2_lp2b2_1_v2/gradation_r4a_static/E3_STATIC.json'), 'derivation': pin('scripts/g2/lp2b2v2c/lp2b2v2c_derive_e3.py'),
                     'sourceDiffs': 'docs/research/G2_LP2B2_1_evidence/r4a/E3_SOURCE_DIFFS.md'},
 'budget': {'consumed': 3, 'cap': 4, 'e3': 1, 'campaignAfterE3': 'a full four-candidate S12 campaign would need a cumulative cap of at least 8 (separate investigator decision)'},
 'stop': 'REVIEW_STOP_LP2B2_1_GRADATION_DESIGN_READY', 'meshesGenerated': 0, 'cadBuilds': 0, 'physicalSolves': 0}
assert not os.path.exists(OUT), OUT
json.dump(d, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print(d['status'], 'scaled E2-like ratio %.3f' % scaled); print(json.dumps(d['demonstrated'][:2], ensure_ascii=False)[:900])
