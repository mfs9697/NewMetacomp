"""Independent Python verifier of the v2d hole-boundary checks H1-H5 (LP2-B2.1-WP2-R5A, review 6103386026). numpy only; no MATLAB function
reused; read-only; no rotation, fitting, node deletion, movement or repair. The hole loop of hole k is found from the mesh itself: element edges
belonging to EXACTLY ONE T6 whose two corner nodes lie within 1e-9 mm of the circle (R = 6.35 mm), joined into one closed cycle, oriented
counter-clockwise.
 H1 152 on-circle corner nodes forming one closed cycle of 152 boundary chords
 H2 same count as the parent; cyclic correspondence anchored at the loop vertex nearest the first parent vertex (anchor distance <= 1e-12 mm),
    same orientation; max component |dx| <= 1e-12 mm (HARD); bitwise equality recorded separately (informative)
 H3 every node (corner or midside) within 1e-9 mm of the circle belongs to the loop; every chord is an edge of exactly ONE T6 with its midside
    at the chord midpoint (<= 1e-9 mm); no element edge joins two non-consecutive loop vertices
 H4 along the counter-clockwise loop, chord a->b has the hole centre on its LEFT (void) and the single adjacent element centroid on its RIGHT
    (solid); that element is counter-clockwise with the centre on the right of its own edge; owner = ring k; no element centroid inside the
    hole; loop vertex centroid within 1e-6 mm of the centre
 H5 equal chord counts on all holes
Modes:
 --attempt <exportDir> <execRepo> <out.json>   ONE attempt: RAW_INDEX.json with X6, T6, owner, parentHole1..3; PARENT_PINS.json whose STATE
                                               SHA-256 is recomputed from <execRepo>; JSON hard verdict 'pass'
 --controls <execRepo> <out.json>              software controls on existing records only (R3A, R3C, R4B exports; no mesh)
usage: python -P lp2b2v2d_hole_verify.py --attempt ... | --controls ..."""
import hashlib, json, os, sys
import numpy as np
TOLC, TOLON, NEXP = 1e-12, 1e-9, 152
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RH = 6.35
NAMES = ['H1_count152', 'H2_parentCoordinates', 'H3_noUncontrolledNodes', 'H4_voidSideOwnership', 'H5_equalCountsAllHoles']


def area(Q):
    return 0.5 * float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]))


def verify(X6, T6, own, parents):
    n3 = int(T6[:, :3].max()) + 1; ne = len(T6)
    E = np.concatenate([T6[:, [0, 1, 3]], T6[:, [1, 2, 4]], T6[:, [2, 0, 5]]]); el = np.tile(np.arange(ne), 3)
    key = {}
    for i, (a, b, m) in enumerate(E):
        key.setdefault((int(min(a, b)), int(max(a, b))), []).append(i)
    G = X6[T6[:, :3]].mean(axis=1)
    ck = {n: True for n in NAMES}
    info = {f: [] for f in ('cornerOnCircle', 'allOnCircle', 'chords', 'singleCycle', 'anchorDistance_mm', 'maxComponentDiff_mm', 'bitwise', 'unassociatedOnCircle',
                            'nonConsecutiveEdges', 'midsideMax_mm', 'voidSideDefects', 'ownerDefects', 'centroidsInside', 'centroidOffset_mm')}
    for k in range(3):
        c = CEN[k]; onAll = np.where(np.abs(np.linalg.norm(X6 - c, axis=1) - RH) <= TOLON)[0]; on = [int(v) for v in onAll if v < n3]; S = set(on)
        bnd = [(a, b) for (a, b), rows in key.items() if a in S and b in S and len(rows) == 1]
        nb = {v: [] for v in on}
        for a, b in bnd:
            nb[a].append(b); nb[b].append(a)
        ok = len(on) >= 3 and len(bnd) == len(on) and all(len(nb[v]) == 2 for v in on); L = []
        if ok:
            L = [on[0]]; prev = None; cur = on[0]
            while True:
                nx = [w for w in nb[cur] if w != prev]
                if not nx:
                    ok = False; break
                prev, cur = cur, nx[0]
                if cur == L[0]:
                    break
                if cur in L or len(L) > len(on):
                    ok = False; break
                L.append(cur)
            ok = ok and len(L) == len(on)
        if ok and area(X6[L]) < 0:
            L = L[::-1]
        info['cornerOnCircle'].append(len(on)); info['allOnCircle'].append(int(len(onAll))); info['chords'].append(len(bnd)); info['singleCycle'].append(bool(ok))
        ck['H1_count152'] &= bool(ok and len(bnd) == NEXP and len(L) == NEXP and len(on) == NEXP)
        P = np.asarray(parents[k], dtype=float); okH2 = False; da = md = None; bw = False
        if ok and P.ndim == 2 and P.shape[1] == 2 and len(P) == len(L):
            P = P[np.argsort(np.mod(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]), 2 * np.pi))]
            if area(P) < 0:
                P = P[::-1]
            d = np.linalg.norm(X6[L] - P[0], axis=1); a = int(np.argmin(d)); da = float(d[a]); Lc = L[a:] + L[:a]
            md = float(np.max(np.abs(X6[Lc] - P))); bw = bool(np.array_equal(X6[Lc], P)); okH2 = da <= TOLC and md <= TOLC
        info['anchorDistance_mm'].append(da); info['maxComponentDiff_mm'].append(md); info['bitwise'].append(bw); ck['H2_parentCoordinates'] &= bool(okH2)
        Ls = set(L); un = [int(v) for v in onAll if int(v) not in Ls]; info['unassociatedOnCircle'].append(len(un))
        okE = ok and not un; mx = 0.0
        for a, b in bnd:
            rows = key[(a, b)]; d = float(np.linalg.norm(X6[E[rows[0], 2]] - 0.5 * (X6[a] + X6[b]))); mx = max(mx, d); okE &= d <= TOLON
        pos = {v: i for i, v in enumerate(L)}; nc = 0
        if ok:
            for (a, b) in key:
                if a in S and b in S:
                    dp = abs(pos[a] - pos[b]); nc += int(not (dp == 1 or dp == len(L) - 1))
        info['nonConsecutiveEdges'].append(nc); info['midsideMax_mm'].append(mx); ck['H3_noUncontrolledNodes'] &= bool(okE and nc == 0)
        vb = ob = 0
        if ok:
            for i in range(len(L)):
                a0, b0 = L[i], L[(i + 1) % len(L)]; rows = key.get((min(a0, b0), max(a0, b0)), [])
                if len(rows) != 1:
                    vb += 1; continue
                e = int(el[rows[0]]); ab = X6[b0] - X6[a0]; sd = lambda x: ab[0] * (x[1] - X6[a0][1]) - ab[1] * (x[0] - X6[a0][0])
                vb += int(not (sd(c) > 0 and sd(G[e]) < 0))
                t = [int(x) for x in T6[e, :3]]; ia, ib = t.index(a0), t.index(b0); p0, p1 = (X6[a0], X6[b0]) if (ib - ia) % 3 == 1 else (X6[b0], X6[a0])
                vb += int(area(X6[t]) <= 0 or (p1[0] - p0[0]) * (c[1] - p0[1]) - (p1[1] - p0[1]) * (c[0] - p0[0]) >= 0)
                ob += int(own[e] != k + 1)
        else:
            vb = 1
        ins = int(np.sum(np.linalg.norm(G - c, axis=1) < RH)); co = float(np.linalg.norm(X6[L].mean(axis=0) - c)) if ok else None
        info['voidSideDefects'].append(vb); info['ownerDefects'].append(ob); info['centroidsInside'].append(ins); info['centroidOffset_mm'].append(co)
        ck['H4_voidSideOwnership'] &= bool(ok and vb == 0 and ob == 0 and ins == 0 and co <= 1e-6)
    ck['H5_equalCountsAllHoles'] = len(set(info['chords'])) == 1 and min(info['chords']) > 0
    ck = {k: bool(v) for k, v in ck.items()}
    return {'checks': ck, 'info': info, 'pass': all(ck.values()), 'failed': [k for k, v in ck.items() if not v], 'nExpected': NEXP,
            'tolerances': {'H2_hard_mm': TOLC, 'onCircle_mm': TOLON, 'centroid_mm': 1e-6}, 'bitwiseIsCriterion': False}


def rawdir(d):
    IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(d, 'RAW_INDEX.json'), encoding='utf-8'))}
    return lambda n: np.fromfile(os.path.join(d, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == '--attempt':
        XD, REPO, OUT = sys.argv[2:5]; rd = rawdir(XD); pins = json.load(open(os.path.join(XD, 'PARENT_PINS.json'), encoding='utf-8'))
        sp = os.path.join(REPO, *pins['state'].split('/')); stOK = os.path.isfile(sp) and hashlib.sha256(open(sp, 'rb').read()).hexdigest() == pins['stateSHA256'].lower()
        r = verify(rd('X6'), rd('T6').astype(int) - 1, rd('owner').ravel().astype(int), [rd(f'parentHole{k + 1}') for k in range(3)])
        r['schema'] = 'NewMetacomp.G2.LP2B2_1.HoleVerify.v2d.r1'; r['parentStatePinVerified'] = bool(stOK); r['pass'] = bool(r['pass'] and stOK)
        if not stOK:
            r['failed'].append('PARENT_PIN')
        json.dump(r, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
        print('HOLE_VERIFY', 'PASS' if r['pass'] else 'FAIL', r['failed'], r['info']['chords'], 'maxDiff', r['info']['maxComponentDiff_mm'], 'bitwise', r['info']['bitwise'])
        sys.exit(0)
    assert mode == '--controls'
    REPO, OUT = sys.argv[2:4]; V2 = os.path.join(REPO, 'outputs', 'g2_lp2b2_1_v2'); XD = os.path.join(V2, 'interface_audit_v2c')
    IDX = json.load(open(os.path.join(XD, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
    def rd(tag, n):
        fs = {x['file'][:-4]: x for x in IDX[tag]['files']}; x = fs[n]
        return np.fromfile(os.path.join(XD, tag, x['file']), dtype='<f8').reshape([int(s) for s in x['shape']], order='F')
    load = lambda t: (rd(t, 'X6'), rd(t, 'T6').astype(int) - 1, rd(t, 'annulusOf').ravel().astype(int))
    par = lambda t: [rd(t, f'stateHole{k + 1}') for k in range(3)]
    def ex(d):
        r = rawdir(d); return r('X6'), r('T6').astype(int) - 1, r('owner').ravel().astype(int)
    def mids(Y, T6):
        for a, b, m in ((0, 1, 3), (1, 2, 4), (2, 0, 5)):
            Y[T6[:, m]] = 0.5 * (Y[T6[:, a]] + Y[T6[:, b]])
        return Y
    res = {'schema': 'NewMetacomp.G2.LP2B2_1.HoleVerifyControls.v2d.r1', 'meshesGenerated': 0, 'controls': {}}
    def add(name, r, exp_pass, exp_failed=None, must_contain=None):
        r['expectedPass'] = exp_pass; ok = r['pass'] == exp_pass
        if exp_failed is not None:
            ok = ok and r['failed'] == exp_failed; r['expectedFailedExactly'] = exp_failed
        if must_contain is not None:
            ok = ok and all(m in r['failed'] for m in must_contain); r['expectedFailedContains'] = must_contain
        r['asExpected'] = bool(ok); res['controls'][name] = r
    for t in ['S11_H', 'S11_stiff13', 'S11_soft2', 'S11_soft1']:
        add('P_' + t, verify(*load(t), par(t)), True)
    add('P_H_S12_pilot_holes', verify(*load('S12_H_pilot'), par('S11_H')), True)
    add('P_E1', verify(*ex(os.path.join(V2, 'experiment_v2c', 'E1', 'export')), par('S11_soft1')), True)
    add('P_E2', verify(*ex(os.path.join(V2, 'experiment_v2c', 'E2', 'export')), par('S11_soft1')), True)
    add('N_E3_156', verify(*ex(os.path.join(V2, 'experiment_v2c_e3', 'E3', 'export')), par('S11_soft1')), False, exp_failed=['H1_count152', 'H2_parentCoordinates'])
    X6, T6, own = load('S11_soft1'); PS = par('S11_soft1'); c1 = CEN[0]; n3 = int(T6[:, :3].max()) + 1
    add('P_parentCyclicShiftAndReversed', verify(X6, T6, own, [np.roll(PS[0], 37, axis=0)[::-1], PS[1], PS[2]]), True)
    v = np.array([i for i in np.where(np.abs(np.linalg.norm(X6 - c1, axis=1) - RH) <= TOLON)[0] if i < n3])
    ang = np.mod(np.arctan2(X6[v, 1] - c1[1], X6[v, 0] - c1[0]), 2 * np.pi); j0 = int(v[np.argmin(np.minimum(ang, 2 * np.pi - ang))])
    def tangential(Y, j, s):
        q = Y[j] - c1; tn = np.array([-q[1], q[0]]) / np.linalg.norm(q); q2 = q + s * tn; Y[j] = c1 + RH * q2 / np.linalg.norm(q2); return Y
    Y = X6.copy(); Y[j0] = Y[j0] + np.array([0.0, -5e-13]); Y = mids(Y, T6)
    add('P_wrapAroundWithinTolerance_5e-13', verify(Y, T6, own, PS), True)
    Y = mids(tangential(X6.copy(), j0, 2e-12), T6); add('N_displaced_2e-12', verify(Y, T6, own, PS), False, exp_failed=['H2_parentCoordinates'])
    t_ = np.radians(0.5); Rm = np.array([[np.cos(t_), np.sin(t_)], [-np.sin(t_), np.cos(t_)]]); Y = X6.copy(); Y[v] = c1 + (Y[v] - c1) @ Rm; Y = mids(Y, T6)
    add('N_rotated152_0p5deg', verify(Y, T6, own, PS), False, exp_failed=['H2_parentCoordinates'])
    Y = X6.copy(); Y[v] = Y[v] + np.array([1e-9 * 0.5, 0.0]); Y = mids(Y, T6)
    add('N_translated_5e-10', verify(Y, T6, own, PS), False, must_contain=['H2_parentCoordinates'])
    E = np.concatenate([T6[:, [0, 1]], T6[:, [1, 2]], T6[:, [2, 0]]]); el = np.tile(np.arange(len(T6)), 3); vs = set(v.tolist())
    adj = sorted({int(el[i]) for i, (a, b) in enumerate(E) if a in vs and b in vs})
    o2 = own.copy(); o2[adj[0]] = 0; add('N_wrongOwner', verify(X6, T6, o2, PS), False, exp_failed=['H4_voidSideOwnership'])
    T2 = T6.copy(); e = adj[0]; T2[e, [1, 2]] = T6[e, [2, 1]]; T2[e, [3, 5]] = T6[e, [5, 3]]   # clockwise adjacent element (same edges, reversed orientation)
    add('N_wrongOrientationAdjacent', verify(X6, T2, own, PS), False, exp_failed=['H4_voidSideOwnership'])
    Y = X6.copy(); jm = int(v[5]); Y[jm] = c1 + (Y[jm] - c1) * (1 - 1e-6 / RH); Y = mids(Y, T6)
    add('N_missingChord', verify(Y, T6, own, PS), False, must_contain=['H1_count152'])
    keep = np.ones(len(T6), bool); keep[adj[1]] = False
    add('N_deletedAdjacentElement', verify(X6, T6[keep], own[keep], PS), False, must_contain=['H1_count152'])
    cand = [int(T6[e, m]) for e in adj for (a, b, m) in ((0, 1, 3), (1, 2, 4), (2, 0, 5)) if (T6[e, a] in vs) != (T6[e, b] in vs)]
    Y = X6.copy(); mx = cand[0]; q = Y[mx] - c1; Y[mx] = c1 + RH * q / np.linalg.norm(q)
    add('N_extraOnCircleNode', verify(Y, T6, own, PS), False, exp_failed=['H3_noUncontrolledNodes'])
    # element inside the hole: three loop vertices joined by a new T6 (void-side element)
    Ls = v[np.argsort(ang)]; a_, b_, c_ = int(Ls[0]), int(Ls[50]), int(Ls[100]); Y = np.vstack([X6, 0.5 * (X6[a_] + X6[b_]), 0.5 * (X6[b_] + X6[c_]), 0.5 * (X6[c_] + X6[a_])])
    nn = len(X6); T3n = np.vstack([T6, [a_, b_, c_, nn, nn + 1, nn + 2]]); o3 = np.append(own, 1)
    add('N_elementInsideHole', verify(Y, T3n, o3, PS), False, must_contain=['H3_noUncontrolledNodes', 'H4_voidSideOwnership'])
    res['allAsExpected'] = all(r['asExpected'] for r in res['controls'].values()); res['count'] = len(res['controls'])
    json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
    for k_, r in res['controls'].items():
        print(k_, 'pass' if r['pass'] else 'FAIL', r['failed'], r['info']['chords'], 'asExpected', r['asExpected'])
    print('ALL_AS_EXPECTED', res['allAsExpected'], res['count'])
