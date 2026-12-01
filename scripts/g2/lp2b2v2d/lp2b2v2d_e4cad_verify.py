"""LP2-B2.1-WP2-R5B SUPPLEMENTARY independent verification of the E4CAD decomposed geometry (review 6104196364; read-only, numpy only, no MATLAB
function reused). Reads the v2d dl and the unchanged v2c reference dl recorded in E4CAD/ARM.json and the protected R3A parent exports.
dl rows: 1 type (2 line, 1 circle arc), 2-3 x0 x1, 4-5 y0 y1, 6-7 left / right face, 8-9 centre, 10 radius; arcs counter-clockwise.
 c_partition       columns split into hole arcs (R 6.35 at a hole centre), ring arcs (R 19.05 at a ring centre) and the rest; the rest of v2d equals the
                   rest of v2c exactly and in order; the ring arcs of v2d equal those of v2c exactly (228 = 3 x 76); hole arcs: v2c 12 (4 per hole), v2d 456
 c_holeArcs        every v2d hole sub-arc has the exact centre and radius of its hole and the labels (0 = void on the left, f > 0 on the right) of the
                   v2c quadrant arcs of that hole, which must themselves be (0, f)
 c_endpoints       per hole: the 152 start points and the 152 end points each match the 152 parent vertices one to one (<= 1e-12 mm); every sub-arc
                   runs from parent vertex i to parent vertex i+1 (cyclic counter-clockwise order); every parent step covered exactly once; the 4
                   v2c quadrant-arc endpoints are parent vertices (<= 1e-12 mm)
 c_ringEndpoints   the same for the ring sub-arcs against the 76 parent ring vertices
 c_faceAreas       signed area of every face label (closed form) equal for v2d and v2c (relative 1e-12); each ring face = pi (19.05^2 - 6.35^2)
                   (relative 1e-12)
 c_physicalPoints  pin (25.4, 0), roller (482.6, 0), load (254, 203.2) and the four plate corners are line endpoints (<= 1e-12 mm) in both dl, same counts
 c_edgeIDs         holeEdgeIDs 3 x 152 distinct (456), ringEdgeIDs 3 x 76 distinct (228), disjoint, within [1, cadEdges]; hedgeEdges holes [152 152 152],
                   rings [76 76 76], lips and rim as v2c; cadEdges = number of dl columns for both; v2d - v2c = +444 edges and vertices; five faces;
                   face IDs equal to v2c
 c_subdivision     ring and hole subdivision records pass with every check true (including sideLabels), subArcs [76 76 76] / [152 152 152],
                   breakpoint mismatch <= 1e-12 mm, parentOrdered equal to the parent exports (<= 1e-12 mm)
usage: python -P lp2b2v2d_e4cad_verify.py <execRepo> <E4CADarmDir> <out.json>"""
import json, math, os, sys
import numpy as np
R, AD, OUT = sys.argv[1:4]
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RH, RR, TOL = 6.35, 19.05, 1e-12
A = json.load(open(os.path.join(AD, 'ARM.json'), encoding='utf-8'))
A3 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); IDX = json.load(open(os.path.join(A3, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
fs = {x['file'][:-4]: x for x in IDX['S11_soft1']['files']}
rd = lambda n: np.fromfile(os.path.join(A3, 'S11_soft1', fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
PH = [rd(f'stateHole{k + 1}') for k in range(3)]; PR = [rd(f'stateRing{k + 1}') for k in range(3)]
def asdl(x):
    a = np.array(x, dtype=float); return a if a.shape[0] == 10 else a.T
def ordered(P, c):
    return P[np.argsort(np.mod(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]), 2 * np.pi))]
def classify(dl):
    cls = []
    for j in range(dl.shape[1]):
        t = 'other'
        if dl[0, j] == 1:
            for k in range(3):
                if np.max(np.abs(dl[7:9, j] - CEN[k])) <= TOL:
                    if abs(dl[9, j] - RH) <= TOL:
                        t = ('hole', k)
                    elif abs(dl[9, j] - RR) <= TOL:
                        t = ('ring', k)
        cls.append(t)
    return cls
def areas(dl):
    out = {}
    for j in range(dl.shape[1]):
        x0, x1, y0, y1 = dl[1, j], dl[2, j], dl[3, j], dl[4, j]
        if dl[0, j] == 2:
            g = 0.5 * (x0 + x1) * (y1 - y0)
        else:
            cx, cy, r = dl[7, j], dl[8, j], dl[9, j]; a0 = math.atan2(y0 - cy, x0 - cx); a1 = math.atan2(y1 - cy, x1 - cx); a1 = a0 + (a1 - a0) % (2 * math.pi)
            if a1 == a0:
                a1 = a0 + 2 * math.pi
            g = cx * r * (math.sin(a1) - math.sin(a0)) + r * r * ((a1 - a0) / 2 + (math.sin(2 * a1) - math.sin(2 * a0)) / 4)
        for lab, s in ((dl[5, j], 1), (dl[6, j], -1)):
            if lab > 0:
                out[int(lab)] = out.get(int(lab), 0.0) + s * g
    return out
def chain(cols, dl, P, c, n):
    """cols: indices of the sub-arcs of one circle; P: parent vertices; returns ok, max mismatch"""
    Q = ordered(P, c); okP = len(Q) == n and len(np.unique(Q, axis=0)) == n
    if not okP or len(cols) != n:
        return False, None
    cover = np.zeros(n, int); mx = 0.0; ok = True
    for j in cols:
        p0 = dl[[1, 3], j]; p1 = dl[[2, 4], j]; d0 = np.max(np.abs(Q - p0), axis=1); d1 = np.max(np.abs(Q - p1), axis=1)
        i0 = np.where(d0 <= TOL)[0]; i1 = np.where(d1 <= TOL)[0]
        if len(i0) != 1 or len(i1) != 1 or (i0[0] + 1) % n != i1[0]:
            ok = False; continue
        cover[i0[0]] += 1; mx = max(mx, d0[i0[0]], d1[i1[0]])
    return bool(ok and np.all(cover == 1)), mx
D = asdl(A['v2d']['dl']); V = asdl(A['v2cReference']['dl']); cD = classify(D); cV = classify(V); c = {}; info = {}
oD = [j for j, t in enumerate(cD) if t == 'other']; oV = [j for j, t in enumerate(cV) if t == 'other']
rD = [j for j, t in enumerate(cD) if t != 'other' and t[0] == 'ring']; rV = [j for j, t in enumerate(cV) if t != 'other' and t[0] == 'ring']
hD = {k: [j for j, t in enumerate(cD) if t == ('hole', k)] for k in range(3)}; hV = {k: [j for j, t in enumerate(cV) if t == ('hole', k)] for k in range(3)}
c['c_partition'] = bool(len(oD) == len(oV) and np.array_equal(D[:, oD], V[:, oV]) and len(rD) == len(rV) == 228 and np.array_equal(D[:, rD], V[:, rV])
                        and all(len(hV[k]) == 4 for k in range(3)) and all(len(hD[k]) == 152 for k in range(3)))
info['columns'] = {'v2d': int(D.shape[1]), 'v2c': int(V.shape[1]), 'other': [len(oD), len(oV)], 'ring': [len(rD), len(rV)], 'holeV2d': [len(hD[k]) for k in range(3)], 'holeV2c': [len(hV[k]) for k in range(3)]}
okH = True; labs = []
for k in range(3):
    lv = {tuple(V[5:7, j]) for j in hV[k]}; okH &= len(lv) == 1 and list(lv)[0][0] == 0 and list(lv)[0][1] > 0; labs.append([float(x) for x in list(lv)[0]] if len(lv) == 1 else None)
    okH &= all(tuple(D[5:7, j]) in lv and np.max(np.abs(D[7:9, j] - CEN[k])) <= TOL and abs(D[9, j] - RH) <= TOL for j in hD[k])
c['c_holeArcs'] = bool(okH); info['holeLabels'] = labs
mm = []; okE = True
for k in range(3):
    ok_, mx = chain(hD[k], D, PH[k], CEN[k], 152); okE &= ok_; mm.append(mx)
    Q = ordered(PH[k], CEN[k]); okE &= all(np.min(np.max(np.abs(Q - V[[1, 3], j]), axis=1)) <= TOL and np.min(np.max(np.abs(Q - V[[2, 4], j]), axis=1)) <= TOL for j in hV[k])
c['c_endpoints'] = bool(okE); info['holeEndpointMismatch_mm'] = mm
mr = []; okR = True
for k in range(3):
    cols = [j for j in rD if cD[j] == ('ring', k)]; ok_, mx = chain(cols, D, PR[k], CEN[k], 76); okR &= ok_; mr.append(mx)
c['c_ringEndpoints'] = bool(okR); info['ringEndpointMismatch_mm'] = mr
aD = areas(D); aV = areas(V); ann = math.pi * (RR ** 2 - RH ** 2)
ringLabs = sorted({int(D[6, j]) for k in range(3) for j in hD[k]})
c['c_faceAreas'] = bool(set(aD) == set(aV) and all(abs(aD[f] - aV[f]) <= 1e-12 * max(abs(aV[f]), 1) for f in aV) and len(ringLabs) == 3 and all(abs(aD[f] - ann) <= 1e-12 * ann for f in ringLabs))
info['faceAreas_mm2'] = {'v2d': aD, 'v2c': aV, 'ringFaceLabels': ringLabs, 'annulusAnalytic_mm2': ann}
pts = [(25.4, 0.0), (482.6, 0.0), (254.0, 203.2), (0.0, 0.0), (508.0, 0.0), (508.0, 203.2), (0.0, 203.2)]
def hasPt(dl, p):
    L = dl[:, dl[0] == 2]; E = np.concatenate([L[[1, 3]].T, L[[2, 4]].T]); return int(np.sum(np.max(np.abs(E - np.array(p)), axis=1) <= TOL))
info['physicalPointEndpointCounts'] = {str(p): [hasPt(D, p), hasPt(V, p)] for p in pts}
c['c_physicalPoints'] = all(v[0] >= 1 and v[0] == v[1] for v in info['physicalPointEndpointCounts'].values())
sD = A['v2d']['summary']; sV = A['v2cReference']['summary']; hid = sD.get('holeEdgeIDs'); rid = sD.get('ringEdgeIDs')
flat = lambda x: [int(v) for v in np.array(x, dtype=float).ravel()] if x is not None else []
H_ = flat(hid); R_ = flat(rid); he = sD.get('hedgeEdges') or {}; hv = sV.get('hedgeEdges') or {}
c['c_edgeIDs'] = bool(len(H_) == 456 and len(set(H_)) == 456 and len(R_) == 228 and len(set(R_)) == 228 and not set(H_) & set(R_) and min(H_ + R_) >= 1 and max(H_ + R_) <= sD.get('cadEdges', 0)
                      and flat(he.get('holes')) == [152, 152, 152] and flat(he.get('rings')) == [76, 76, 76] and all(he.get(k) == hv.get(k) for k in ('lipUpper', 'lipLower', 'rim'))
                      and sD.get('cadEdges') == D.shape[1] and sV.get('cadEdges') == V.shape[1] and sD.get('cadEdges') - sV.get('cadEdges') == 444 and sD.get('cadVertices') - sV.get('cadVertices') == 444
                      and sD.get('cadFaces') == 5 and sV.get('cadFaces') == 5 and sD.get('faceIDs') == sV.get('faceIDs'))
info['edgeIDs'] = {'hole': len(set(H_)), 'ring': len(set(R_)), 'cadEdges': [sD.get('cadEdges'), sV.get('cadEdges')], 'cadVertices': [sD.get('cadVertices'), sV.get('cadVertices')]}
RS = A['v2d'].get('ringSubdivision') or {}; HS = A['v2d'].get('holeSubdivision') or {}
def subOK(S, n, P):
    po = S.get('parentOrdered') or []
    okp = len(po) == 3 and all(np.array(po[k], dtype=float).shape == (n, 2) and np.max(np.abs(np.array(po[k], dtype=float) - ordered(P[k], CEN[k]))) <= TOL for k in range(3))
    return bool(S.get('pass') is True and all(v is True for v in (S.get('checks') or {}).values()) and len(S.get('checks') or {}) >= 11 and flat(S.get('subArcs')) == [n] * 3
                and max(np.array(S.get('breakpointMismatch_mm', [1]), dtype=float).ravel()) <= TOL and okp)
c['c_subdivision'] = bool(subOK(RS, 76, PR) and subOK(HS, 152, PH) and 'sideLabels' in (HS.get('checks') or {}))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E4CADVerify.r5b', 'checks': c, 'failed': [k for k, v in c.items() if not v], 'pass': all(c.values()), 'info': info}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
print('E4CAD_VERIFY', 'PASS' if res['pass'] else 'FAIL', res['failed'], info['columns'])
