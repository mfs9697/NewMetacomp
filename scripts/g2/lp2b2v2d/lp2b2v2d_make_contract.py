"""Write matlab/g2/lp2b2v2d/G2_LP2B2_1_BOUNDARY_CONTRACT.json: the LP2-B2.1-WP2-R5A boundary-discretization contract (design record; releases
nothing). Inputs: the published boundary audit, both control records and the existing raw exports (near-hole quality of S11 soft1, E2, E3).
usage: python -P lp2b2v2d_make_contract.py <execRepo> <out.json>"""
import hashlib, json, math, os, sys
import numpy as np
R, OUT = sys.argv[1:3]
P = lambda r: os.path.join(R, *r.split('/')); fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest(); pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
EV = 'docs/research/G2_LP2B2_1_evidence/r5a/'; AU = json.load(open(P(EV + 'BOUNDARY_AUDIT.json'), encoding='utf-8'))
SC = json.load(open(P(EV + 'controls/V2D_R5A_SOFTWARE_CONTROLS.json'), encoding='utf-8')); PC = json.load(open(P(EV + 'controls/HOLE_VERIFY_CONTROLS.json'), encoding='utf-8'))
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); V2 = P('outputs/g2_lp2b2_1_v2')
def load(d, tag=None):
    if tag:
        idx = json.load(open(os.path.join(d, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8')); fs = {x['file'][:-4]: x for x in idx[tag]['files']}; base = os.path.join(d, tag)
    else:
        fs = {x['file'][:-4]: x for x in json.load(open(os.path.join(d, 'RAW_INDEX.json'), encoding='utf-8'))}; base = d
    rd = lambda n: np.fromfile(os.path.join(base, fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
    return rd('X3'), rd('T3').astype(int) - 1
def nearHole(X, T, band=3.0):
    Pt = X[T]; L = np.stack([np.linalg.norm(Pt[:, 1] - Pt[:, 0], axis=1), np.linalg.norm(Pt[:, 2] - Pt[:, 1], axis=1), np.linalg.norm(Pt[:, 0] - Pt[:, 2], axis=1)], 1); lm = L.max(1)
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); el = np.tile(np.arange(len(T)), 3); o = np.lexsort((E[:, 1], E[:, 0])); Es = E[o]
    s = np.all(Es[1:] == Es[:-1], 1); a = el[o][:-1][s]; b = el[o][1:][s]; r = np.maximum(lm[a], lm[b]) / np.minimum(lm[a], lm[b]); g = Pt.mean(1)
    mn = np.full(len(T), 180.0)
    for i in range(3):
        u = Pt[:, (i + 1) % 3] - Pt[:, i]; v = Pt[:, (i + 2) % 3] - Pt[:, i]
        mn = np.minimum(mn, np.degrees(np.arccos(np.clip((u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1), -1, 1))))
    d = np.min(np.linalg.norm(g[:, None, :] - CEN[None], axis=2), 1); near = d < 6.35 + band; pn = (d[a] < 6.35 + band) | (d[b] < 6.35 + band)
    return {'T3': int(len(T)), 'nearHoleT3': int(near.sum()), 'nearHoleMaxNeighbourRatio': float(r[pn].max()), 'nearHoleMinAngle_deg': float(mn[near].min()),
            'globalMaxNeighbourRatio': float(r.max()), 'nearHoleMeanLongestEdge_mm': float(lm[near].mean())}
NQ = {'S11_soft1': nearHole(*load(os.path.join(V2, 'interface_audit_v2c'), 'S11_soft1')), 'E2': nearHole(*load(os.path.join(V2, 'experiment_v2c', 'E2', 'export'))),
      'E3': nearHole(*load(os.path.join(V2, 'experiment_v2c_e3', 'E3', 'export')))}
M = AU['meshes']; h = lambda n: M[n]['holes'][0]
canon = AU['canonical']; s11 = h('S11_H'); e3 = h('E3')
d = {'schema': 'NewMetacomp.G2.LP2B2_1.BoundaryContract.r5a', 'status': 'DESIGN_RECORD_NOT_A_RELEASE',
 'authority': {'assignment': 'LP2-B2.1-WP2-R5A (r5a/DESIGN_ASSIGNMENT.md)', 'startHead': 'b1eac03fb7f1f2f2fe98d28939c1ad267a4d27b7', 'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6103386026'},
 'inputs': {'boundaryAudit': pin(EV + 'BOUNDARY_AUDIT.json'), 'matlabControls': pin(EV + 'controls/V2D_R5A_SOFTWARE_CONTROLS.json'), 'pythonControls': pin(EV + 'controls/HOLE_VERIFY_CONTROLS.json')},
 'disposition': {'accepted': 'E3 quality improvement on the soft1 S11 fixture (max neighbour ratio 1.678 <= 1.8)', 'retained': ['Hgrad 1.10', 'exact circular ring subdivision (v2c)', 'Hedge_ring 1.75 mm', 'asymmetric envelope', 'protected near-tip block', 'all acceptance criteria'],
                 'preserved': ['E3 HOLD (no retrospective waiver)', '1693 protected files', '26 archives', 'all historical attempts'], 'budget': '4 of 4, exhausted'},
 'holeAudit': {
   'demonstrated': {
     'canonical152': 'all 12 accepted S11 hole boundaries (4 parents x 3 holes) are ONE 152-vertex polygon relative to the hole centre: cyclically aligned max difference %.2e mm from the S11_H hole-1 reference (relative coordinates are not bitwise equal across the three centres: floating-point subtraction of different centres); each equals its own parent STATE polygon exactly (0.0 mm)' % canon['all12S11HolesSameAsS11Hhole1_maxDiff_mm'],
     'symmetry': 'the canonical polygon is D4-symmetric (reflections in x and y, rotation by 90 deg); 38 segments per quadrant; the four quadrant points are vertices (bitwise equal to c +/- R e_x, c +/- R e_y)',
     'sameInHE1E2': 'the H S12 pilot, E1 and E2 carry the same polygon on all three holes (one variant group of 21 holes)',
     'e3': 'E3 carries a 156-gon (39 per quadrant); only the 4 quadrant points coincide with the parent per quadrant (2 of 40 vertices each); it is a different polygon, not a refinement',
     'geometry152': {'chord_mm': s11['chord_mm'], 'arc_mm': canon['canonicalArcs_mm'], 'area_mm2': s11['polygonArea_mm2'], 'circleArea_mm2': s11['circleArea_mm2'], 'areaDeficit_mm2': s11['circleArea_mm2'] - s11['polygonArea_mm2'],
                     'perimeter_mm': s11['perimeter_mm'], 'maxSagitta_mm': s11['sagitta_mm'][1], 'maxRadialDeviation_mm': s11['maxRadialDeviation_mm']},
     'geometry156E3': {'chord_mm': e3['chord_mm'], 'area_mm2': e3['polygonArea_mm2'], 'areaDeficit_mm2': e3['circleArea_mm2'] - e3['polygonArea_mm2'], 'maxSagitta_mm': e3['sagitta_mm'][1]},
     'connectivity': 'every hole in every mesh: one closed cycle of boundary edges (edges of exactly one T3), T6 midsides at the chord midpoints (0 mm), adjacent elements on the solid side with the void on the right of their counter-clockwise edge, owner = ring k, no element centroid inside a hole',
     'boundaryConditions': 'holes are traction-free natural boundaries (no load or constraint on hole nodes); the pin (25.4, 0), roller (482.6, 0) and load (254, 203.2) are CAD vertices present as nodes in every mesh'},
   'provenance152': {
     'origin': 'output of the mesher under the inherited exterior controls (hole edges = the 4 decsg quadrant arcs with Hedge 0.70 x 2R sin(pi/120) = 0.2327 mm, Hgrad 1.12); reproducible as long as those controls and the surrounding size field are unchanged',
     'codifiedIn': [{'file': 'scripts/g2/lp2b2/lp2b2_candidates_check.py', 'line': 84, 'what': 'S12 candidate freeze: parent polygons valid with 76 ring / 152 hole vertices', 'introduced': '7492e1e (LP2-B2.1 WP0, 2026-11-29)'},
                    {'file': 'scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py', 'line': 100, 'what': 'independent audit hard check R_ringHoleConforming: rings [76 76 76] AND holes [152 152 152], 0 straddling T3', 'introduced': '39d7fb7 (LP2-B2.1 WP2 pilot manifest, 2026-11-29)'}],
     'countIndependentConsumers': ['g2_lp0_clearance (hole polygon validity with free vertex count; segment / point distances)', 'g2_m4b_activation_verify (hole polygon areas)',
                                   'g2_kinked_mesh_auditor G3 (>= 12 edges per pure hole loop)', 'g2_material_phase_map (on-circle tolerance, no count)', 'g2_lp0_phase_audit / g2_lp2b2_phase_audit (record STATE holePolygons, no count check)'],
     'classification': 'B: a controlled-comparison (reproducibility) invariant introduced by LP2-B2.1, not a physical-accuracy requirement',
     'physicalAccuracy': 'the 152- and 156-gons approximate the same circle to the same order: area deficits %.4f vs %.4f mm2 (relative %.1e vs %.1e), max sagitta %.2e vs %.2e mm; the difference between them is far below any mesh-convergence effect, so 152 is kept for identity with the accepted S11 parents, not for accuracy' % (
        s11['circleArea_mm2'] - s11['polygonArea_mm2'], e3['circleArea_mm2'] - e3['polygonArea_mm2'], (s11['circleArea_mm2'] - s11['polygonArea_mm2']) / s11['circleArea_mm2'], (e3['circleArea_mm2'] - e3['polygonArea_mm2']) / e3['circleArea_mm2'], s11['sagitta_mm'][1], e3['sagitta_mm'][1])}},
 'contract': [
   {'feature': 'plate outer edges (geometry)', 'class': 'A', 'control': 'CAD polygon edges', 'status': 'invariant'},
   {'feature': 'pin, roller, point load', 'class': 'A', 'control': 'extra CAD vertices; nodes present in every audited mesh', 'status': 'invariant'},
   {'feature': 'plate edge discretization', 'class': 'C', 'control': 'adaptive; quality checks only', 'evidence': {n: M[n]['plateEdgeNodes'] for n in M}, 'status': 'identical (115 / 93 / 35 / 35) in the four S11 parents, H and E1; changes with the size field in E2 (top 92) and E3 (121 / 94); no check depends on it; no equality imposed'},
   {'feature': 'hole circles (geometry, traction-free)', 'class': 'A', 'control': 'exact decsg circles R = 6.35 mm', 'status': 'invariant'},
   {'feature': 'hole boundary discretization (152-gon)', 'class': 'B', 'control': 'v2c: NONE (mesher choice) -> E3 HOLD; v2d: exact sub-arcs at the 152 parent vertices, Hedge_hole 0.31, H1-H5', 'status': 'UNCONTROLLED in v2c (demonstrated by E3); controlled in v2d (prospective, E4)'},
   {'feature': 'material interfaces (ring circles R = 19.05 mm)', 'class': 'A', 'control': 'exact circles', 'status': 'invariant'},
   {'feature': 'interface discretization (76-gon)', 'class': 'B', 'control': 'v2c exact sub-arcs at the parent vertices, Hedge_ring 1.75, I1-I5', 'status': 'controlled (demonstrated in E2, E3)'},
   {'feature': 'crack banks: paired seeds', 'class': 'B', 'control': 'explicit CAD seed vertices, pairing by seed index, lip checks, audit S', 'status': 'controlled'},
   {'feature': 'protected-block rim (65 nodes, 3.3 mm)', 'class': 'B', 'control': 'analytic CAD vertices, HOLD_RIM_*; rim nodes 65 in every audited mesh', 'status': 'controlled'},
   {'feature': 'protected near-tip block and integration domains', 'class': 'B', 'control': 'block copied, audit B and I (domains 1111, 1885, 2530, 2659 elements)', 'status': 'controlled'},
   {'feature': 'envelope boundary shape and tangent points', 'class': 'B', 'control': 'exact arcs and tangents inserted by g2_lp2b2_cad; the 4 tangent points are nodes in every envelope mesh; audit E', 'status': 'controlled (artificial, non-physical boundary)'},
   {'feature': 'envelope arc discretization', 'class': 'C', 'control': 'adaptive under EnvelopeHface 1.5; conformity checked (audit E), no count', 'status': 'adaptive; no equality imposed'},
   {'feature': 'exterior interior mesh and gradation', 'class': 'C', 'control': 'Hgrad 1.10; ratio <= 1.8, min angle >= 20 deg, T3 <= 40000', 'status': 'adaptive under the existing checks'}],
 'remainingHoldRisks': [
   {'risk': 'hole boundary count changes with the size field', 'evidence': 'demonstrated (E3: 152 -> 156)', 'mitigation': 'v2d hole subdivision + H1-H5; E4 tests it'},
   {'risk': 'the mesher subdivides some prescribed hole sub-arc despite Hedge_hole 0.31 > longest sub-arc', 'evidence': 'hypothesis; ring analogue (sub-arc / Hedge up to 0.914) held in E2 and E3; holes up to 0.911', 'mitigation': 'H1 / H3 HOLD in E4 (no repair)'},
   {'risk': 'ambiguous CAD identification of 456 short hole edges', 'evidence': 'adjacent sub-arc midpoints >= 0.12 mm apart, nearest other edge (ring) 12.7 mm', 'mitigation': 'HOLD_HOLE_CAD (152 distinct per hole, 456 total, disjoint) checked in the CAD-only arm E4CAD'},
   {'risk': 'decsg breakpoints of the hole circles not within 1e-12 mm of the parent quadrant vertices', 'evidence': 'parent quadrant vertices are bitwise c +/- R e (records); decsg values not yet observed', 'mitigation': 'subdivision checks uniqueMatches / coverage in E4CAD'},
   {'risk': 'quality change near the holes', 'evidence': 'near-hole (3 mm band) max neighbour ratio and min angle with margin in all records', 'nearHole': NQ, 'mitigation': 'Q checks; the 152 sub-arcs equal those of the accepted S11 / E2 meshes'},
   {'risk': 'element count', 'evidence': 'E3 31060 T3 with 156-gon holes; 152-gon holes remove 12 boundary nodes (expected change well below 1 %)', 'mitigation': 'T3 <= 40000 (margin about 22 %)'}],
 'notImposed': 'no equality on plate-edge, envelope-arc or interior exterior discretization (class C); only the quality checks apply',
 'design': {'version': 'v2d', 'module': 'matlab/g2/lp2b2v2d', 'subdivision': 'g2_lp2b2v2d_circle_subdivide (v2c algorithm; n0 and kind arguments; sideLabels check)', 'holeHedge_mm': 0.31,
            'identification': '152 analytic sub-arc midpoints per hole, 456 unique, disjoint from lips, rim and rings (replaces the 48-point identification)', 'holeChecks': 'H1-H5 (MATLAB g2_lp2b2v2d_hole_check; Python lp2b2v2d_hole_verify.py)',
            'noRepair': 'no node deletion, movement or repair; any defect is a HOLD', 'recommendation': 'exact parent-hole preservation (152 vertices of each actual parent polygon)'},
 'controls': {'matlab': {'pass': SC['pass'], 'allAsExpected': SC['allAsExpected'], 'subdivisionCases': len(SC['subdivide']), 'holeCheckCases': len(SC['holeCheck']), 'calls': SC['calls'], 'callGraphNoSolver': SC['callGraphNoSolver']},
              'python': {'allAsExpected': PC['allAsExpected'], 'cases': PC['count']}},
 'budget': {'consumed': 4, 'cap': 4, 'proposal': {'E4CAD': 0, 'E4': 1, 'cumulativeCap': 5}, 'ifE4Passes': 'four S12 pilots need a cumulative cap of at least 9', 'requires': 'independent review, explicit budget extension, investigator authorization'},
 'stop': 'REVIEW_STOP_LP2B2_1_BOUNDARY_CONTRACT_DESIGN_READY', 'cadBuilds': 0, 'meshesGenerated': 0, 'physicalSolves': 0}
assert not os.path.exists(OUT), OUT
json.dump(d, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('CONTRACT', d['stop'], 'nearHole', {k: (round(v['nearHoleMaxNeighbourRatio'], 3), round(v['nearHoleMinAngle_deg'], 2)) for k, v in NQ.items()})
