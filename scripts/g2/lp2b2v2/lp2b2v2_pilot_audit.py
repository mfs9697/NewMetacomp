"""Independent audit of ONE LP2-B2.1 v2 pilot mesh (Python + numpy; no MATLAB function reused; read-only).
Inputs: the raw export of the pilot (X3, T3, X6, T6, banks, qActiveT6Rows, crackPolyline, owner, coreLast, seeds, reference block) and
the frozen candidate record. All geometry is recomputed:
 A  arrays: shapes/indices, X6(1:n3) = X3, T6 corners = T3, every midside at the exact edge midpoint (straight-sided T6: constant Jacobian
    det J = 2 * signed area), min signed area > 0
 Q  quality: min angle >= 20, longest-edge ratio over edge-sharing pairs <= 1.8, T3 <= 40000, no nonmanifold edge, Euler -2, 4 boundary loops
 E  envelope realization: analytic hull conv(D(T,15) U D(c1,20.05)) from the frozen tip; mesh nodes ON its boundary (<= 1e-9 mm), the four
    tangent points are mesh nodes, no T3 edge crosses the boundary (conformity; elements touching the collapsed crack banks reported)
 R  ring / hole conformity: 76 / 152 nodes on each ring / hole circle (<= 1e-9), no T3 straddles any circle
 P  phase: owner = ring k iff the element centroid lies inside ring polygon k (and outside hole k); labels for the four masks; per-owner areas
    = polygon annulus areas (relative 1e-10)
 B  protected block rows 1..2916: topology identical to the accepted S11 reference block, local-frame coordinates <= 1e-9 mm, owner 0
 I  integration domains: for every q outer radius, the EXACT set of straight triangles intersecting the open disk D(tip, b) (point-triangle
    distance); each set within the core rows, every T6 node within 3.3 mm (+1e-9), owner 0 (matrix in every mask); compared with the
    node-in-disk set
 C  clearance: tip to every closed ring polygon - 3.3 >= 1 mm and - 2.6 >= 1 mm; tip outside every polygon
 S  seeds: bank vertex nodes outside the collar collapse onto the centre line at the mean seed stations (<= 1e-9 mm); counts
 Z  sizes: longest-edge statistics in the near-tip block, the original tip-guide disk (3.3 < r < 15), the envelope transition (inside E,
    outside D(T,15) and outside ring 1), ring-1 annulus, matrix outside E; the largest neighbour ratio across envelope / ring-1 boundary edges
usage: python -P lp2b2v2_pilot_audit.py <exportDir> <attemptJson> <freezeDir> <caseId> <out.json>"""
import json, math, os, sys
import numpy as np
XD, AJ, FD, CID, OUT = sys.argv[1:6]
IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(XD, 'RAW_INDEX.json'), encoding='utf-8'))}
raw = lambda n: np.fromfile(os.path.join(XD, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
AT = json.load(open(AJ, encoding='utf-8')); F = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8'))
geo = F['geometry']; C = np.array(geo['centres_mm']); RR = geo['ringR_mm']; RH = geo['holeR_mm']; W, H = geo['plate_mm']
mask = np.array(F['cases'][CID]['mask'], dtype=bool)
X3 = raw('X3'); T3 = raw('T3').astype(int) - 1; X6 = raw('X6'); T6 = raw('T6').astype(int) - 1; P = raw('crackPolyline'); tip = P[-1]
own = raw('owner').ravel().astype(int); coreLast = int(raw('coreLast').ravel()[0]); qact = raw('qActiveT6Rows').ravel().astype(int) - 1
up = raw('upperBankT6').ravel().astype(int) - 1; lo = raw('lowerBankT6').ravel().astype(int) - 1
n3, ne = len(X3), len(T3); chk = {}; info = {}
# ---------------------------------------------------------------- A
a = X3[T3[:, 1]] - X3[T3[:, 0]]; b = X3[T3[:, 2]] - X3[T3[:, 0]]; A2 = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
mid = np.stack([(X6[T6[:, 0]] + X6[T6[:, 1]]) / 2, (X6[T6[:, 1]] + X6[T6[:, 2]]) / 2, (X6[T6[:, 2]] + X6[T6[:, 0]]) / 2], axis=1)
midErr = float(np.max(np.linalg.norm(X6[T6[:, 3:6]] - mid, axis=2)))
chk['A_arrays'] = bool(T3.shape[1] == 3 and T6.shape[1] == 6 and np.array_equal(T6[:, :3], T3) and np.array_equal(X6[:n3], X3) and T6.max() < len(X6))
chk['A_straightT6PositiveJacobian'] = bool(midErr <= 1e-12 and A2.min() > 0)
info['jacobian'] = {'midsideMaxError_mm': midErr, 'minDetJ_mm2': float(A2.min()), 'maxDetJ_mm2': float(A2.max()), 'minArea_mm2': float(A2.min() / 2)}
# ---------------------------------------------------------------- Q
L = np.stack([np.linalg.norm(X3[T3[:, 1]] - X3[T3[:, 0]], axis=1), np.linalg.norm(X3[T3[:, 2]] - X3[T3[:, 1]], axis=1), np.linalg.norm(X3[T3[:, 0]] - X3[T3[:, 2]], axis=1)], axis=1)
cosA = lambda x, y, z: np.clip((x * x + y * y - z * z) / (2 * x * y), -1, 1)
ang = np.degrees(np.stack([np.arccos(cosA(L[:, 0], L[:, 2], L[:, 1])), np.arccos(cosA(L[:, 0], L[:, 1], L[:, 2])), np.arccos(cosA(L[:, 1], L[:, 2], L[:, 0]))], axis=1))
hmax = L.max(axis=1)
E = np.sort(np.concatenate([T3[:, [0, 1]], T3[:, [1, 2]], T3[:, [2, 0]]]), axis=1); own3 = np.tile(np.arange(ne), 3)
key = E[:, 0].astype(np.int64) * (n3 + 1) + E[:, 1]; o = np.argsort(key, kind='stable'); ks = key[o]; uk, cnt = np.unique(ks, return_counts=True)
dup = np.where(ks[1:] == ks[:-1])[0]; pa, pb = own3[o][dup], own3[o][dup + 1]
ratio = np.maximum(hmax[pa] / hmax[pb], hmax[pb] / hmax[pa])
bnd = uk[cnt == 1]; be = np.stack([bnd // (n3 + 1), bnd % (n3 + 1)], axis=1)
par = list(range(n3))
def find(i):
    while par[i] != i:
        par[i] = par[par[i]]; i = par[i]
    return i
for u_, v_ in be:
    ru, rv = find(int(u_)), find(int(v_))
    if ru != rv:
        par[ru] = rv
loops = len({find(int(i)) for i in np.unique(be)}); used = len(np.unique(T3)); euler = used - len(uk) + ne
chk['Q_quality'] = bool(ang.min() >= 20 and ratio.max() <= 1.8 and ne <= 40000 and cnt.max() <= 2 and euler == -2 and loops == 4)
info['quality'] = {'T3': ne, 'T3nodes': n3, 'T6nodes': len(X6), 'estimatedDOF': 2 * len(X6), 'minAngle_deg': float(ang.min()), 'maxNeighborRatio': float(ratio.max()),
                   'euler': euler, 'boundaryLoops': loops, 'edges': len(uk), 'boundaryEdges': len(bnd)}
# ---------------------------------------------------------------- E envelope
r1, r2, c1 = 15.0, 20.05, C[0]; d = np.linalg.norm(c1 - tip); u = (c1 - tip) / d; upv = np.array([-u[1], u[0]]); sa = (r2 - r1) / d; ca = math.sqrt(1 - sa * sa)
nus = [-sa * u + ca * upv, -sa * u - ca * upv]; TP = np.array([tip + r1 * nus[0], c1 + r2 * nus[0], c1 + r2 * nus[1], tip + r1 * nus[1]])
al = math.asin(sa); phi = math.atan2(u[1], u[0]); th = math.pi / 2 + al
comps = [('arc', c1, r2, phi - th, phi + th), ('seg', TP[1], TP[0]), ('arc', tip, r1, phi + th, phi + 2 * math.pi - th), ('seg', TP[3], TP[2])]
def dist_b(p):
    out = np.full(len(p), np.inf)
    for q in comps:
        if q[0] == 'arc':
            _, c, r, a0, z0 = q; v = p - c; angp = np.mod(np.arctan2(v[:, 1], v[:, 0]) - a0, 2 * math.pi); inA = angp <= z0 - a0
            e0 = c + r * np.array([math.cos(a0), math.sin(a0)]); e1 = c + r * np.array([math.cos(z0), math.sin(z0)])
            dk = np.minimum(np.linalg.norm(p - e0, axis=1), np.linalg.norm(p - e1, axis=1)); dk[inA] = np.abs(np.linalg.norm(v[inA], axis=1) - r)
        else:
            w = q[2] - q[1]; l = np.clip(((p - q[1]) @ w) / (w @ w), 0, 1); dk = np.linalg.norm(p - (q[1] + l[:, None] * w), axis=1)
        out = np.minimum(out, dk)
    return out
def inside_e(p):
    Q = TP[[0, 1, 2, 3]]   # tangent quadrilateral A+, B+, B-, A- (convex)
    sgn = np.stack([((Q[(i + 1) % 4][0] - Q[i][0]) * (p[:, 1] - Q[i][1]) - (Q[(i + 1) % 4][1] - Q[i][1]) * (p[:, 0] - Q[i][0])) for i in range(4)], axis=1)
    inq = np.all(sgn <= 0, axis=1) | np.all(sgn >= 0, axis=1)
    return (np.linalg.norm(p - tip, axis=1) <= r1) | (np.linalg.norm(p - c1, axis=1) <= r2) | inq
dB = dist_b(X3); onB = dB <= 1e-9; ins = inside_e(X3)
tpNodes = [int(np.min(np.linalg.norm(X3 - t_, axis=1)) <= 1e-9) for t_ in TP]
side = np.where(onB, 0, np.where(ins, 1, -1)); s3 = side[T3]
cross = (s3.max(axis=1) == 1) & (s3.min(axis=1) == -1)
bankSet = np.zeros(len(X6), bool); bankSet[up] = True; bankSet[lo] = True; touchBank = bankSet[T3].any(axis=1)
chk['E_envelopeRealizedConforming'] = bool(onB.sum() >= 50 and all(tpNodes) and not np.any(cross & ~touchBank))
info['envelope'] = {'nodesOnBoundary': int(onB.sum()), 'tangentPointsAreNodes': tpNodes, 'straddlingT3': int(cross.sum()), 'straddlingT3TouchingBanks': int((cross & touchBank).sum()),
                    'area_mm2': None, 'r1_mm': r1, 'r2_mm': r2}
# ---------------------------------------------------------------- R ring / hole conformity
ringN = []; holeN = []; strad = 0; polys = []; hpolys = []
for k in range(3):
    rk = np.linalg.norm(X3 - C[k], axis=1); on = np.abs(rk - RR) <= 1e-9; onh = np.abs(rk - RH) <= 1e-9
    ringN.append(int(on.sum())); holeN.append(int(onh.sum()))
    v = np.where(on)[0]; polys.append(X3[v[np.argsort(np.arctan2(X3[v, 1] - C[k][1], X3[v, 0] - C[k][0]))]])
    v = np.where(onh)[0]; hpolys.append(X3[v[np.argsort(np.arctan2(X3[v, 1] - C[k][1], X3[v, 0] - C[k][0]))]])
    sg = np.where(on, 0, np.sign(rk - RR))[T3]; strad += int(np.sum((sg.max(axis=1) == 1) & (sg.min(axis=1) == -1)))
chk['R_ringHoleConforming'] = bool(ringN == [76, 76, 76] and holeN == [152, 152, 152] and strad == 0)
info['rings'] = {'ringNodes': ringN, 'holeNodes': holeN, 'straddlingT3': strad}
# ---------------------------------------------------------------- P phase
def inpoly(p, Q):
    x, y = p[:, 0], p[:, 1]; cnt_ = np.zeros(len(p), bool)
    for i in range(len(Q)):
        x1, y1 = Q[i]; x2, y2 = Q[(i + 1) % len(Q)]; m_ = (y1 > y) != (y2 > y)
        xi = np.where(m_, (x2 - x1) * (y - y1) / np.where(y2 - y1 == 0, 1, y2 - y1) + x1, np.inf); cnt_ ^= m_ & (x < xi)
    return cnt_
cen3 = (X3[T3[:, 0]] + X3[T3[:, 1]] + X3[T3[:, 2]]) / 3; ownG = np.zeros(ne, int)
for k in range(3):
    ownG[inpoly(cen3, polys[k]) & ~inpoly(cen3, hpolys[k])] = k + 1
shoe = lambda Q: 0.5 * abs(float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])))
areas = A2 / 2; annul = [shoe(polys[k]) - shoe(hpolys[k]) for k in range(3)]; oa = [float(areas[own == k + 1].sum()) for k in range(3)]
masks = {'H': [0, 0, 0], 'stiff13': [1, 0, 1], 'soft2': [0, 1, 0], 'soft1': [1, 0, 0]}
labels = {m: np.where((own > 0) & np.array(v, bool)[np.maximum(own, 1) - 1], 2, 1) for m, v in masks.items()}
chk['P_phaseOwnersLabelsAreas'] = bool(np.array_equal(own, ownG) and all(abs(oa[k] - annul[k]) <= 1e-10 * annul[k] for k in range(3)))
info['phase'] = {'ownerCounts': [int(np.sum(own == k)) for k in range(4)], 'ownerAreas_mm2': oa, 'polygonAnnuli_mm2': annul,
                 'labelCounts': {m: [int(np.sum(v == 1)), int(np.sum(v == 2))] for m, v in labels.items()}}
# ---------------------------------------------------------------- B protected block
rb = raw('refBlockX3'); rt = raw('refBlockT3').astype(int) - 1; rp = raw('refPolyline'); nB = len(rb)
def loc(Xp, Pl):
    t = (Pl[-1] - Pl[-2]) / np.linalg.norm(Pl[-1] - Pl[-2]); n = np.array([-t[1], t[0]]); v = Xp - Pl[-1]; return np.stack([v @ t, v @ n], axis=1)
blkDiff = float(np.max(np.linalg.norm(loc(X3[:nB], P) - loc(rb, rp), axis=1)))
blk = np.arange(2916)
chk['B_protectedBlock'] = bool(np.array_equal(T3[:2916], rt) and blkDiff <= 1e-9 and np.all(own[blk] == 0) and all(np.all(v[blk] == 1) for v in labels.values()))
info['block'] = {'localMaxDiff_mm': blkDiff, 'blockNodes': nB}
# ---------------------------------------------------------------- I integration domains (exact triangle-disk intersection)
def tri_dist(p, T):
    A_, B_, C_ = X3[T[:, 0]], X3[T[:, 1]], X3[T[:, 2]]
    def seg(a_, b_):
        w = b_ - a_; l = np.clip(np.sum((p - a_) * w, axis=1) / np.sum(w * w, axis=1), 0, 1); return np.linalg.norm(p - (a_ + l[:, None] * w), axis=1)
    dd = np.minimum(np.minimum(seg(A_, B_), seg(B_, C_)), seg(C_, A_))
    s1 = (B_[:, 0] - A_[:, 0]) * (p[1] - A_[:, 1]) - (B_[:, 1] - A_[:, 1]) * (p[0] - A_[:, 0])
    s2 = (C_[:, 0] - B_[:, 0]) * (p[1] - B_[:, 1]) - (C_[:, 1] - B_[:, 1]) * (p[0] - B_[:, 0])
    s3_ = (A_[:, 0] - C_[:, 0]) * (p[1] - C_[:, 1]) - (A_[:, 1] - C_[:, 1]) * (p[0] - C_[:, 0])
    insideT = ((s1 >= 0) & (s2 >= 0) & (s3_ >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3_ <= 0))
    dd[insideT] = 0; return dd
dT = tri_dist(tip, T3); r6 = np.linalg.norm(X6 - tip, axis=1); qinfo = {}; okI = True
for bq in sorted({2.6, 1.0, 1.6, 2.4}):
    sel = np.where(dT < bq)[0]; nodeSel = np.where(np.min(r6[T6], axis=1) < bq)[0]
    okk = bool(sel.max() < coreLast and np.max(r6[T6[sel]]) <= 3.3 + 1e-9 and np.all(own[sel] == 0) and all(np.all(v[sel] == 1) for v in labels.values()))
    qinfo[str(bq)] = {'trianglesIntersectingDisk': int(len(sel)), 'nodeInDiskElements': int(len(nodeSel)), 'sameSet': bool(np.array_equal(sel, nodeSel)),
                      'maxNodeRadius_mm': float(np.max(r6[T6[sel]])), 'pass': okk}
    okI &= okk
chk['I_integrationDomainsExact'] = bool(okI and len(qact) == 2443 and qact.max() < coreLast)
info['integration'] = qinfo
# ---------------------------------------------------------------- C clearance
def pt_poly(p, Q):
    a_ = Q; b_ = np.roll(Q, -1, axis=0); w = b_ - a_; l = np.clip(np.sum((p - a_) * w, axis=1) / np.sum(w * w, axis=1), 0, 1)
    return float(np.min(np.linalg.norm(p - (a_ + l[:, None] * w), axis=1)))
dP = [pt_poly(tip, polys[k]) for k in range(3)]
tipIn = any(inpoly(tip[None, :], polys[k])[0] for k in range(3))
chk['C_ringPolygonClearance'] = bool(not tipIn and min(dP) - 3.3 >= 1 and min(dP) - 2.6 >= 1)
info['clearance'] = {'tipToRingPolygon_mm': dP, 'collarMargin_mm': min(dP) - 3.3, 'qMargin_mm': min(dP) - 2.6}
# ---------------------------------------------------------------- S seeds
st = raw('seedStationsUL'); sMean = 0.5 * (st[:, 0] + st[:, 1]); tt = np.diff(P, axis=0); Ls = np.linalg.norm(tt, axis=1); tt = tt / Ls[:, None]; Sv = np.concatenate([[0], np.cumsum(Ls)])
def station(Xp):
    best = np.full(len(Xp), np.inf); s = np.zeros(len(Xp))
    for k in range(len(Ls)):
        l = np.clip((Xp - P[k]) @ tt[k], 0, Ls[k]); dd = np.linalg.norm(Xp - (P[k] + l[:, None] * tt[k]), axis=1); m_ = dd < best; best[m_] = dd[m_]; s[m_] = Sv[k] + l[m_]
    return s, best
isV = np.zeros(len(X6), bool); isV[np.unique(T3)] = True
uv = up[isV[up]]; outU = uv[np.linalg.norm(X6[uv] - tip, axis=1) > 3.3 + 1e-9]; sU, dU = station(X6[outU])
devS = float(np.max(np.min(np.abs(sU[:, None] - sMean[None, :]), axis=1)))
chk['S_seedsRealized'] = bool(np.max(dU) <= 1e-9 and devS <= 1e-9 and len(outU) == len(sMean) - 1)
info['seeds'] = {'seedPairs': len(sMean), 'upperVertexNodesOutsideCollar': int(len(outU)), 'maxStationDeviation_mm': devS, 'maxOffCentreLine_mm': float(np.max(dU))}
# ---------------------------------------------------------------- Z sizes and transitions
rT = np.linalg.norm(cen3 - tip, axis=1); r1c = np.linalg.norm(cen3 - c1, axis=1); inE = inside_e(cen3)
reg = {'nearTipBlock': np.arange(ne) < 2916, 'tipGuideDisk': (rT > 3.3) & (rT < 15), 'envelopeTransition': inE & (rT >= 15) & (r1c >= RR),
       'ring1Annulus': (r1c < RR) & (r1c > RH), 'matrixOutsideEnvelope': ~inE & (own == 0)}
stat = lambda v: {'n': int(len(v)), 'max': float(v.max()), 'p95': float(np.percentile(v, 95)), 'mean': float(v.mean())} if len(v) else {'n': 0}
eOnE = onB[E[o][dup][:, 0]] & onB[E[o][dup][:, 1]]; eOnR = (np.abs(np.linalg.norm(X3[E[o][dup][:, 0]] - c1, axis=1) - RR) <= 1e-9) & (np.abs(np.linalg.norm(X3[E[o][dup][:, 1]] - c1, axis=1) - RR) <= 1e-9)
info['sizes'] = {k: stat(hmax[v]) for k, v in reg.items()}
info['sizes']['maxRatioAcrossEnvelopeBoundary'] = float(ratio[eOnE].max()) if eOnE.any() else None
info['sizes']['maxRatioAcrossRing1Contour'] = float(ratio[eOnR].max()) if eOnR.any() else None
chk['Z_refinedRegionsAtMostHface'] = bool(info['sizes']['tipGuideDisk']['p95'] <= 1.5 * 1.2 and info['sizes']['ring1Annulus']['p95'] <= 1.5 * 1.2)
info['sizes']['note'] = 'Z is informative (Hface 1.5 mm is a target size, not a hard bound); p95 <= 1.8 mm reported as a sanity flag only'
# ---------------------------------------------------------------- compare with the MATLAB attempt
ind = AT.get('independent', {})
info['matlab'] = {'T3': AT.get('T3'), 'minAngle_deg': ind.get('minAngle_deg'), 'maxNeighborRatio': ind.get('maxNeighborRatio'), 'checksPassed': AT.get('checksPassed'),
                  'checksTotal': AT.get('checksTotal'), 'pass': AT.get('pass'), 'stage': AT.get('stage')}
agree = AT.get('T3') == ne and abs((ind.get('minAngle_deg') or -1) - float(ang.min())) <= 1e-9 and abs((ind.get('maxNeighborRatio') or -1) - float(ratio.max())) <= 1e-12
chk['M_agreesWithMatlab'] = bool(agree)
hard = [k for k in chk if k != 'Z_refinedRegionsAtMostHface']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.PilotAudit.v1', 'caseId': CID, 'checks': chk, 'info': info, 'hardChecks': hard,
       'pass': bool(all(chk[k] for k in hard)), 'failed': [k for k in hard if not chk[k]]}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
print('AUDIT', CID, 'PASS' if res['pass'] else 'FAIL', res['failed'], 'T3', ne, 'minAng %.4f ratio %.4f' % (ang.min(), ratio.max()), 'env nodes', int(onB.sum()),
      'clear %.3f' % (min(dP) - 3.3), 'Z', chk['Z_refinedRegionsAtMostHface'])
