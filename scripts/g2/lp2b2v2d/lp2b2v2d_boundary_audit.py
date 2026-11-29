"""LP2-B2.1-WP2-R5A read-only boundary-discretization audit (numpy; existing raw exports only; no MATLAB, CAD or mesh).
Meshes: the four accepted S11 parents and the failed H S12 mesh (R3A export interface_audit_v2c, which also holds the parent STATE hole polygons),
E1, E2 (R3C) and E3 (R4B).
Holes (per mesh, per hole): corner nodes within 1e-9 mm of the circle; the boundary cycle from BOUNDARY EDGES (edges of exactly one T3) whose two
nodes lie on the circle; counts per decsg quadrant [0,90], [90,180], [180,270], [270,360] (quadrant points present?); chord lengths, polygon area,
perimeter, maximum radial deviation of the vertices and sagitta of the chords; T6 midside nodes of the boundary edges (distance to the chord midpoint
and to the circle); the adjacent element of each boundary edge: centroid outside the hole (solid side), the hole centre on the RIGHT of the
counter-clockwise element edge (void orientation), owner = ring k (the hole lies inside the ring-k annulus); no element centroid inside a hole.
Identity: hole vertices relative to the centre compared with the canonical S11_H hole 1 (max difference, bitwise) and with the actual parent STATE
hole polygons; E3 against its parent per quadrant (equal / moved / new).
Boundary contract survey: nodes on each plate edge, presence of the pin (25.4, 0), roller (482.6, 0) and load (254, 203.2) nodes, rim nodes at
3.3 mm from the tip, envelope tangent points as nodes (envelope meshes), boundary loops.
usage: python -P lp2b2v2d_boundary_audit.py <execRepo> <out.json>"""
import json, math, os, sys
import numpy as np
R, OUT = sys.argv[1:3]
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RR, RH = 19.05, 6.35; W, PH = 508.0, 203.2
A3 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c'); IDX = json.load(open(os.path.join(A3, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
def ld_a3(tag):
    fs = {x['file'][:-4]: x for x in IDX[tag]['files']}
    rd = lambda n: np.fromfile(os.path.join(A3, tag, fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F') if n in fs else None
    return {'X3': rd('X3'), 'T3': rd('T3').astype(int) - 1, 'X6': rd('X6'), 'T6': rd('T6').astype(int) - 1, 'P': rd('crackPolyline'), 'own': rd('annulusOf').ravel().astype(int),
            'stateHoles': [rd(f'stateHole{k}') for k in (1, 2, 3)] if 'stateHole1' in fs else None}
def ld_ex(d):
    fs = {x['file'][:-4]: x for x in json.load(open(os.path.join(d, 'RAW_INDEX.json'), encoding='utf-8'))}
    rd = lambda n: np.fromfile(os.path.join(d, fs[n]['file']), dtype='<f8').reshape([int(s) for s in fs[n]['shape']], order='F')
    return {'X3': rd('X3'), 'T3': rd('T3').astype(int) - 1, 'X6': rd('X6'), 'T6': rd('T6').astype(int) - 1, 'P': rd('crackPolyline'), 'own': rd('owner').ravel().astype(int), 'stateHoles': None}
EXV = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2')
MESH = {'S11_H': ld_a3('S11_H'), 'S11_stiff13': ld_a3('S11_stiff13'), 'S11_soft2': ld_a3('S11_soft2'), 'S11_soft1': ld_a3('S11_soft1'), 'H_S12_pilot': ld_a3('S12_H_pilot'),
        'E1': ld_ex(os.path.join(EXV, 'experiment_v2c', 'E1', 'export')), 'E2': ld_ex(os.path.join(EXV, 'experiment_v2c', 'E2', 'export')), 'E3': ld_ex(os.path.join(EXV, 'experiment_v2c_e3', 'E3', 'export'))}
ENVELOPE = {'H_S12_pilot', 'E1', 'E2', 'E3'}
PARENT_STATE = {'S11_H': 'S11_H', 'S11_stiff13': 'S11_stiff13', 'S11_soft2': 'S11_soft2', 'S11_soft1': 'S11_soft1', 'H_S12_pilot': 'S11_H', 'E1': 'S11_soft1', 'E2': 'S11_soft1', 'E3': 'S11_soft1'}
ang = lambda Q, c: np.mod(np.degrees(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0])), 360)
def holes(M):
    X, T, X6, T6, own = M['X3'], M['T3'], M['X6'], M['T6'], M['own']; n3, ne = len(X), len(T)
    E = np.concatenate([T6[:, [0, 1, 3]], T6[:, [1, 2, 4]], T6[:, [2, 0, 5]]]); el = np.tile(np.arange(ne), 3); key = {}
    for i, (a, b, m) in enumerate(E):
        key.setdefault((int(min(a, b)), int(max(a, b))), []).append(i)
    cen = X[T].mean(axis=1); out = []
    for k in range(3):
        c = CEN[k]; on = np.where(np.abs(np.linalg.norm(X - c, axis=1) - RH) <= 1e-9)[0]; S = set(on.tolist())
        bnd = [(a, b, v[0]) for (a, b), v in key.items() if a in S and b in S and len(v) == 1]
        nb = {v: [] for v in on.tolist()}
        for a, b, _ in bnd:
            nb[a].append(b); nb[b].append(a)
        ok = all(len(nb[v]) == 2 for v in nb) and len(bnd) == len(on); L = []
        if ok:
            L = [on[0]]; prev = None; cur = on[0]
            while True:
                nx = [w for w in nb[cur] if w != prev]; prev, cur = cur, nx[0]
                if cur == L[0]:
                    break
                L.append(cur)
            ok = len(L) == len(on)
        Q = X[L] if ok else X[on]; a = ang(Q, c)
        if ok and 0.5 * np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]) < 0:
            L = L[::-1]; Q = X[L]; a = ang(Q, c)
        qp = [bool(np.min(np.abs((a - b + 180) % 360 - 180)) <= 1e-9) for b in (0, 90, 180, 270)]
        seg = [int(np.sum((a > q0 + 1e-9) & (a < q0 + 90 - 1e-9)) + 1) for q0 in (0, 90, 180, 270)]
        ch = np.linalg.norm(np.roll(Q, -1, axis=0) - Q, axis=1); area = 0.5 * abs(float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])))
        midc = 0.5 * (Q + np.roll(Q, -1, axis=0)); sag = RH - np.linalg.norm(midc - c, axis=1)
        mids = []; voidOK = True; ownOK = True; solidOK = True
        for a_, b_, r_ in bnd:
            mm = E[r_, 2]; mids.append((float(np.linalg.norm(X6[mm] - 0.5 * (X6[a_] + X6[b_]))), float(abs(np.linalg.norm(X6[mm] - c) - RH))))
            e = el[r_]; tri = T[e]; g = cen[e]; solidOK &= np.linalg.norm(g - c) > RH
            # element edge in the element's own orientation
            ia, ib = list(tri).index(a_), list(tri).index(b_); p0, p1 = (X[a_], X[b_]) if (ib - ia) % 3 == 1 else (X[b_], X[a_])
            cr = (p1[0] - p0[0]) * (c[1] - p0[1]) - (p1[1] - p0[1]) * (c[0] - p0[0]); voidOK &= cr < 0; ownOK &= own[e] == k + 1
        inside = int(np.sum(np.linalg.norm(cen - c, axis=1) < RH))
        md = np.array(mids) if mids else np.zeros((0, 2))
        out.append({'vertices': int(len(on)), 'boundaryEdges': int(len(bnd)), 'singleCycle': bool(ok), 'quadrantPointsPresent': qp, 'segmentsPerQuadrant': seg, 'chord_mm': [float(ch.min()), float(ch.max())],
                    'polygonArea_mm2': area, 'circleArea_mm2': math.pi * RH ** 2, 'perimeter_mm': float(ch.sum()), 'maxRadialDeviation_mm': float(np.max(np.abs(np.linalg.norm(Q - c, axis=1) - RH))),
                    'sagitta_mm': [float(sag.min()), float(sag.max())], 'midsideToChordMid_max_mm': float(md[:, 0].max()) if len(md) else None, 'midsideToCircle_max_mm': float(md[:, 1].max()) if len(md) else None,
                    'adjacentSolidSide': bool(solidOK), 'voidOnRightOfCcwElementEdge': bool(voidOK), 'adjacentOwnerRingK': bool(ownOK), 'elementCentroidsInsideHole': inside, 'rel': (Q - c), 'angles': a})
    return out
res = {'schema': 'NewMetacomp.G2.LP2B2_1.BoundaryAudit.r5a', 'meshes': {}}
H = {n: holes(M) for n, M in MESH.items()}
ref = H['S11_H'][0]['rel']
for n, M in MESH.items():
    X = M['X3']; P = M['P']; tip = P[-1]
    rows = []
    for k, h in enumerate(H[n]):
        r = {kk: v for kk, v in h.items() if kk not in ('rel', 'angles')}
        rel = h['rel']   # cyclic alignment (no fit): anchor at the vertex nearest the first canonical vertex, same counter-clockwise orientation
        if len(rel) == len(ref):
            a0 = int(np.argmin(np.linalg.norm(rel - ref[0], axis=1))); rl = np.roll(rel, -a0, axis=0)
            r['vsCanonicalS11Hhole1'] = {'sameCount': True, 'anchorDistance_mm': float(np.linalg.norm(rl[0] - ref[0])), 'maxDiff_mm': float(np.max(np.abs(rl - ref))), 'bitwise': bool(np.array_equal(rl, ref))}
        else:
            r['vsCanonicalS11Hhole1'] = {'sameCount': False, 'maxDiff_mm': None, 'bitwise': False}
        ps = MESH[PARENT_STATE[n]]['stateHoles']
        if ps is not None:
            Pp = ps[k]; ap = ang(Pp, CEN[k]); Pp = Pp[np.argsort(ap)]; Qm = CEN[k] + rel; Qs = Qm[np.argsort(ang(Qm, CEN[k]))]
            same = len(Pp) == len(Qs)
            r['vsParentState'] = {'parent': PARENT_STATE[n], 'parentVertices': int(len(Pp)), 'sameCount': same, 'maxComponentDiff_mm': float(np.max(np.abs(Qs - Pp))) if same else None,
                                  'bitwise': bool(same and np.array_equal(Qs, Pp))}
            if not same or r['vsParentState']['maxComponentDiff_mm'] > 1e-12:
                aq = ang(Qm, CEN[k]); qs = []
                for q0 in (0, 90, 180, 270):
                    A_ = Qm[np.mod(aq - q0 + 1e-9, 360) <= 90 + 2e-9]; B_ = Pp[np.mod(ang(Pp, CEN[k]) - q0 + 1e-9, 360) <= 90 + 2e-9]
                    eq = sum(np.min(np.max(np.abs(B_ - x), axis=1)) <= 1e-12 for x in A_)
                    qs.append({'quadrant': q0, 'meshVertices': int(len(A_)), 'parentVertices': int(len(B_)), 'meshVerticesEqualParent': int(eq)})
                r['vsParentState']['byQuadrant'] = qs
        rows.append(r)
    # boundary contract survey
    T = M['T3']; n3 = len(X); E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), axis=1); u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
    bn = np.unique(be); xb = X[bn]
    edges = {'bottom': int(np.sum(np.abs(xb[:, 1]) <= 1e-9)), 'top': int(np.sum(np.abs(xb[:, 1] - PH) <= 1e-9)), 'left': int(np.sum(np.abs(xb[:, 0]) <= 1e-9)), 'right': int(np.sum(np.abs(xb[:, 0] - W) <= 1e-9))}
    bc = {nm: bool(np.min(np.linalg.norm(X - np.array(p), axis=1)) <= 1e-9) for nm, p in (('pin_25p4_0', (25.4, 0)), ('roller_482p6_0', (482.6, 0)), ('load_254_203p2', (254, PH)))}
    rim = int(np.sum(np.abs(np.linalg.norm(X - tip, axis=1) - 3.3) <= 1e-9))
    env = None
    if n in ENVELOPE:
        c1 = CEN[0]; d = np.linalg.norm(c1 - tip); uu = (c1 - tip) / d; up = np.array([-uu[1], uu[0]]); sa = (20.05 - 15) / d; ca = math.sqrt(1 - sa * sa)
        nps = [-sa * uu + ca * up, -sa * uu - ca * up]; TP = [tip + 15 * nps[0], c1 + 20.05 * nps[0], c1 + 20.05 * nps[1], tip + 15 * nps[1]]
        env = {'tangentPointsAreNodes': [bool(np.min(np.linalg.norm(X - t, axis=1)) <= 1e-9) for t in TP]}
    res['meshes'][n] = {'holes': rows, 'plateEdgeNodes': edges, 'bcNodes': bc, 'rimNodesAt3p3': rim, 'envelope': env, 'boundaryNodes': int(len(bn)), 'T3': int(len(T))}
allS11 = [r for n in ('S11_H', 'S11_stiff13', 'S11_soft2', 'S11_soft1') for r in res['meshes'][n]['holes']]
res['canonical'] = {'all12S11HolesCount152': all(r['vertices'] == 152 for r in allS11), 'all12S11HolesSameAsS11Hhole1_maxDiff_mm': max(r['vsCanonicalS11Hhole1']['maxDiff_mm'] for r in allS11 if r['vsCanonicalS11Hhole1']['maxDiff_mm'] is not None),
                    'all12S11HolesBitwiseRelative': all(r['vsCanonicalS11Hhole1']['bitwise'] for r in allS11), 'all12S11EqualOwnParentState': all(r['vsParentState']['sameCount'] and r['vsParentState']['maxComponentDiff_mm'] <= 1e-12 for r in allS11),
                    'canonicalAngles_deg': H['S11_H'][0]['angles'].tolist(), 'canonicalChords_mm': H['S11_H'][0]['chord_mm'],
                    'canonicalArcs_mm': [float(2 * RH * math.asin(x / (2 * RH))) for x in H['S11_H'][0]['chord_mm']]}
# variants: group all 152-vertex holes by identical relative coordinates (<= 1e-12 mm as point sets) and test the symmetry relating the groups
def sortrel(rel):
    a = np.mod(np.degrees(np.arctan2(rel[:, 1], rel[:, 0])), 360); return rel[np.argsort(a)]
def same(A, B):
    if len(A) != len(B):
        return False
    return bool(all(np.min(np.max(np.abs(B - x), axis=1)) <= 1e-12 for x in A))
groups = []
for n in MESH:
    for k, h in enumerate(H[n]):
        if h['vertices'] != 152:
            continue
        rel = sortrel(h['rel'])
        for g in groups:
            if same(rel, g['rel']):
                g['members'].append(f'{n}/hole{k + 1}'); break
        else:
            groups.append({'rel': rel, 'members': [f'{n}/hole{k + 1}']})
sym = {}
if len(groups) >= 2:
    A0, B0 = groups[0]['rel'], groups[1]['rel']
    for nm, Mx in (('reflect_x', np.array([[1, 0], [0, -1]])), ('reflect_y', np.array([[-1, 0], [0, 1]])), ('rotate_90', np.array([[0, -1], [1, 0]])), ('rotate_180', np.array([[-1, 0], [0, -1]])),
                   ('reflect_diag', np.array([[0, 1], [1, 0]])), ('reflect_antidiag', np.array([[0, -1], [-1, 0]]))):
        sym[nm] = same(A0 @ Mx.T, B0)
    # angular offset between the two vertex sets
    aA = np.mod(np.degrees(np.arctan2(A0[:, 1], A0[:, 0])), 360); aB = np.mod(np.degrees(np.arctan2(B0[:, 1], B0[:, 0])), 360)
    sym['quadrantPointsInBoth'] = [bool(np.min(np.abs((aA - b + 180) % 360 - 180)) <= 1e-9 and np.min(np.abs((aB - b + 180) % 360 - 180)) <= 1e-9) for b in (0, 90, 180, 270)]
    sym['sharedVertices'] = int(sum(np.min(np.max(np.abs(B0 - x), axis=1)) <= 1e-12 for x in A0))
for g in groups:
    rel = g['rel']; g['selfSymmetric'] = {nm: same(rel @ Mx.T, rel) for nm, Mx in (('reflect_x', np.array([[1, 0], [0, -1]])), ('reflect_y', np.array([[-1, 0], [0, 1]])), ('rotate_90', np.array([[0, -1], [1, 0]])))}
res['holeVariants'] = {'count': len(groups), 'groups': [{'members': g['members'], 'selfSymmetric': g['selfSymmetric']} for g in groups], 'relation01': sym}
print('variants', json.dumps(res['holeVariants'], indent=0)[:1500])
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
print('canonical', {k: v for k, v in res['canonical'].items() if k != 'canonicalAngles_deg'})
for n, m in res['meshes'].items():
    print(n, [(h['vertices'], h['segmentsPerQuadrant'], h['singleCycle'], h['adjacentSolidSide'], h['voidOnRightOfCcwElementEdge'], h['adjacentOwnerRingK'], h['elementCentroidsInsideHole'],
               round(h['vsCanonicalS11Hhole1']['maxDiff_mm'], 15) if h['vsCanonicalS11Hhole1']['maxDiff_mm'] is not None else None,
               (h.get('vsParentState') or {}).get('maxComponentDiff_mm')) for h in m['holes']], 'plate', m['plateEdgeNodes'], 'bc', m['bcNodes'], 'rim', m['rimNodesAt3p3'], 'env', m['envelope'])
print('hole details S11_H h1', {k: v for k, v in res['meshes']['S11_H']['holes'][0].items() if k not in ('vsCanonicalS11Hhole1', 'vsParentState')})
print('hole details E3 h1', {k: v for k, v in res['meshes']['E3']['holes'][0].items() if k not in ('vsCanonicalS11Hhole1',)})
