"""LP2-B2.1-WP2-R4A read-only global mesh-gradation audit (numpy; existing raw exports only; no MATLAB, no CAD, no mesh).
Meshes: the four accepted S11 parents and the failed H S12 mesh (R3A export interface_audit_v2c), E1 and E2 (R3C experiment exports).
Acceptance metric (as the independent audit and g2_lp2b1_metrics): h = longest edge of each T3; for every EDGE-sharing pair, ratio =
max(h_a/h_b, h_b/h_a). Vertex-sharing ratios are informative only.
Per mesh: global maximum and tails; per region (block rows 1..2916, near tip < 15 mm, ring zone < 5 mm from a ring circle, crack-wake bands of
the distance to the crack polyline, far exterior) the pair counts above 1.4 ... 1.8; the wake profile (median h, maximum ratio per 0.5 mm band of
the distance to the polyline); the top pairs with their reconstructed triangles, edge-sharing neighbours, min angles, areas, the decomposition
ln(ratio) = 0.5 ln(A_large / A_small) [size] + ln(s_large / s_small) [shape], s = h / sqrt(A) (equilateral s = 1.5197), and the shared-edge
orientation relative to the local crack direction. Size-field model for the Hgrad analysis: h(x; g) = min(Hmax, min over refined features f of
(h_f + (g - 1) d_f(x))), features = crack lips (0.4 mm), holes (0.2327 mm), collar rim (0.3238 mm), the Hface 1.5 regions (rings, envelope or tip
guide); validated against the measured h at g = 1.12; predicted T3 counts N(g') = N_block + sum over exterior elements (h(x;1.12)/h(x;g'))^2.
usage: python -P lp2b2v2c_gradation_audit.py <execRepo> <out.json>"""
import json, math, os, sys
import numpy as np
R, OUT = sys.argv[1:3]
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RR, RH, HMAX = 19.05, 6.35, 6.0
A3 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); IDX = json.load(open(os.path.join(A3, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
EX = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c')
def ld_a3(tag):
    fs = {x['file'][:-4]: x for x in IDX[tag]['files']}
    rd = lambda n: np.fromfile(os.path.join(A3, tag, fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
    return rd('X3'), rd('T3').astype(int) - 1, rd('crackPolyline')
def ld_ex(arm):
    d = os.path.join(EX, arm, 'export'); fs = {x['file'][:-4]: x for x in json.load(open(os.path.join(d, 'RAW_INDEX.json'), encoding='utf-8'))}
    rd = lambda n: np.fromfile(os.path.join(d, fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
    return rd('X3'), rd('T3').astype(int) - 1, rd('crackPolyline')
MESH = {'S11_H': ('a3', 'S11_H', 'tipguide'), 'S11_stiff13': ('a3', 'S11_stiff13', 'tipguide'), 'S11_soft2': ('a3', 'S11_soft2', 'tipguide'), 'S11_soft1': ('a3', 'S11_soft1', 'tipguide'),
        'H_S12_pilot': ('a3', 'S12_H_pilot', 'envelope'), 'E1': ('ex', 'E1', 'envelope'), 'E2': ('ex', 'E2', 'envelope')}
def seg_dist(p, P):
    best = np.full(len(p), np.inf); tan = np.zeros((len(p), 2))
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; w = b - a; l = np.clip(((p - a) @ w) / (w @ w), 0, 1); d = np.linalg.norm(p - (a + l[:, None] * w), axis=1); m = d < best; best[m] = d[m]; tan[m] = w / np.linalg.norm(w)
    return best, tan
def env_dist(p, tip):
    """distance to conv(D(tip,15) U D(c1,20.05)) for outside points (0 inside)"""
    c1 = CEN[0]; d = np.linalg.norm(c1 - tip); u = (c1 - tip) / d; up = np.array([-u[1], u[0]]); sa = (20.05 - 15) / d; ca = math.sqrt(1 - sa * sa)
    nps = [-sa * u + ca * up, -sa * u - ca * up]; Ap, Am = tip + 15 * nps[0], tip + 15 * nps[1]; Bp, Bm = c1 + 20.05 * nps[0], c1 + 20.05 * nps[1]
    Q = np.array([Ap, Bp, Bm, Am]); sgn = np.stack([((Q[(i + 1) % 4][0] - Q[i][0]) * (p[:, 1] - Q[i][1]) - (Q[(i + 1) % 4][1] - Q[i][1]) * (p[:, 0] - Q[i][0])) for i in range(4)], axis=1)
    inq = np.all(sgn <= 0, axis=1) | np.all(sgn >= 0, axis=1)
    dT = np.linalg.norm(p - tip, axis=1) - 15; dC = np.linalg.norm(p - c1, axis=1) - 20.05
    def sd(a, b):
        w = b - a; l = np.clip(((p - a) @ w) / (w @ w), 0, 1); return np.linalg.norm(p - (a + l[:, None] * w), axis=1)
    out = np.minimum.reduce([np.maximum(dT, 0), np.maximum(dC, 0), sd(Ap, Bp), sd(Am, Bm)]); out[inq | (dT <= 0) | (dC <= 0)] = 0; return out
res = {'schema': 'NewMetacomp.G2.LP2B2_1.GradationAudit.r4a', 'metric': 'edge-sharing longest-edge ratio (acceptance); vertex-sharing informative', 'meshes': {}}
STORE = {}
for name, (kind, tag, fam) in MESH.items():
    X, T, P = ld_a3(tag) if kind == 'a3' else ld_ex(tag); tip = P[-1]; n3, ne = len(X), len(T)
    e0 = np.linalg.norm(X[T[:, 1]] - X[T[:, 0]], axis=1); e1 = np.linalg.norm(X[T[:, 2]] - X[T[:, 1]], axis=1); e2 = np.linalg.norm(X[T[:, 0]] - X[T[:, 2]], axis=1)
    L = np.stack([e0, e1, e2], axis=1); h = L.max(axis=1)
    a = X[T[:, 1]] - X[T[:, 0]]; b = X[T[:, 2]] - X[T[:, 0]]; A = 0.5 * np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]); s = h / np.sqrt(A)
    cosA = lambda x, y, z: np.clip((x * x + y * y - z * z) / (2 * x * y), -1, 1)
    ang = np.degrees(np.stack([np.arccos(cosA(e0, e2, e1)), np.arccos(cosA(e0, e1, e2)), np.arccos(cosA(e1, e2, e0))], axis=1)); amin = ang.min(axis=1)
    cen = X[T].mean(axis=1)
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1); own = np.tile(np.arange(ne), 3)
    key = E[:, 0].astype(np.int64) * (n3 + 1) + E[:, 1]; o = np.argsort(key, kind='stable'); ks = key[o]; dup = np.where(ks[1:] == ks[:-1])[0]
    pa, pb = own[o][dup], own[o][dup + 1]; ev = E[o][dup]; ratio = np.maximum(h[pa] / h[pb], h[pb] / h[pa]); mid = 0.5 * (X[ev[:, 0]] + X[ev[:, 1]])
    # vertex-sharing ratio (informative)
    vmax = np.zeros(n3); vmin = np.full(n3, np.inf)
    for j in range(3):
        np.maximum.at(vmax, T[:, j], h); np.minimum.at(vmin, T[:, j], h)
    vr = vmax / vmin
    # regions of pairs (by shared-edge midpoint)
    dC, tanC = seg_dist(mid, P); dT = np.linalg.norm(mid - tip, axis=1); dR = np.min(np.abs(np.linalg.norm(mid[:, None, :] - CEN[None], axis=2) - RR), axis=1)
    blk = (pa < 2916) & (pb < 2916)
    reg = np.full(len(ratio), 'farExterior', dtype=object)
    for lo, hi in ((10, 15), (8, 10), (6, 8), (4, 6), (2, 4), (0, 2)):
        reg[(dC >= lo) & (dC < hi)] = f'wake_{lo}_{hi}mm'
    reg[dR < 5] = 'ringZone'; reg[dT < 15] = 'nearTip'; reg[blk] = 'block'
    tails = {}
    for rg in sorted(set(reg)):
        m = reg == rg; rr = ratio[m]
        tails[rg] = {'pairs': int(m.sum()), 'max': float(rr.max()), 'p99': float(np.percentile(rr, 99)), **{f'above{t}': int((rr > t).sum()) for t in (1.4, 1.5, 1.6, 1.7, 1.8)}}
    # wake profile
    cC, _ = seg_dist(cen, P); cT = np.linalg.norm(cen - tip, axis=1); cR = np.min(np.abs(np.linalg.norm(cen[:, None, :] - CEN[None], axis=2) - RR), axis=1)
    wake = (cT >= 15) & (cR >= 5) & (np.arange(ne) >= 2916); prof = []
    for lo in np.arange(0, 20, 0.5):
        m = wake & (cC >= lo) & (cC < lo + 0.5); mp = (reg != 'block') & (dT >= 15) & (dR >= 5) & (dC >= lo) & (dC < lo + 0.5)
        prof.append({'d_mm': [float(lo), float(lo + 0.5)], 'n': int(m.sum()), 'hMedian': float(np.median(h[m])) if m.any() else None, 'hP90': float(np.percentile(h[m], 90)) if m.any() else None,
                     'pairMaxRatio': float(ratio[mp].max()) if mp.any() else None, 'pairsAbove1p5': int((ratio[mp] > 1.5).sum())})
    # top pairs
    top = []
    for k in np.argsort(-ratio)[:8]:
        i, j = (pa[k], pb[k]) if h[pa[k]] < h[pb[k]] else (pb[k], pa[k])
        nb = lambda e: sorted(set(np.concatenate([pa[(pb == e)], pb[(pa == e)]]).tolist()))
        lnr = math.log(ratio[k]); sz = 0.5 * math.log(A[j] / A[i]); sh = math.log(s[j] / s[i])
        ed = X[ev[k, 1]] - X[ev[k, 0]]; ced = abs(ed @ tanC[k]) / np.linalg.norm(ed)
        top.append({'ratio': float(ratio[k]), 'midpoint_mm': mid[k].tolist(), 'distPolyline_mm': float(dC[k]), 'distTip_mm': float(dT[k]), 'distRingCircle_mm': float(dR[k]), 'region': reg[k],
                    'small': {'row': int(i) + 1, 'h_mm': float(h[i]), 'area_mm2': float(A[i]), 'shape_s': float(s[i]), 'minAngle_deg': float(amin[i]), 'edges_mm': L[i].tolist(), 'xy': X[T[i]].tolist(),
                              'edgeNeighbours_h': [float(h[q]) for q in nb(i)]},
                    'large': {'row': int(j) + 1, 'h_mm': float(h[j]), 'area_mm2': float(A[j]), 'shape_s': float(s[j]), 'minAngle_deg': float(amin[j]), 'edges_mm': L[j].tolist(), 'xy': X[T[j]].tolist(),
                              'edgeNeighbours_h': [float(h[q]) for q in nb(j)]},
                    'sharedEdge_mm': float(np.linalg.norm(ed)), 'sharedEdgeIsLongestOf': [bool(abs(np.linalg.norm(ed) - h[i]) < 1e-12), bool(abs(np.linalg.norm(ed) - h[j]) < 1e-12)],
                    'sharedEdgeVsCrackDirection_absCos': float(ced),
                    'decomposition': {'lnRatio': lnr, 'sizeTerm_0p5lnAreaRatio': sz, 'shapeTerm_lnShapeRatio': sh, 'sizeShare': sz / lnr, 'shapeShare': sh / lnr}})
    # size-field model
    dHole = np.min(np.linalg.norm(cen[:, None, :] - CEN[None], axis=2), axis=1) - RH; dRim = np.abs(np.linalg.norm(cen - tip, axis=1) - 3.3)
    dRing = np.maximum(np.min(np.linalg.norm(cen[:, None, :] - CEN[None], axis=2), axis=1) - RR, 0)
    if fam == 'envelope':
        dH15 = np.minimum(dRing, env_dist(cen, tip))
    else:
        dH15 = np.minimum(dRing, np.maximum(np.linalg.norm(cen - tip, axis=1) - 15, 0))
    def model(g):
        return np.minimum.reduce([np.full(ne, HMAX), 0.4 + (g - 1) * cC, 0.2327 + (g - 1) * dHole, 0.3238 + (g - 1) * dRim, 1.5 + (g - 1) * dH15])
    ext = np.arange(ne) >= 2916; m12 = model(1.12)
    rc = float(np.corrcoef(np.log(m12[ext]), np.log(h[ext]))[0, 1]); ratioHM = h[ext] / m12[ext]
    pred = {str(g): int(round(2916 + np.sum((m12[ext] / model(g)[ext]) ** 2))) for g in (1.12, 1.10, 1.08)}
    # fitted model (revision 2): h(x; g) = kappa * min(Hmax, min_f(h_f + (g - 1) d_f / c)); c (effective growth divisor: the mesher grows the size
    # once per element row, about c * h apart) and kappa fitted by least squares on log h over the exterior elements at g = 1.12
    def modelc(g, cc):
        return np.minimum.reduce([np.full(ne, HMAX), 0.4 + (g - 1) * cC / cc, 0.2327 + (g - 1) * dHole / cc, 0.3238 + (g - 1) * dRim / cc, 1.5 + (g - 1) * dH15 / cc])
    best = None
    for cc in np.arange(0.30, 1.21, 0.01):
        mm = modelc(1.12, cc)[ext]; lk = float(np.mean(np.log(h[ext]) - np.log(mm))); err = float(np.mean((np.log(h[ext]) - np.log(mm) - lk) ** 2))
        if best is None or err < best[1]:
            best = (float(cc), err, math.exp(lk))
    cF = best[0]; mF = modelc(1.12, cF)
    predF = {str(g): int(round(2916 + np.sum((mF[ext] / modelc(g, cF)[ext]) ** 2))) for g in (1.12, 1.10, 1.08)}
    fitted = {'c': cF, 'kappa': best[2], 'rmsLogError': math.sqrt(best[1]), 'rmsLogError_c1': float(np.sqrt(np.mean((np.log(h[ext]) - np.log(m12[ext]) - np.mean(np.log(h[ext]) - np.log(m12[ext]))) ** 2))),
              'logCorrelation': float(np.corrcoef(np.log(mF[ext]), np.log(h[ext]))[0, 1]), 'predictedT3': predF}
    crit = top[0]['midpoint_mm']; ci = int(np.argmin(np.linalg.norm(cen - np.array(crit), axis=1)))
    res['meshes'][name] = {'T3': int(ne), 'T3nodes': int(n3), 'maxEdgeRatio': float(ratio.max()), 'edgePairs': int(len(ratio)), **{f'edgePairsAbove{t}': int((ratio > t).sum()) for t in (1.4, 1.5, 1.6, 1.7, 1.8)},
                           'maxVertexRatio_informative': float(vr.max()), 'minAngle_deg': float(amin.min()), 'regions': tails, 'wakeProfile': prof, 'topPairs': top,
                           'model': {'logCorrelation_g1p12': rc, 'hOverModel_median': float(np.median(ratioHM)), 'hOverModel_p10_p90': [float(np.percentile(ratioHM, 10)), float(np.percentile(ratioHM, 90))],
                                     'predictedT3': pred, 'atCriticalPair_model_h_mm': {str(g): float(model(g)[ci]) for g in (1.12, 1.10, 1.08)}},
                           'modelFitted': {**fitted, 'atCriticalPair_model_h_mm': {str(g): float(best[2] * modelc(g, cF)[ci]) for g in (1.12, 1.10, 1.08)}}}
    STORE[name] = {'mid': mid, 'ratio': ratio}
e1 = np.array(res['meshes']['E1']['topPairs'][0]['midpoint_mm']); e2 = np.array(res['meshes']['E2']['topPairs'][0]['midpoint_mm'])
res['E1E2criticalSeparation_mm'] = float(np.linalg.norm(e1 - e2))
# does every mesh have elevated pairs in the 6-8 mm wake band near the critical location?
near = {}
for n_, st in STORE.items():
    m = np.linalg.norm(st['mid'] - (e1 + e2) / 2, axis=1) < 5
    near[n_] = {'pairsWithin5mm': int(m.sum()), 'maxRatioWithin5mm': float(st['ratio'][m].max()) if m.any() else None, 'above1p5Within5mm': int((st['ratio'][m] > 1.5).sum())}
res['criticalNeighbourhood_5mm'] = near
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for n_, r in res['meshes'].items():
    t = r['topPairs'][0]
    print(f"{n_:12s} T3 {r['T3']} max {r['maxEdgeRatio']:.4f} >1.5 {r['edgePairsAbove1.5']} >1.7 {r['edgePairsAbove1.7']} top@({t['midpoint_mm'][0]:.1f},{t['midpoint_mm'][1]:.1f}) dC {t['distPolyline_mm']:.2f} {t['region']} "
          f"size {t['decomposition']['sizeShare']:.2f} shape {t['decomposition']['shapeShare']:.2f} | model corr {r['model']['logCorrelation_g1p12']:.3f} pred {r['model']['predictedT3']} | "
          f"fitted c {r['modelFitted']['c']:.2f} kappa {r['modelFitted']['kappa']:.2f} rms {r['modelFitted']['rmsLogError']:.3f} (c=1: {r['modelFitted']['rmsLogError_c1']:.3f}) pred {r['modelFitted']['predictedT3']}")
print('E1-E2 separation', res['E1E2criticalSeparation_mm'])
