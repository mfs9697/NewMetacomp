"""Independent Python verifier of the PROSPECTIVE v2c interface-preservation checks I1-I5 (numpy only; no MATLAB function reused; read-only).
Inputs are raw arrays (X6, T6, annulusOf) and the parent clearance polygons. Interface vertices are found from the mesh itself (corner nodes within
1e-9 mm of the circle), not from the MATLAB phase map.
 I1 76 corner nodes on every ring circle and 76 interface chords (consecutive vertices joined by a mesh edge)
 I2 cyclically ordered vertices equal the parent polygon, max |dx| <= 1e-12 mm
 I3 no other node (corner or midside) within 1e-9 mm of a circle; each chord is shared by exactly two T6 with one common midside at the chord midpoint
 I4 the element on the centre side of each chord is owned by the ring, the other by the matrix; vertex centroid within 1e-6 mm of the centre
 I5 equal chord counts on all rings
Software controls run by --controls <exportDir>: the four accepted S11 parents (pass), the failed H S12 mesh (fail), S11 soft1 with the ring-1
interface rotated by 0.5 deg (76 nodes at altered coordinates: fail I2 only) and with one vertex moved 1e-9 mm along the circle (fail I2 only).
usage: python -P lp2b2v2c_interface_verify.py --controls <exportDir> <freezeDir> <out.json>"""
import json, os, sys
import numpy as np
_, XD, FD, OUT = sys.argv[1:5]
IDX = json.load(open(os.path.join(XD, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
G = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8'))['geometry']; CEN = np.array(G['centres_mm']); RR = G['ringR_mm']


def rd(tag, n):
    fs = {x['file'][:-4]: x for x in IDX[tag]['files']}; x = fs[n]
    return np.fromfile(os.path.join(XD, tag, x['file']), dtype='<f8').reshape([int(s) for s in x['shape']], order='F')


def verify(X6, T6, own, parents):
    n3 = int(T6[:, :3].max()) + 1; E = np.concatenate([T6[:, [0, 1, 3]], T6[:, [1, 2, 4]], T6[:, [2, 0, 5]]]); el = np.tile(np.arange(len(T6)), 3)
    key = {}
    for i, (a, b, m) in enumerate(E):
        key.setdefault((min(a, b), max(a, b)), []).append(i)
    ck = {'I1_count76': True, 'I2_parentCoordinates': True, 'I3_noUncontrolledNodes': True, 'I4_ownershipCentroid': True, 'I5_equalCountsAllRings': True}; info = {'chords': [], 'maxParentDiff_mm': [], 'centroidOffset_mm': []}
    for k in range(3):
        c = CEN[k]; d = np.abs(np.linalg.norm(X6 - c, axis=1) - RR); on = np.where(d <= 1e-9)[0]; v = on[on < n3]
        v = v[np.argsort(np.mod(np.arctan2(X6[v, 1] - c[1], X6[v, 0] - c[0]), 2 * np.pi))]
        chords = [(v[i], v[(i + 1) % len(v)]) for i in range(len(v)) if (min(v[i], v[(i + 1) % len(v)]), max(v[i], v[(i + 1) % len(v)])) in key]
        info['chords'].append(len(chords)); ck['I1_count76'] &= len(v) == 76 and len(chords) == 76 and len(on) == 76
        P = np.asarray(parents[k]); P = P[np.argsort(np.mod(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]), 2 * np.pi))]
        if len(P) == len(v):
            dd = float(np.max(np.abs(X6[v] - P))); info['maxParentDiff_mm'].append(dd); ck['I2_parentCoordinates'] &= dd <= 1e-12
        else:
            info['maxParentDiff_mm'].append(None); ck['I2_parentCoordinates'] = False
        okE = len(on) == len(v); okO = True
        for a, b in chords:
            rows = key[(min(a, b), max(a, b))]
            okE &= len(rows) == 2 and E[rows[0], 2] == E[rows[1], 2] and np.linalg.norm(X6[E[rows[0], 2]] - 0.5 * (X6[a] + X6[b])) <= 1e-9
            if len(rows) == 2:
                cs = [X6[T6[el[r], :3]].mean(axis=0) for r in rows]; inner = int(np.argmin([np.linalg.norm(x - c) for x in cs]))
                okO &= own[el[rows[inner]]] == k + 1 and own[el[rows[1 - inner]]] == 0
        ck['I3_noUncontrolledNodes'] &= bool(okE)
        co = float(np.linalg.norm(X6[v].mean(axis=0) - c)); info['centroidOffset_mm'].append(co); ck['I4_ownershipCentroid'] &= bool(okO) and co <= 1e-6
    ck['I5_equalCountsAllRings'] = len(set(info['chords'])) == 1
    ck = {k: bool(v) for k, v in ck.items()}
    return {'checks': ck, 'info': info, 'pass': all(ck.values()), 'failed': [k for k, v in ck.items() if not v]}


def load(tag):
    return rd(tag, 'X6'), rd(tag, 'T6').astype(int) - 1, rd(tag, 'annulusOf').ravel().astype(int)


par = lambda tag: [rd(tag, f'stateRing{k + 1}') for k in range(3)]
res = {'schema': 'NewMetacomp.G2.LP2B2_1.InterfaceVerifyControls.v2c', 'controls': {}}
for t in ['S11_H', 'S11_stiff13', 'S11_soft2', 'S11_soft1']:
    r = verify(*load(t), par(t)); r['expectedPass'] = True; r['asExpected'] = r['pass']; res['controls']['P_' + t] = r
r = verify(*load('S12_H_pilot'), par('S11_H')); r['expectedPass'] = False; r['asExpected'] = not r['pass']; res['controls']['N1_H_S12_78'] = r
X6, T6, own = load('S11_soft1'); c1 = CEN[0]; v = np.where((np.abs(np.linalg.norm(X6 - c1, axis=1) - RR) <= 1e-9))[0]
for name in ('N2_rotated76_0p5deg', 'N3_oneVertex1em9mm'):
    Y = X6.copy()
    if name.startswith('N2'):
        t = np.radians(0.5); Rm = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]]); Y[v] = c1 + (Y[v] - c1) @ Rm
    else:
        j = v[0]; q = Y[j] - c1; tn = np.array([-q[1], q[0]]) / np.linalg.norm(q); q2 = q + 1e-9 * tn; Y[j] = c1 + RR * q2 / np.linalg.norm(q2)
    for a, b, m in ((0, 1, 3), (1, 2, 4), (2, 0, 5)):
        Y[T6[:, m]] = 0.5 * (Y[T6[:, a]] + Y[T6[:, b]])
    r = verify(Y, T6, own, par('S11_soft1')); r['expectedFailedExactly'] = ['I2_parentCoordinates']; r['asExpected'] = (not r['pass']) and r['failed'] == ['I2_parentCoordinates']; res['controls'][name] = r
res['allAsExpected'] = all(v['asExpected'] for v in res['controls'].values())
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for k, v in res['controls'].items():
    print(k, 'pass' if v['pass'] else 'FAIL', v['failed'], v['info']['chords'], 'asExpected', v['asExpected'])
print('ALL_AS_EXPECTED', res['allAsExpected'])
