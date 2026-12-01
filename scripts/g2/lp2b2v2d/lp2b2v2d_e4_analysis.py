"""LP2-B2.1-WP2-R5B read-only E4 scientific assessment (numpy; existing exports and records only; no MATLAB, CAD or mesh). E4 against the
historical E3 (same fixture and Hgrad, 156-gon holes) and the accepted S11 soft1 parent:
 polygons      hole and ring vertex sets against the actual parent STATE polygons (count, cyclic max component difference, bitwise), segments per quadrant
 areas         discretized void (hole polygon) and annulus (owner = ring k) areas against the parent polygons and the exact circles
 quality       global and near-hole (3 mm band) edge-neighbour ratio and minimum angle; region tails as R4A / R4B (crack-wake bands, ring zone, near tip)
 cost          T3, T6 nodes, estimated DOF, peak working set, join and meshing time
 preservation  protected block and integration domains, phase owners (audit records)
usage: python -P lp2b2v2d_e4_analysis.py <execRepo> <scratchR5bDir> <out.json>"""
import json, math, os, sys
import numpy as np
R, SD, OUT = sys.argv[1:4]
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RR, RH = 19.05, 6.35
O = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2'); J = lambda p: json.load(open(p, encoding='utf-8'))
A3X = os.path.join(O, 'interface_audit_v2c'); IDX = J(os.path.join(A3X, 'INTERFACE_EXPORT_INDEX.json')); fs = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}
rdS = lambda n: np.fromfile(os.path.join(A3X, 'S11_soft1', fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
PH = [rdS(f'stateHole{k + 1}') for k in range(3)]; PR = [rdS(f'stateRing{k + 1}') for k in range(3)]
def ldx(d):
    f = {x['file'][:-4]: x for x in J(os.path.join(d, 'RAW_INDEX.json'))}
    rd = lambda n: np.fromfile(os.path.join(d, f[n]['file']), dtype='<f8').reshape([int(s) for s in f[n]['shape']], order='F')
    return rd('X3'), rd('T3').astype(int) - 1, rd('crackPolyline'), rd('owner').ravel().astype(int)
def lds():
    return rdS('X3'), rdS('T3').astype(int) - 1, rdS('crackPolyline'), rdS('annulusOf').ravel().astype(int)
def seg_dist(p, P):
    best = np.full(len(p), np.inf)
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; w = b - a; l = np.clip(((p - a) @ w) / (w @ w), 0, 1); best = np.minimum(best, np.linalg.norm(p - (a + l[:, None] * w), axis=1))
    return best
oc = lambda Q, c: Q[np.argsort(np.mod(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]), 2 * np.pi))]
parea = lambda Q: 0.5 * abs(float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])))
def analyse(X, T, P, own):
    tip = P[-1]; n3, ne = len(X), len(T)
    L = np.stack([np.linalg.norm(X[T[:, 1]] - X[T[:, 0]], axis=1), np.linalg.norm(X[T[:, 2]] - X[T[:, 1]], axis=1), np.linalg.norm(X[T[:, 0]] - X[T[:, 2]], axis=1)], axis=1); h = L.max(axis=1)
    a = X[T[:, 1]] - X[T[:, 0]]; b = X[T[:, 2]] - X[T[:, 0]]; A = 0.5 * (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
    mn = np.full(ne, 180.0)
    for i in range(3):
        u = X[T[:, (i + 1) % 3]] - X[T[:, i]]; v = X[T[:, (i + 2) % 3]] - X[T[:, i]]
        mn = np.minimum(mn, np.degrees(np.arccos(np.clip((u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1), -1, 1))))
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1); ow = np.tile(np.arange(ne), 3)
    key = E[:, 0].astype(np.int64) * (n3 + 1) + E[:, 1]; o = np.argsort(key, kind='stable'); ks = key[o]; dup = np.where(ks[1:] == ks[:-1])[0]
    pa, pb = ow[o][dup], ow[o][dup + 1]; ev = E[o][dup]; ratio = np.maximum(h[pa] / h[pb], h[pb] / h[pa]); mid = 0.5 * (X[ev[:, 0]] + X[ev[:, 1]])
    dC = seg_dist(mid, P); dT = np.linalg.norm(mid - tip, axis=1); dR = np.min(np.abs(np.linalg.norm(mid[:, None, :] - CEN[None], axis=2) - RR), axis=1); blk = (pa < 2916) & (pb < 2916)
    dH = np.min(np.linalg.norm(mid[:, None, :] - CEN[None], axis=2), axis=1) - RH
    reg = np.full(len(ratio), 'farExterior', dtype=object)
    for lo, hi in ((10, 15), (8, 10), (6, 8), (4, 6), (2, 4), (0, 2)):
        reg[(dC >= lo) & (dC < hi)] = f'wake_{lo}_{hi}mm'
    reg[dR < 5] = 'ringZone'; reg[dT < 15] = 'nearTip'; reg[blk] = 'block'
    tails = {rg: {'pairs': int((reg == rg).sum()), 'max': float(ratio[reg == rg].max()), **{f'above{t}': int((ratio[reg == rg] > t).sum()) for t in (1.4, 1.5, 1.6, 1.7, 1.8)}} for rg in sorted(set(reg))}
    g = (X[T[:, 0]] + X[T[:, 1]] + X[T[:, 2]]) / 3; dg = np.min(np.linalg.norm(g[:, None, :] - CEN[None], axis=2), axis=1) - RH; nearE = dg < 3; nearP = dH < 3
    hist = {f'{lo:.2f}-{lo + 0.05:.2f}': int(((ratio[~blk] >= lo) & (ratio[~blk] < lo + 0.05)).sum()) for lo in np.round(np.arange(1.0, 1.9, 0.05), 2)}
    wake = {f'wake_{lo}_{hi}mm': [float(np.quantile(ratio[(reg == f'wake_{lo}_{hi}mm')], q)) for q in (0.5, 0.9, 0.99, 1.0)] for lo, hi in ((0, 2), (2, 4), (4, 6), (6, 8), (8, 10), (10, 15)) if np.any(reg == f'wake_{lo}_{hi}mm')}
    top = []
    for k in np.argsort(-np.where(blk, 0, ratio))[:3]:
        top.append({'ratio': float(ratio[k]), 'midpoint_mm': mid[k].tolist(), 'distPolyline_mm': float(dC[k]), 'region': reg[k]})
    polys = {}; areas = {}
    for name, rad, par in (('ring', RR, PR), ('hole', RH, PH)):
        per = []
        for k, c in enumerate(CEN):
            v = np.where(np.abs(np.linalg.norm(X - c, axis=1) - rad) <= 1e-9)[0]; Q = oc(X[v], c); Pp = oc(par[k], c); ang = np.mod(np.degrees(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0])), 360)
            q = [int(np.sum((ang > q0 + 1e-9) & (ang < q0 + 90 - 1e-9)) + 1) for q0 in (0, 90, 180, 270)]; ch = np.linalg.norm(np.roll(Q, -1, axis=0) - Q, axis=1)
            e = {'nodes': int(len(v)), 'segmentsPerQuadrant': q, 'chord_mm': [float(ch.min()), float(ch.max())], 'polygonArea_mm2': parea(Q), 'parentNodes': int(len(Pp))}
            if len(Q) == len(Pp):
                e['maxComponentDiffToParent_mm'] = float(np.max(np.abs(Q - Pp))); e['bitwiseParent'] = bool(np.array_equal(Q, Pp))
            per.append(e)
        polys[name] = per
    for k in range(3):
        areas[f'ring{k + 1}'] = {'ownedArea_mm2': float(A[own == k + 1].sum()), 'polygonAnnulus_mm2': polys['ring'][k]['polygonArea_mm2'] - polys['hole'][k]['polygonArea_mm2'],
                                 'parentAnnulus_mm2': parea(oc(PR[k], CEN[k])) - parea(oc(PH[k], CEN[k])), 'exactAnnulus_mm2': math.pi * (RR ** 2 - RH ** 2),
                                 'voidArea_mm2': polys['hole'][k]['polygonArea_mm2'], 'parentVoid_mm2': parea(oc(PH[k], CEN[k])), 'exactCircle_mm2': math.pi * RH ** 2}
    nonblk = ~blk
    return {'T3': int(ne), 'minAngle_deg': float(mn.min()), 'maxRatioExterior': float(ratio[nonblk].max()), **{f'exteriorAbove{t}': int((ratio[nonblk] > t).sum()) for t in (1.4, 1.5, 1.6, 1.7, 1.8)},
            'nearHole3mm': {'T3': int(nearE.sum()), 'maxRatio': float(ratio[nearP].max()), 'minAngle_deg': float(mn[nearE].min()), 'meanLongestEdge_mm': float(h[nearE].mean())},
            'regions': tails, 'wakeQuantiles_q50_q90_q99_max': wake, 'ratioHistogramExterior': hist, 'top': top, 'polygons': polys, 'areas': areas, 'matrixArea_mm2': float(A[own == 0].sum()), 'meshArea_mm2': float(A.sum())}
e4 = analyse(*ldx(os.path.join(O, 'experiment_v2d_e4', 'E4', 'export'))); e3 = analyse(*ldx(os.path.join(O, 'experiment_v2c_e3', 'E3', 'export'))); s11 = analyse(*lds())
A4 = J(os.path.join(O, 'experiment_v2d_e4', 'E4', 'ARM.json')); K4 = J(os.path.join(O, 'experiment_v2d_e4', 'E4_driver', 'ARM_CALLS.json'))
A3 = J(os.path.join(O, 'experiment_v2c_e3', 'E3', 'ARM.json')); K3 = J(os.path.join(O, 'experiment_v2c_e3', 'E3_driver', 'ARM_CALLS.json'))
AU4 = J(os.path.join(SD, 'AUDIT_E4.json')); AU3 = J(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r4b', 'post', 'AUDIT_E3.json'))
V4 = J(os.path.join(SD, 'VERIFY_E4.json')); H4 = J(os.path.join(SD, 'HOLE_VERIFY_E4.json'))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E4Analysis.v1', 'E4': e4, 'E3': e3, 'S11_soft1': s11,
       'cost': {k: {'T3': x['T3'], 'T6nodes': a.get('T6nodes'), 'estimatedDOF': au['info']['quality'].get('estimatedDOF'), 'peakWorkingSet_GiB': kk.get('peakWorkingSet_GiB'), 'joinSeconds': a.get('joinSeconds'),
                     'nativeMeshingSeconds': a['exterior']['summary'].get('nativeMeshingSeconds'), 'driverWall_s': kk.get('wall_s')} for k, x, a, kk, au in (('E4', e4, A4, K4, AU4), ('E3', e3, A3, K3, AU3))},
       'quality': {'E4': AU4['info']['quality'], 'E3': AU3['info']['quality']},
       'verifiers': {'interface': {'chords': V4['info']['chords'], 'maxComponentDiff_mm': V4['info']['maxComponentDiff_mm'], 'bitwise': V4['info']['bitwise']},
                     'holes': {'chords': H4['info']['chords'], 'maxComponentDiff_mm': H4['info']['maxComponentDiff_mm'], 'bitwise': H4['info']['bitwise'], 'midsideMax_mm': H4['info']['midsideMax_mm']}},
       'preservation': {'blockE4': AU4['info']['block'], 'integrationE4': {k: (v['trianglesIntersectingDisk'], v['pass']) for k, v in AU4['info']['integration'].items()},
                        'integrationE3': {k: (v['trianglesIntersectingDisk'], v['pass']) for k, v in AU3['info']['integration'].items()}, 'phaseE4': AU4['info']['phase'], 'ringsAuditE4': AU4['info']['rings']},
       'matlabE4': {'applicable64Failed': A4['applicable64Failed'], 'failedChecks': A4['failedChecks'], 'joinPass': A4['joinPass'], 'stage': A4['stage']}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for nm, r in (('S11', s11), ('E3', e3), ('E4', e4)):
    print(nm, 'T3', r['T3'], 'minAng %.2f' % r['minAngle_deg'], 'maxExt %.4f' % r['maxRatioExterior'], '>1.5', r['exteriorAbove1.5'], 'nearHole', {k: round(v, 4) for k, v in r['nearHole3mm'].items()},
          'top', r['top'][0]['region'], round(r['top'][0]['distPolyline_mm'], 2))
    print('   holes', [(b['nodes'], b['segmentsPerQuadrant'], b.get('maxComponentDiffToParent_mm')) for b in r['polygons']['hole']], 'rings', [(b['nodes'], b.get('maxComponentDiffToParent_mm')) for b in r['polygons']['ring']])
    print('   areas ring1', {k: round(v, 6) for k, v in r['areas']['ring1'].items()})
print('cost', res['cost'])
