"""Independent check of the LP2-B2.1 analytic design records (Python + numpy; no MATLAB function reused).
For each frozen S12 candidate: rebuilds the buffered convex hull of D(tip, 15 + b) and D(c1, 19.05 + b) from first principles (external
common tangents from the support-line condition nu.(c - T) = r1 - r2), its area (two closed forms: Green integral and the trapezoid
+ sectors formula), the tangent points, the buffers to the original tip guide and to the ring-1 contour, the margins to rings 2-3 and to
the plate, and the crossings of the two crack banks (mitred offsets +-w, rim entry at eta = +-w, as the exterior engine) with the
boundary; the centre-line station of each crossing, its distance to the nearest polyline vertex, the crossing angle and the predicted
forced-pair mismatch. Then an ANALYTIC sweep of the tip radius r1 (14 ... 20 mm) of the bank-crossing distance to the nearest polyline
vertex (information for the reviewer; no parameter is chosen here). Compares with the MATLAB design record.
usage: python -P lp2b2_design_check.py <freezeDir> <designRecords.json> <out.json>"""
import json, math, os, sys
import numpy as np
FD, DRF, OUT = sys.argv[1:4]
F = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8')); DR = json.load(open(DRF, encoding='utf-8'))
IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(FD, 'raw', 'RAW_INDEX.json'), encoding='utf-8'))}


def raw(n):
    x = IX[n]; a = np.fromfile(os.path.join(FD, 'raw', x['file']), dtype='<f8'); return a.reshape([int(s) for s in x['shape']], order='F')


geo = F['geometry']; C = np.array(geo['centres_mm']); R = geo['ringR_mm']; W, H = geo['plate_mm']; w = 0.02; ro = 3.3
rot = lambda v: np.array([-v[1], v[0]])


def hull(T, r1, c, r2):
    d = np.linalg.norm(c - T); u = (c - T) / d; up = rot(u); sa = (r2 - r1) / d; ca = math.sqrt(1 - sa * sa)
    nus = [-sa * u + ca * up, -sa * u - ca * up]
    A = [T + r1 * nu for nu in nus]; B = [c + r2 * nu for nu in nus]
    for nu, a, b in zip(nus, A, B):   # support-line condition: both disks on nu.x <= h, touching
        h = nu @ a; assert abs(h - nu @ T - r1) < 1e-12 and abs(h - nu @ c - r2) < 1e-12 and abs(nu @ (b - a)) < 1e-12
    al = math.asin(sa); phi = math.atan2(u[1], u[0]); th = math.pi / 2 + al
    comps = [('arc', c, r2, phi - th, phi + th), ('seg', B[0], A[0]), ('arc', T, r1, phi + th, phi + 2 * math.pi - th), ('seg', A[1], B[1])]
    return dict(T=T, c=c, r1=r1, r2=r2, d=d, alpha=al, comps=comps, A=A, B=B)


def green(E):
    s = 0.0
    for q in E['comps']:
        if q[0] == 'arc':
            _, c, r, a, z = q; s += c[0] * r * (math.sin(z) - math.sin(a)) + r * r / 2 * ((z - a) + (math.sin(2 * z) - math.sin(2 * a)) / 2)
        else:
            _, p0, p1 = q; s += 0.5 * (p0[0] + p1[0]) * (p1[1] - p0[1])
    return s


def dist_boundary(E, p):
    best = math.inf
    for q in E['comps']:
        if q[0] == 'arc':
            _, c, r, a, z = q; ang = (math.atan2(p[1] - c[1], p[0] - c[0]) - a) % (2 * math.pi)
            if ang <= z - a:
                best = min(best, abs(np.linalg.norm(p - c) - r))
            else:
                best = min(best, np.linalg.norm(p - (c + r * np.array([math.cos(a), math.sin(a)]))), np.linalg.norm(p - (c + r * np.array([math.cos(z), math.sin(z)]))))
        else:
            _, p0, p1 = q; v = p1 - p0; l = min(1, max(0, (p - p0) @ v / (v @ v))); best = min(best, np.linalg.norm(p - (p0 + l * v)))
    return best


def inside(E, p):
    Q = [E['A'][0], E['B'][0], E['B'][1], E['A'][1]]
    def inpoly(p, Q):
        cnt = False
        for i in range(4):
            (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % 4]
            if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
                cnt = not cnt
        return cnt
    return np.linalg.norm(p - E['T']) <= E['r1'] or np.linalg.norm(p - E['c']) <= E['r2'] or inpoly(p, Q)


def cross_arc(path, c, r, a, z):
    out = []
    for k in range(len(path) - 1):
        p = path[k]; v = path[k + 1] - p; dd = p - c; A = v @ v; B = 2 * dd @ v; Cq = dd @ dd - r * r; D = B * B - 4 * A * Cq
        if D <= 0:
            continue
        for x in ((-B - math.sqrt(D)) / (2 * A), (-B + math.sqrt(D)) / (2 * A)):
            if 0 < x < 1:
                pt = p + x * v; ang = (math.atan2(pt[1] - c[1], pt[0] - c[0]) - a) % (2 * math.pi)
                if ang <= z - a:
                    tau = rot(pt - c) / r; out.append((k, x, pt, math.degrees(math.acos(min(1, abs((v / np.linalg.norm(v)) @ tau))))))
    return out


def cross_seg(path, p0, p1):
    out = []
    for k in range(len(path) - 1):
        p = path[k]; v = path[k + 1] - p; wv = p1 - p0; M = np.array([v, -wv]).T
        if abs(np.linalg.det(M)) < 1e-14:
            continue
        s, lam = np.linalg.solve(M, p0 - p)
        if 0 < s < 1 and 0 <= lam <= 1:
            out.append((k, s, p + s * v, math.degrees(math.acos(min(1, abs((v / np.linalg.norm(v)) @ (wv / np.linalg.norm(wv))))))))
    return out


def banks(P):
    N = len(P); tt = np.diff(P, axis=0); tt = tt / np.linalg.norm(tt, axis=1)[:, None]; nn = np.array([rot(t) for t in tt])
    tip = P[-1]; t = tt[-1]; n = nn[-1]; phi = np.arange(64) * 2 * math.pi / 64
    Rv = tip + ro * (np.cos(phi)[:, None] * t + np.sin(phi)[:, None] * n)
    EL = Rv[32] + w / (ro * math.sin(phi[31])) * (Rv[31] - Rv[32]); ER = Rv[32] + w / (ro * abs(math.sin(phi[33]))) * (Rv[33] - Rv[32])
    m = [(nn[k - 1] + nn[k]) / (1 + tt[k - 1] @ tt[k]) for k in range(1, N - 1)]
    PU = np.vstack([P[0] + w * nn[0]] + [P[k] + w * m[k - 1] for k in range(1, N - 1)] + [EL])
    PL = np.vstack([P[0] - w * nn[0]] + [P[k] - w * m[k - 1] for k in range(1, N - 1)] + [ER])
    Cc = np.vstack([P[:N - 1], Rv[32]]); Sc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Cc, axis=0), axis=1))])
    return PU, PL, Sc


def all_cross(E, path):
    out = []
    for i, q in enumerate(E['comps']):
        cr = cross_arc(path, q[1], q[2], q[3], q[4]) if q[0] == 'arc' else cross_seg(path, q[1], q[2])
        out += [(i + 1,) + c for c in cr]
    return out


res = {'schema': 'NewMetacomp.G2.LP2B2_1.DesignIndependent.v1', 'cases': {}, 'problems': [], 'sweep': {}}
for cid in F['order']:
    P = raw(cid + '_S12_poly'); T = P[-1]; c1 = C[0]; d = DR['cases'][cid]; info = d['info']
    E = hull(T, 16.0, c1, 20.05); Ag = green(E); Ac = 0.5 * 20.05 ** 2 * (math.pi + 2 * E['alpha']) + 0.5 * 16 ** 2 * (math.pi - 2 * E['alpha']) + (16 + 20.05) * E['d'] * math.cos(E['alpha'])
    PU, PL, Sc = banks(P); XU = all_cross(E, PU); XL = all_cross(E, PL); Xc = all_cross(E, P)
    e = {'area_mm2': Ag, 'areaClosedForm_mm2': Ac, 'tipGuideBuffer_mm': dist_boundary(E, T) - 15, 'ringBuffer_mm': dist_boundary(E, c1) - 19.05,
         'ring2Margin_mm': dist_boundary(E, C[1]) - 19.05 if not inside(E, C[1]) else -1, 'ring3Margin_mm': dist_boundary(E, C[2]) - 19.05,
         'nCrossUpper': len(XU), 'nCrossLower': len(XL), 'nCrossCentre': len(Xc)}
    if len(XU) == 1 and len(XL) == 1:
        (cu, ku, xu, pu, au), (cl, kl, xl, pl, al) = XU[0], XL[0]
        su = Sc[ku] + xu * (Sc[ku + 1] - Sc[ku]); sl = Sc[kl] + xl * (Sc[kl + 1] - Sc[kl]); sm = 0.5 * (su + sl)
        e.update({'component': [cu, cl], 'segment': [ku + 1, kl + 1], 'stations_mm': [su, sl], 'mismatch_mm': abs(su - sl), 'angle_deg': [au, al],
                  'vertexDistance_mm': float(np.min(np.abs(sm - Sc))), 'nearestVertexStation_mm': float(Sc[np.argmin(np.abs(sm - Sc))])})
    cmp = {'area': abs(Ag - info['envelopeArea_mm2']), 'closedForm': abs(Ag - Ac), 'tipBuffer': abs(e['tipGuideBuffer_mm'] - info['tipGuideBuffer_mm']),
           'ringBuffer': abs(e['ringBuffer_mm'] - info['ringDiskBuffer_mm']), 'vertexDistance': abs(e.get('vertexDistance_mm', 9) - info['crossingToPolylineVertex_mm']),
           'mismatch': abs(e.get('mismatch_mm', 9) - info['predictedMismatch_mm'])}
    e['agreementWithMatlab'] = cmp
    e['D13_holds'] = e.get('vertexDistance_mm', 0) < 0.12
    ok = all(v <= 1e-9 for v in cmp.values()) and e['D13_holds'] == (not d['gates']['D13_crossingAwayFromPolylineVertices']) and e['nCrossCentre'] == 1
    e['pass'] = bool(ok)
    if not ok:
        res['problems'].append(cid)
    res['cases'][cid] = e
    # analytic sweep of the tip radius r1 (the ring radius stays 20.05): distance of the bank crossing to the nearest polyline vertex
    sw = []
    for r1 in np.round(np.arange(14.0, 20.01, 0.25), 2):
        Es = hull(T, float(r1), c1, 20.05); xu = all_cross(Es, PU); xl = all_cross(Es, PL)
        if len(xu) == 1 and len(xl) == 1:
            su = Sc[xu[0][1]] + xu[0][2] * (Sc[xu[0][1] + 1] - Sc[xu[0][1]]); sl = Sc[xl[0][1]] + xl[0][2] * (Sc[xl[0][1] + 1] - Sc[xl[0][1]])
            sw.append({'r1_mm': float(r1), 'vertexDistance_mm': float(np.min(np.abs(0.5 * (su + sl) - Sc))), 'component': xu[0][0]})
        else:
            sw.append({'r1_mm': float(r1), 'vertexDistance_mm': None, 'crossings': [len(xu), len(xl)]})
    res['sweep'][cid] = sw
res['pass'] = not res['problems']
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for cid, e in res['cases'].items():
    print(cid, 'pass', e['pass'], 'area %.6f' % e['area_mm2'], 'vertexDist %.6f' % e['vertexDistance_mm'], 'stations', [round(s, 6) for s in e['stations_mm']],
          'angle', [round(a, 3) for a in e['angle_deg']], 'D13 hold', e['D13_holds'])
print('sweep r1 -> min over 4 candidates of vertex distance:')
for i, r1 in enumerate(np.round(np.arange(14.0, 20.01, 0.25), 2)):
    vals = [res['sweep'][c][i]['vertexDistance_mm'] for c in F['order']]
    print('  r1 %.2f  min %.4f  max %.4f' % (r1, min(v for v in vals if v is not None), max(v for v in vals if v is not None)))
print('DESIGN_INDEPENDENT', 'PASS' if res['pass'] else 'FAIL', res['problems'])
