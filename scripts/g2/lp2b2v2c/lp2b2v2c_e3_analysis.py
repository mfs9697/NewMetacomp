"""LP2-B2.1-WP2-R4B read-only E3 analysis (numpy; existing exports and records only; no MATLAB, CAD or mesh). E3 against the historical E2 and the
R4A forecasts: T3 / DOF / memory versus forecast; edge-neighbour ratio maximum, location, region tails (same regions as the R4A audit), the 6-10 mm
crack-wake band, size / shape decomposition of the top pairs; hole and ring boundary node counts per decsg quadrant and segment lengths; interface,
ownership, phase areas, protected block and integration domains from the verifier and audit records.
usage: python -P lp2b2v2c_e3_analysis.py <execRepo> <scratchR4bDir> <out.json>"""
import json, math, os, sys
import numpy as np
R, SD, OUT = sys.argv[1:4]
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RR, RH = 19.05, 6.35
O = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2'); J = lambda p: json.load(open(p, encoding='utf-8'))
def ld(d):
    fs = {x['file'][:-4]: x for x in J(os.path.join(d, 'RAW_INDEX.json'))}
    rd = lambda n: np.fromfile(os.path.join(d, fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
    return rd('X3'), rd('T3').astype(int) - 1, rd('crackPolyline')
def seg_dist(p, P):
    best = np.full(len(p), np.inf)
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; w = b - a; l = np.clip(((p - a) @ w) / (w @ w), 0, 1); best = np.minimum(best, np.linalg.norm(p - (a + l[:, None] * w), axis=1))
    return best
def analyse(X, T, P):
    tip = P[-1]; n3, ne = len(X), len(T)
    L = np.stack([np.linalg.norm(X[T[:, 1]] - X[T[:, 0]], axis=1), np.linalg.norm(X[T[:, 2]] - X[T[:, 1]], axis=1), np.linalg.norm(X[T[:, 0]] - X[T[:, 2]], axis=1)], axis=1); h = L.max(axis=1)
    a = X[T[:, 1]] - X[T[:, 0]]; b = X[T[:, 2]] - X[T[:, 0]]; A = 0.5 * np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]); s = h / np.sqrt(A)
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1); own = np.tile(np.arange(ne), 3)
    key = E[:, 0].astype(np.int64) * (n3 + 1) + E[:, 1]; o = np.argsort(key, kind='stable'); ks = key[o]; dup = np.where(ks[1:] == ks[:-1])[0]
    pa, pb = own[o][dup], own[o][dup + 1]; ev = E[o][dup]; ratio = np.maximum(h[pa] / h[pb], h[pb] / h[pa]); mid = 0.5 * (X[ev[:, 0]] + X[ev[:, 1]])
    dC = seg_dist(mid, P); dT = np.linalg.norm(mid - tip, axis=1); dR = np.min(np.abs(np.linalg.norm(mid[:, None, :] - CEN[None], axis=2) - RR), axis=1); blk = (pa < 2916) & (pb < 2916)
    reg = np.full(len(ratio), 'farExterior', dtype=object)
    for lo, hi in ((10, 15), (8, 10), (6, 8), (4, 6), (2, 4), (0, 2)):
        reg[(dC >= lo) & (dC < hi)] = f'wake_{lo}_{hi}mm'
    reg[dR < 5] = 'ringZone'; reg[dT < 15] = 'nearTip'; reg[blk] = 'block'
    tails = {rg: {'pairs': int((reg == rg).sum()), 'max': float(ratio[reg == rg].max()), **{f'above{t}': int((ratio[reg == rg] > t).sum()) for t in (1.4, 1.5, 1.6, 1.7, 1.8)}} for rg in sorted(set(reg))}
    top = []
    for k in np.argsort(-np.where(blk, 0, ratio))[:5]:
        i, j = (pa[k], pb[k]) if h[pa[k]] < h[pb[k]] else (pb[k], pa[k]); lnr = math.log(ratio[k])
        top.append({'ratio': float(ratio[k]), 'midpoint_mm': mid[k].tolist(), 'distPolyline_mm': float(dC[k]), 'region': reg[k], 'hSmall_mm': float(h[i]), 'hLarge_mm': float(h[j]),
                    'sizeShare': 0.5 * math.log(A[j] / A[i]) / lnr, 'shapeShare': math.log(s[j] / s[i]) / lnr})
    bnd = {}
    for name, rad in (('ring', RR), ('hole', RH)):
        per = []
        for c in CEN:
            v = np.where(np.abs(np.linalg.norm(X - c, axis=1) - rad) <= 1e-9)[0]; ang = np.sort(np.mod(np.degrees(np.arctan2(X[v, 1] - c[1], X[v, 0] - c[0])), 360))
            q = [int(np.sum((ang > q0 + 1e-9) & (ang < q0 + 90 - 1e-9)) + 1) for q0 in (0, 90, 180, 270)]
            ch = 2 * rad * np.sin(np.radians(np.diff(np.concatenate([ang, [ang[0] + 360]]))) / 2)
            per.append({'nodes': int(len(v)), 'segmentsPerQuadrant': q, 'chord_mm': [float(ch.min()), float(ch.max())]})
        bnd[name] = per
    nonblk = ~blk
    return {'T3': int(ne), 'maxRatioExterior': float(ratio[nonblk].max()), 'maxRatioAll': float(ratio.max()), **{f'exteriorAbove{t}': int((ratio[nonblk] > t).sum()) for t in (1.4, 1.5, 1.6, 1.7, 1.8)},
            'regions': tails, 'top': top, 'boundaries': bnd}
e2 = analyse(*ld(os.path.join(O, 'experiment_v2c', 'E2', 'export'))); e3 = analyse(*ld(os.path.join(O, 'experiment_v2c_e3', 'E3', 'export')))
G = J(os.path.join(R, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_GRADATION_DESIGN.json')); A3 = J(os.path.join(O, 'experiment_v2c_e3', 'E3', 'ARM.json')); K3 = J(os.path.join(O, 'experiment_v2c_e3', 'E3_driver', 'ARM_CALLS.json'))
K2 = J(os.path.join(O, 'experiment_v2c', 'E2_driver', 'ARM_CALLS.json')); A2 = J(os.path.join(O, 'experiment_v2c', 'E2', 'ARM.json'))
AU3 = J(os.path.join(SD, 'AUDIT_E3.json')); V3 = J(os.path.join(SD, 'VERIFY_E3.json')); AU2 = J(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r3c', 'post', 'AUDIT_E2.json'))
fc = G['strategies']['A_Hgrad_1p10']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E3Analysis.v1', 'E2': e2, 'E3': e3,
       'forecast': {'T3_forecast_E2fixture': fc['expectedT3']['E2'], 'T3_measured': e3['T3'], 'relativeError': (e3['T3'] - fc['expectedT3']['E2']) / fc['expectedT3']['E2'],
                    'heuristicRatio_notABound': 1.761, 'ratio_measured': e3['maxRatioExterior'], 'DOF_forecast': fc['expectedDOF_approx']['E2'], 'DOF_measured_estimate': AU3['info']['quality']['estimatedDOF']},
       'memory': {'E2_peakWorkingSet_GiB': K2['peakWorkingSet_GiB'], 'E3_peakWorkingSet_GiB': K3['peakWorkingSet_GiB'], 'E2_joinSeconds': A2['joinSeconds'], 'E3_joinSeconds': A3['joinSeconds'],
                  'E2_nativeMeshingSeconds': A2['exterior']['summary'].get('nativeMeshingSeconds'), 'E3_nativeMeshingSeconds': A3['exterior']['summary'].get('nativeMeshingSeconds'), 'E3_driverWall_s': K3['wall_s']},
       'quality': {'E2': AU2['info']['quality'], 'E3': AU3['info']['quality']},
       'interfaceE3': {'chords': V3['info']['chords'], 'maxComponentDiff_mm': V3['info']['maxComponentDiff_mm'], 'bitwise': V3['info']['bitwise'], 'centroidOffset_mm': V3['info']['centroidOffset_mm']},
       'phaseE3': AU3['info']['phase'], 'blockE3': AU3['info']['block'], 'integrationE3': {k: (v['trianglesIntersectingDisk'], v['pass']) for k, v in AU3['info']['integration'].items()},
       'auditE3': {'checks': AU3['checks'], 'failed': AU3['failed'], 'rings': AU3['info']['rings']}, 'auditE2rings': AU2['info']['rings'],
       'matlabE3': {'applicable64Failed': A3['applicable64Failed'], 'failedChecks': A3['failedChecks'], 'joinPass': A3['joinPass'], 'stage': A3['stage']}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for nm, r in (('E2', e2), ('E3', e3)):
    t = r['top'][0]
    print(nm, 'T3', r['T3'], 'maxExt %.4f' % r['maxRatioExterior'], '>1.5', r['exteriorAbove1.5'], '>1.7', r['exteriorAbove1.7'], 'top@(%.1f,%.1f) dC %.2f %s size %.2f shape %.2f' % (t['midpoint_mm'][0], t['midpoint_mm'][1], t['distPolyline_mm'], t['region'], t['sizeShare'], t['shapeShare']))
    print('   holes', [(b['nodes'], b['segmentsPerQuadrant'], [round(x, 4) for x in b['chord_mm']]) for b in r['boundaries']['hole']], 'rings', [(b['nodes'], b['segmentsPerQuadrant']) for b in r['boundaries']['ring']])
    print('   wake 6-8', r['regions']['wake_6_8mm'], 'wake 8-10', r['regions']['wake_8_10mm'])
print('forecast', res['forecast']); print('memory', res['memory'])
