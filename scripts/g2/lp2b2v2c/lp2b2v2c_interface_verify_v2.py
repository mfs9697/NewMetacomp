"""Independent Python verifier of the v2c interface checks I1-I5, versioned correction (LP2-B2.1-WP2-R3B, review 6102753972 items 3, 4) of
lp2b2v2c_interface_verify.py, which is preserved. numpy only; no MATLAB function reused; read-only; no rotation, fitting or node movement.
The interface of ring k is found from the mesh itself: corner nodes within 1e-9 mm of the circle, joined into a loop by MESH EDGES (each such
node must have exactly two on-circle corner neighbours along mesh edges, one closed cycle), oriented counter-clockwise.
 I1 76 on-circle corner nodes forming one closed cycle of 76 mesh-edge chords
 I2 same count as the parent; cyclic correspondence anchored at the loop vertex nearest the first parent vertex (anchor distance <= 1e-12 mm),
    same orientation; max component |dx| <= 1e-12 mm (HARD, investigator decision); bitwise equality recorded separately (informative)
 I3 every node (corner or midside) within 1e-9 mm of the circle belongs to the loop; every chord is shared by exactly two T6 with one common
    midside at the chord midpoint (<= 1e-9 mm). A conforming loop with the wrong vertex set passes I3 and fails I1 / I2
 I4 signed chord-side test along the counter-clockwise loop: the element whose centroid is on the centre side of chord a->b is owned by the
    ring, the other by the matrix; vertex centroid within 1e-6 mm of the centre
 I5 equal chord counts on all rings
Modes:
 --attempt <exportDir> <execRepo> <out.json>   ONE attempt: RAW_INDEX.json with X6, T6, owner, parentRing1..3; PARENT_PINS.json whose STATE
                                               SHA-256 is recomputed from <execRepo>; JSON hard verdict 'pass' (E1, E2, future S12 pilots)
 --controls <r3aExportDir> <freezeDir> <out.json>  software controls on existing records (no mesh)
usage: python -P lp2b2v2c_interface_verify_v2.py --attempt ... | --controls ..."""
import hashlib, json, os, sys
import numpy as np
TOLC, TOLON = 1e-12, 1e-9
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RR = 19.05


def verify(X6, T6, own, parents):
    n3 = int(T6[:, :3].max()) + 1
    E = np.concatenate([T6[:, [0, 1, 3]], T6[:, [1, 2, 4]], T6[:, [2, 0, 5]]]); el = np.tile(np.arange(len(T6)), 3)
    key = {}
    for i, (a, b, m) in enumerate(E):
        key.setdefault((int(min(a, b)), int(max(a, b))), []).append(i)
    ck = dict(I1_count76=True, I2_parentCoordinates=True, I3_noUncontrolledNodes=True, I4_ownershipSides=True, I5_equalCountsAllRings=True)
    info = {f: [] for f in ('cornerOnCircle', 'chords', 'singleCycle', 'anchorDistance_mm', 'maxComponentDiff_mm', 'bitwise', 'unassociatedOnCircle', 'wrongSideOwners', 'centroidOffset_mm')}
    for k in range(3):
        c = CEN[k]; onAll = np.where(np.abs(np.linalg.norm(X6 - c, axis=1) - RR) <= TOLON)[0]; on = [int(v) for v in onAll if v < n3]; S = set(on)
        nb = {v: [] for v in on}
        for (a, b) in key:
            if a in S and b in S:
                nb[a].append(b); nb[b].append(a)
        ok = len(on) >= 3 and all(len(nb[v]) == 2 for v in on); L = []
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
        if ok:
            Q = X6[L]; A = 0.5 * np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])
            if A < 0:
                L = L[::-1]
        info['cornerOnCircle'].append(len(on)); info['chords'].append(len(L) if ok else 0); info['singleCycle'].append(bool(ok))
        ck['I1_count76'] &= bool(ok and len(L) == 76)
        P = np.asarray(parents[k], dtype=float); okI2 = False; da = md = None; bw = False
        if ok and len(P) == len(L):
            P = P[np.argsort(np.mod(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]), 2 * np.pi))]
            if 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0:
                P = P[::-1]
            d = np.linalg.norm(X6[L] - P[0], axis=1); a = int(np.argmin(d)); da = float(d[a]); Lc = L[a:] + L[:a]
            md = float(np.max(np.abs(X6[Lc] - P))); bw = bool(np.array_equal(X6[Lc], P)); okI2 = da <= TOLC and md <= TOLC
        info['anchorDistance_mm'].append(da); info['maxComponentDiff_mm'].append(md); info['bitwise'].append(bw); ck['I2_parentCoordinates'] &= bool(okI2)
        un = [int(v) for v in onAll if int(v) not in set(L)]; info['unassociatedOnCircle'].append(len(un)); okE = ok and not un; bad = 0 if ok else 1
        for i in range(len(L) if ok else 0):
            a0, b0 = L[i], L[(i + 1) % len(L)]; rows = key.get((min(a0, b0), max(a0, b0)), [])
            okE &= len(rows) == 2 and E[rows[0], 2] == E[rows[1], 2] and np.linalg.norm(X6[E[rows[0], 2]] - 0.5 * (X6[a0] + X6[b0])) <= TOLON
            if len(rows) != 2:
                bad += 1; continue
            ab = X6[b0] - X6[a0]; sd = lambda x: ab[0] * (x[1] - X6[a0][1]) - ab[1] * (x[0] - X6[a0][0]); sc = np.sign(sd(c))
            g = [X6[T6[el[r], :3]].mean(axis=0) for r in rows]; s = [np.sign(sd(x)) for x in g]
            if s[0] == s[1] or 0 in s:
                bad += 1; continue
            ein, eout = (el[rows[0]], el[rows[1]]) if s[0] == sc else (el[rows[1]], el[rows[0]])
            bad += int(own[ein] != k + 1) + int(own[eout] != 0)
        ck['I3_noUncontrolledNodes'] &= bool(okE); info['wrongSideOwners'].append(bad)
        co = float(np.linalg.norm(X6[L].mean(axis=0) - c)) if ok else None; info['centroidOffset_mm'].append(co)
        ck['I4_ownershipSides'] &= bool(ok and bad == 0 and co <= 1e-6)
    ck['I5_equalCountsAllRings'] = len(set(info['chords'])) == 1 and min(info['chords']) > 0
    ck = {k: bool(v) for k, v in ck.items()}
    return {'checks': ck, 'info': info, 'pass': all(ck.values()), 'failed': [k for k, v in ck.items() if not v], 'tolerances': {'I2_hard_mm': TOLC, 'onCircle_mm': TOLON, 'centroid_mm': 1e-6},
            'bitwiseIsCriterion': False}


def rawdir(d):
    IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(d, 'RAW_INDEX.json'), encoding='utf-8'))}
    return lambda n: np.fromfile(os.path.join(d, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')


mode = sys.argv[1]
if mode == '--attempt':
    XD, REPO, OUT = sys.argv[2:5]; rd = rawdir(XD); pins = json.load(open(os.path.join(XD, 'PARENT_PINS.json'), encoding='utf-8'))
    sp = os.path.join(REPO, *pins['state'].split('/')); stOK = os.path.isfile(sp) and hashlib.sha256(open(sp, 'rb').read()).hexdigest() == pins['stateSHA256'].lower()
    r = verify(rd('X6'), rd('T6').astype(int) - 1, rd('owner').ravel().astype(int), [rd(f'parentRing{k + 1}') for k in range(3)])
    r['schema'] = 'NewMetacomp.G2.LP2B2_1.InterfaceVerify.v2c.r1'; r['parentStatePinVerified'] = bool(stOK); r['pass'] = bool(r['pass'] and stOK)
    if not stOK:
        r['failed'].append('PARENT_PIN')
    json.dump(r, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
    print('VERIFY', 'PASS' if r['pass'] else 'FAIL', r['failed'], r['info']['chords'], 'maxDiff', r['info']['maxComponentDiff_mm'], 'bitwise', r['info']['bitwise'])
    sys.exit(0)
assert mode == '--controls'
XD, FD, OUT = sys.argv[2:5]; IDX = json.load(open(os.path.join(XD, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
def rd(tag, n):
    fs = {x['file'][:-4]: x for x in IDX[tag]['files']}; x = fs[n]
    return np.fromfile(os.path.join(XD, tag, x['file']), dtype='<f8').reshape([int(s) for s in x['shape']], order='F')
load = lambda t: (rd(t, 'X6'), rd(t, 'T6').astype(int) - 1, rd(t, 'annulusOf').ravel().astype(int))
par = lambda t: [rd(t, f'stateRing{k + 1}') for k in range(3)]
def mids(Y, T6):
    for a, b, m in ((0, 1, 3), (1, 2, 4), (2, 0, 5)):
        Y[T6[:, m]] = 0.5 * (Y[T6[:, a]] + Y[T6[:, b]])
    return Y
res = {'schema': 'NewMetacomp.G2.LP2B2_1.InterfaceVerifyControls.v2c.r1', 'controls': {}}
def add(name, r, exp_pass, exp_failed=None, must_contain=None):
    r['expectedPass'] = exp_pass
    ok = r['pass'] == exp_pass
    if exp_failed is not None:
        ok = ok and r['failed'] == exp_failed; r['expectedFailedExactly'] = exp_failed
    if must_contain is not None:
        ok = ok and all(m in r['failed'] for m in must_contain); r['expectedFailedContains'] = must_contain
    r['asExpected'] = bool(ok); res['controls'][name] = r
for t in ['S11_H', 'S11_stiff13', 'S11_soft2', 'S11_soft1']:
    add('P_' + t, verify(*load(t), par(t)), True)
add('N1_H_S12_78', verify(*load('S12_H_pilot'), par('S11_H')), False, must_contain=['I1_count76', 'I2_parentCoordinates'])
X6, T6, own = load('S11_soft1'); c1 = CEN[0]; n3 = int(T6[:, :3].max()) + 1
v = np.array([i for i in np.where(np.abs(np.linalg.norm(X6 - c1, axis=1) - RR) <= TOLON)[0] if i < n3])
ang = np.mod(np.arctan2(X6[v, 1] - c1[1], X6[v, 0] - c1[0]), 2 * np.pi); j0 = int(v[np.argmin(np.minimum(ang, 2 * np.pi - ang))])   # vertex at 0 deg
def tangential(Y, j, s):
    q = Y[j] - c1; tn = np.array([-q[1], q[0]]) / np.linalg.norm(q); q2 = q + s * tn; Y[j] = c1 + RR * q2 / np.linalg.norm(q2); return Y
Y = X6.copy(); Y[j0] = Y[j0] + np.array([0.0, -5e-13]); Y = mids(Y, T6)
add('P_wrapAroundWithinTolerance_5e-13', verify(Y, T6, own, par('S11_soft1')), True)
Y = mids(tangential(X6.copy(), j0, 2e-12), T6); add('N_displaced_2e-12', verify(Y, T6, own, par('S11_soft1')), False, exp_failed=['I2_parentCoordinates'])
t_ = np.radians(0.5); Rm = np.array([[np.cos(t_), np.sin(t_)], [-np.sin(t_), np.cos(t_)]]); Y = X6.copy(); Y[v] = c1 + (Y[v] - c1) @ Rm; Y = mids(Y, T6)
add('N_rotated76_0p5deg', verify(Y, T6, own, par('S11_soft1')), False, exp_failed=['I2_parentCoordinates'])
# wrong ownership: the inner element of one ring-1 chord relabelled matrix
E = np.concatenate([T6[:, [0, 1]], T6[:, [1, 2]], T6[:, [2, 0]]]); el = np.tile(np.arange(len(T6)), 3); vs = set(v.tolist())
inner = [el[i] for i, (a, b) in enumerate(E) if a in vs and b in vs and own[el[i]] == 1]
o2 = own.copy(); o2[inner[0]] = 0; add('N_wrongOwner', verify(X6, T6, o2, par('S11_soft1')), False, exp_failed=['I4_ownershipSides'])
# missing interface chord: one ring-1 vertex moved 1e-6 mm radially inward (off the circle)
Y = X6.copy(); jm = int(v[5]); Y[jm] = c1 + (Y[jm] - c1) * (1 - 1e-6 / RR); Y = mids(Y, T6)
add('N_missingChord', verify(Y, T6, own, par('S11_soft1')), False, must_contain=['I1_count76'])
# uncontrolled extra node: the midside node of a non-chord edge incident to a ring-1 vertex placed on the circle
cand = [T6[e, m] for e in range(len(T6)) for (a, b, m) in ((0, 1, 3), (1, 2, 4), (2, 0, 5)) if (T6[e, a] in vs) != (T6[e, b] in vs)]
Y = X6.copy(); mx = int(cand[0]); q = Y[mx] - c1; Y[mx] = c1 + RR * q / np.linalg.norm(q)
add('N_extraOnCircleNode', verify(Y, T6, own, par('S11_soft1')), False, exp_failed=['I3_noUncontrolledNodes'])
res['allAsExpected'] = all(r['asExpected'] for r in res['controls'].values())
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for k_, r in res['controls'].items():
    print(k_, 'pass' if r['pass'] else 'FAIL', r['failed'], r['info']['chords'], 'asExpected', r['asExpected'])
print('ALL_AS_EXPECTED', res['allAsExpected'])
