"""Independent check of the four frozen S12 candidates (Python + numpy; no MATLAB function reused). Reads the freeze record
(S12_CANDIDATES.json) and its raw float64 exports; writes one JSON.
Per candidate (H, stiff13, soft2, soft1):
 - MTS root from the parent K_I, K_II (cancellation-free form), stationarity, tensile maximum; S12 tip = S11 tip + 4 (cos t + sin n),
   bitwise/1e-12 against the exported polyline; the S12 polyline is the parent polyline plus that tip;
 - FULL candidate polyline (all 13 segments) distances to every actual ring and hole polygon (closed polygons, exact segment-segment),
   and the inside test; distances to the nominal ring and hole circles; to the specimen boundary;
 - at the S12 tip: protected collar (r = 3.3 mm) and core (3.0) margins to every actual ring/hole polygon and to the plate, the q support
   (outer radius 2.6 mm of every inherited annulus) margin, and the legacy guide gaps ||tip - c_i|| - 19.05 - 15 (original 1 mm guard);
 - polygon validity: vertices on the circle (1e-9 mm), 76 ring / 152 hole vertices, convex, counter-clockwise or clockwise consistently.
Any discrepancy against the MATLAB record is a problem (HOLD).
usage: python -P lp2b2_candidates_check.py <freezeDir> <out.json>"""
import json, math, os, sys
import numpy as np
FD, OUT = sys.argv[1:3]
F = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8'))
IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(FD, 'raw', 'RAW_INDEX.json'), encoding='utf-8'))}


def raw(n):
    x = IX[n]; a = np.fromfile(os.path.join(FD, 'raw', x['file']), dtype='<f8'); s = [int(v) for v in x['shape']]
    return a.reshape(s, order='F')


geo = F['geometry']; C = np.array(geo['centres_mm']); Rr, Rh = geo['ringR_mm'], geo['holeR_mm']; W, Hh = geo['plate_mm']
Rg = geo['tipGuideRadius_mm']; minGap = geo['guard']['minGap_mm']; qOuter = max(r[1] for r in geo['qAnnuli_mm'])


def mts(KI, KII):
    th = 2.0 * math.atan(-2.0 * KII / (KI + math.sqrt(KI * KI + 8.0 * KII * KII)))
    st = abs(KI * math.sin(th) + KII * (3 * math.cos(th) - 1)) / math.hypot(KI, KII)
    f = lambda x: math.cos(x / 2) * (KI * math.cos(x / 2) ** 2 - 1.5 * KII * math.sin(x)); h = 1e-6
    return th, st, f(th) > 0 and (f(th + h) - 2 * f(th) + f(th - h)) / h / h < 0


def pseg(p, a, b):
    v = b - a; l = min(1.0, max(0.0, float(np.dot(p - a, v) / np.dot(v, v)))); return float(np.linalg.norm(p - (a + l * v)))


def orient(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def sseg(a, b, c, d):
    if orient(a, b, c) * orient(a, b, d) < 0 and orient(c, d, a) * orient(c, d, b) < 0:
        return 0.0
    return min(pseg(a, c, d), pseg(b, c, d), pseg(c, a, b), pseg(d, a, b))


def inside(p, Q):
    x, y = p; c = False
    for i in range(len(Q)):
        x1, y1 = Q[i]; x2, y2 = Q[(i + 1) % len(Q)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def poly_dist_point(p, Q):
    return min(pseg(p, Q[i], Q[(i + 1) % len(Q)]) for i in range(len(Q)))


def poly_dist_path(Pl, Q):
    return min(sseg(Pl[k], Pl[k + 1], Q[i], Q[(i + 1) % len(Q)]) for k in range(len(Pl) - 1) for i in range(len(Q)))


def valid(Q, c, R, n):
    r = np.linalg.norm(Q - c, axis=1); ang = np.unwrap(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0]))
    d = np.diff(ang)
    return bool(len(Q) == n and np.max(np.abs(r - R)) <= 1e-9 and (np.all(d > 0) or np.all(d < 0)))


res = {'schema': 'NewMetacomp.G2.LP2B2_1.S12CandidatesIndependent.v1', 'cases': {}, 'problems': []}
for cid in F['order']:
    c = F['cases'][cid]; P = raw(cid + '_S12_poly'); P11 = raw(cid + '_S11_poly'); t12 = raw(cid + '_S12_tangent').ravel()
    pr = c['parent']; KI, KII = pr['KI'], pr['KII']; th, st, tens = mts(KI, KII)
    t = np.array(pr['tangent'], dtype=float).ravel(); n = np.array([-t[1], t[0]])
    tip = P11[-1] + 4.0 * (math.cos(th) * t + math.sin(th) * n)
    rings = [raw(f'{cid}_ring{h}') for h in (1, 2, 3)]; holes = [raw(f'{cid}_hole{h}') for h in (1, 2, 3)]
    e = {'mtsTheta_deg': math.degrees(th), 'stationarity': st, 'tensileMaximum': tens,
         'tipError_mm': float(np.linalg.norm(tip - P[-1])), 'prefixEqual': bool(np.array_equal(P[:-1], P11)),
         'tangentError': float(np.linalg.norm(t12 - (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2]))),
         'arc_mm': float(np.sum(np.linalg.norm(np.diff(P, axis=0), axis=1))),
         'polygonsValid': all(valid(rings[h], C[h], Rr, 76) for h in range(3)) and all(valid(holes[h], C[h], Rh, 152) for h in range(3))}
    e['polylineToRingPolygon_mm'] = [poly_dist_path(P, Q) for Q in rings]
    e['polylineToHolePolygon_mm'] = [poly_dist_path(P, Q) for Q in holes]
    e['lastSegmentToRingPolygon_mm'] = [poly_dist_path(P[-2:], Q) for Q in rings]
    e['lastSegmentToHolePolygon_mm'] = [poly_dist_path(P[-2:], Q) for Q in holes]
    e['tipToRingPolygon_mm'] = [poly_dist_point(P[-1], Q) for Q in rings]
    e['tipInsideAnyRingOrHole'] = any(inside(P[-1], Q) for Q in rings + holes)
    e['polylineToNominalRing_mm'] = [min(pseg(C[h], P[k], P[k + 1]) for k in range(len(P) - 1)) - Rr for h in range(3)]
    e['polylineToNominalHole_mm'] = [min(pseg(C[h], P[k], P[k + 1]) for k in range(len(P) - 1)) - Rh for h in range(3)]
    dC = np.linalg.norm(C - P[-1], axis=1)
    e['tipToNominalRing_mm'] = (dC - Rr).tolist(); e['legacyGuideGap_mm'] = (dC - Rr - Rg).tolist()
    e['legacyGuardPass'] = bool(np.min(dC - Rr - Rg) >= minGap)
    side = [P[-1][0], W - P[-1][0], P[-1][1], Hh - P[-1][1]]
    e['tipToPlate_mm'] = side; e['polylineToPlate_mm'] = float(min(min(p[0], W - p[0], p[1], Hh - p[1]) for p in P[1:]))
    e['collarMarginToRingPolygon_mm'] = [d - 3.3 for d in e['tipToRingPolygon_mm']]
    e['collarMarginToHolePolygon_mm'] = [poly_dist_point(P[-1], Q) - 3.3 for Q in holes]
    e['coreMarginToRingPolygon_mm'] = [d - 3.0 for d in e['tipToRingPolygon_mm']]
    e['qSupportMarginToRingPolygon_mm'] = [d - qOuter for d in e['tipToRingPolygon_mm']]
    e['collarMarginToPlate_mm'] = min(side) - 3.3
    lg = c['legacy']['metrics']
    cmp = {'tipToRingPolygon': np.max(np.abs(np.array(e['tipToRingPolygon_mm']) - np.array(lg['tipToRingPolygon_mm']))),
           'segmentToRingPolygon': np.max(np.abs(np.array(e['lastSegmentToRingPolygon_mm']) - np.array(lg['segmentToRingPolygon_mm']))),
           'segmentToHolePolygon': np.max(np.abs(np.array(e['lastSegmentToHolePolygon_mm']) - np.array(lg['segmentToHolePolygon_mm']))),
           'tipToNominalRing': np.max(np.abs(np.array(e['tipToNominalRing_mm']) - np.array(lg['tipToNominalRing_mm']))),
           'guideGap': np.max(np.abs(np.array(e['legacyGuideGap_mm']) - np.array(c['legacy']['guardGap_mm'])))}
    e['agreementWithMatlab_mm'] = {k: float(v) for k, v in cmp.items()}
    ok = (e['tipError_mm'] <= 1e-12 and e['prefixEqual'] and e['tangentError'] <= 1e-15 and st <= 1e-12 and tens and abs(e['arc_mm'] - 73.4) <= 1e-9
          and e['polygonsValid'] and min(e['polylineToRingPolygon_mm'] + e['polylineToHolePolygon_mm']) > 0 and not e['tipInsideAnyRingOrHole']
          and min(e['polylineToNominalRing_mm']) > 0 and e['polylineToPlate_mm'] > 0 and all(v <= 1e-12 for v in cmp.values())
          and min(e['collarMarginToRingPolygon_mm'] + e['collarMarginToHolePolygon_mm']) > 0 and e['collarMarginToPlate_mm'] > 0
          and min(e['qSupportMarginToRingPolygon_mm']) > 1.0 and abs(math.degrees(th) - c['forecast']['mtsTheta_deg']) <= 1e-12
          and e['legacyGuardPass'] == c['legacy']['guardPass'] and c['pass'])
    e['pass'] = bool(ok)
    if not ok:
        res['problems'].append(cid)
    res['cases'][cid] = e
res['pass'] = not res['problems'] and F['pass']
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for cid, e in res['cases'].items():
    print(cid, 'pass', e['pass'], 'tipErr %.1e' % e['tipError_mm'], 'ring1 poly(full) %.6f hole1 %.6f' % (e['polylineToRingPolygon_mm'][0], e['polylineToHolePolygon_mm'][0]),
          'guide gap1 %+.6f' % e['legacyGuideGap_mm'][0], 'q margin %.4f collar %.4f' % (e['qSupportMarginToRingPolygon_mm'][0], e['collarMarginToRingPolygon_mm'][0]))
print('CANDIDATES', 'PASS' if res['pass'] else 'FAIL', res['problems'])
