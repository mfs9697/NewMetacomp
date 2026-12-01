"""Independent check of the LP2-B2.1 v2 analytic verification (Python + numpy; no MATLAB function reused).
Per frozen S12 candidate, from the raw frozen polylines and the actual parent ring polygons:
 - asymmetric hull conv(D(T,15) U D(c1,20.05)): support-line tangents, tangent points, closed-form and Green areas, tip buffer (0),
   ring buffer (1), ring polygon to boundary, collar margin, ring 2/3 and plate margins;
 - bank paths (mitred offsets +-w, rim entry at eta = +-w) and centre line crossings with the boundary: count, component, segment, angle,
   join distance, INDIVIDUAL bank and mean station distances to the nearest polyline vertex, pair mismatch;
 - predicted envelope CAD pieces (loop cut at the joins and both crossings, channel piece dropped, arcs split into ceil(span/90 deg)) and
   their minimum length;
 - a RE-IMPLEMENTATION of the inherited paired seeding (m_k = ceil(L_k/0.40 - 1e-9), guide-circle and envelope crossings, sorted, pairing by
   segment and id, common index j = round(0.5 (xiU + xiL) m) replaced if 1 <= j <= m-1 and free else inserted, MATLAB round half away
   from zero) and the actual minimum consecutive seed spacing and its location on BOTH banks.
Compares with the MATLAB v2 analysis record (<= 1e-9 mm) and reports the differences from the review's informative predictions.
usage: python -P lp2b2v2_design_check.py <freezeDir> <v2Analysis.json> <prereg_v2.json> <out.json>"""
import json, math, os, sys
import numpy as np
FD, AF, PF, OUT = sys.argv[1:5]
F = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8')); A = json.load(open(AF, encoding='utf-8')); PR = json.load(open(PF, encoding='utf-8'))
IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(FD, 'raw', 'RAW_INDEX.json'), encoding='utf-8'))}
raw = lambda n: np.fromfile(os.path.join(FD, 'raw', IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
geo = F['geometry']; C = np.array(geo['centres_mm']); R = geo['ringR_mm']; W, H = geo['plate_mm']; w = 0.02; ro = 3.3; hs = 0.40; Hmin = 0.12
rot = lambda v: np.array([-v[1], v[0]]); rnd = lambda x: math.floor(x + 0.5) if x >= 0 else -math.floor(-x + 0.5)


def hull(T, r1, c, r2):
    d = np.linalg.norm(c - T); u = (c - T) / d; up = rot(u); sa = (r2 - r1) / d; ca = math.sqrt(1 - sa * sa)
    nus = [-sa * u + ca * up, -sa * u - ca * up]; A_ = [T + r1 * nu for nu in nus]; B_ = [c + r2 * nu for nu in nus]
    for nu, a, b in zip(nus, A_, B_):
        h = nu @ a; assert abs(h - nu @ T - r1) < 1e-12 and abs(h - nu @ c - r2) < 1e-12 and abs(nu @ (b - a)) < 1e-12
    al = math.asin(sa); phi = math.atan2(u[1], u[0]); th = math.pi / 2 + al
    comps = [('arc', c, r2, phi - th, phi + th), ('seg', B_[0], A_[0]), ('arc', T, r1, phi + th, phi + 2 * math.pi - th), ('seg', A_[1], B_[1])]
    return dict(T=T, c=c, r1=r1, r2=r2, d=d, alpha=al, comps=comps, A=A_, B=B_)


def green(E):
    s = 0.0
    for q in E['comps']:
        if q[0] == 'arc':
            _, c, r, a, z = q; s += c[0] * r * (math.sin(z) - math.sin(a)) + r * r / 2 * ((z - a) + (math.sin(2 * z) - math.sin(2 * a)) / 2)
        else:
            s += 0.5 * (q[1][0] + q[2][0]) * (q[2][1] - q[1][1])
    return s


def dist_b(E, p):
    best = math.inf
    for q in E['comps']:
        if q[0] == 'arc':
            _, c, r, a, z = q; ang = (math.atan2(p[1] - c[1], p[0] - c[0]) - a) % (2 * math.pi)
            if ang <= z - a:
                best = min(best, abs(np.linalg.norm(p - c) - r))
            else:
                best = min(best, *(np.linalg.norm(p - (c + r * np.array([math.cos(x), math.sin(x)]))) for x in (a, z)))
        else:
            v = q[2] - q[1]; l = min(1, max(0, (p - q[1]) @ v / (v @ v))); best = min(best, np.linalg.norm(p - (q[1] + l * v)))
    return best


def inside(E, p):
    Q = [E['A'][0], E['B'][0], E['B'][1], E['A'][1]]; cnt = False
    for i in range(4):
        (x1, y1), (x2, y2) = Q[i], Q[(i + 1) % 4]
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1:
            cnt = not cnt
    return np.linalg.norm(p - E['T']) <= E['r1'] or np.linalg.norm(p - E['c']) <= E['r2'] or cnt


def crossings(E, path):
    out = []
    for k in range(len(path) - 1):
        p = path[k]; v = path[k + 1] - p
        for i, q in enumerate(E['comps']):
            if q[0] == 'arc':
                _, c, r, a, z = q; dd = p - c; Aq = v @ v; Bq = 2 * dd @ v; Cq = dd @ dd - r * r; D = Bq * Bq - 4 * Aq * Cq
                if D <= 0:
                    continue
                for x in ((-Bq - math.sqrt(D)) / (2 * Aq), (-Bq + math.sqrt(D)) / (2 * Aq)):
                    if 0 < x < 1:
                        pt = p + x * v; ang = (math.atan2(pt[1] - c[1], pt[0] - c[0]) - a) % (2 * math.pi)
                        if ang <= z - a:
                            tau = rot(pt - c) / r
                            out.append(dict(seg=k, xi=x, comp=i + 1, pt=pt, ang=math.degrees(math.acos(min(1, abs((v / np.linalg.norm(v)) @ tau)))),
                                            join=r * min(ang, (z - a) - ang), param=a + ang))
            else:
                wv = q[2] - q[1]; M = np.array([v, -wv]).T
                if abs(np.linalg.det(M)) < 1e-14:
                    continue
                s, lam = np.linalg.solve(M, q[1] - p)
                if 0 < s < 1 and 0 <= lam <= 1:
                    L = np.linalg.norm(wv)
                    out.append(dict(seg=k, xi=s, comp=i + 1, pt=p + s * v, ang=math.degrees(math.acos(min(1, abs((v / np.linalg.norm(v)) @ (wv / L))))),
                                    join=L * min(lam, 1 - lam), param=lam))
    return sorted(out, key=lambda e: (e['seg'], e['xi']))


def circle_cross(path, circ):
    out = []
    for k in range(len(path) - 1):
        p = path[k]; v = path[k + 1] - p
        for ci, (c, r) in enumerate(circ):
            dd = p - c; Aq = v @ v; Bq = 2 * dd @ v; Cq = dd @ dd - r * r; D = Bq * Bq - 4 * Aq * Cq
            if D > 0:
                for x in sorted(((-Bq - math.sqrt(D)) / (2 * Aq), (-Bq + math.sqrt(D)) / (2 * Aq))):
                    if 0 < x < 1:
                        out.append((k + 1, x, ci + 1))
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


def seeding(PU, PL, Sc, E):
    circ = [(C[i], 3 * 6.35) for i in range(3)]
    cU = sorted(circle_cross(PU, circ) + [(e['seg'] + 1, e['xi'], 10 + e['comp']) for e in crossings(E, PU)])
    cL = sorted(circle_cross(PL, circ) + [(e['seg'] + 1, e['xi'], 10 + e['comp']) for e in crossings(E, PL)])
    assert len(cU) == len(cL) and all(a[0] == b[0] and a[2] == b[2] for a, b in zip(cU, cL))
    mSeg = [math.ceil(d / hs - 1e-9) for d in np.diff(Sc)]; QU = [PU[0]]; QL = [PL[0]]; forced = [False]
    for k in range(1, len(PU)):
        m = mSeg[k - 1]; a = [j / m for j in range(1, m)]; b = list(a); f = [False] * (m - 1)
        for q in [i for i, c in enumerate(cU) if c[0] == k]:
            j = rnd(0.5 * (cU[q][1] + cL[q][1]) * m)
            if 1 <= j <= m - 1 and not f[j - 1]:
                a[j - 1] = cU[q][1]; b[j - 1] = cL[q][1]; f[j - 1] = True
            else:
                a.append(cU[q][1]); b.append(cL[q][1]); f.append(True)
        o = sorted(range(len(a)), key=lambda i: a[i]); a = [a[i] for i in o] + [1.0]; b = [b[i] for i in o] + [1.0]; f = [f[i] for i in o] + [False]
        QU += [PU[k - 1] + x * (PU[k] - PU[k - 1]) for x in a]; QL += [PL[k - 1] + x * (PL[k] - PL[k - 1]) for x in b]; forced += f
    QU = np.array(QU); QL = np.array(QL); dU = np.linalg.norm(np.diff(QU, axis=0), axis=1); dL = np.linalg.norm(np.diff(QL, axis=0), axis=1)
    return dict(QU=QU, QL=QL, forced=np.array(forced), minU=float(dU.min()), minL=float(dL.min()), iU=int(dU.argmin()) + 1, iL=int(dL.argmin()) + 1,
                n=len(QU), nForced=int(np.sum(forced)))


def pieces(E, XU, XL):
    out = []
    for k, q in enumerate(E['comps'], start=1):
        a, z = (q[3], q[4]) if q[0] == 'arc' else (0.0, 1.0); br = [a, z]
        if XU['comp'] == k:
            br += [XU['param'], XL['param']]
        br = sorted(br); lo_, hi_ = min(XU['param'], XL['param']), max(XU['param'], XL['param'])
        for s in range(len(br) - 1):
            if XU['comp'] == k and br[s] == lo_ and br[s + 1] == hi_:
                continue
            if q[0] == 'arc':
                span = br[s + 1] - br[s]; mm = math.ceil(span / (math.pi / 2) - 1e-12); out += [q[2] * span / mm] * mm
            else:
                out.append(np.linalg.norm(q[2] - q[1]) * (br[s + 1] - br[s]))
    return out


res = {'schema': 'NewMetacomp.G2.LP2B2_1.V2DesignIndependent.v1', 'cases': {}, 'problems': []}
rp = PR['wp1']['reviewPredictions_informative']
for ic, cid in enumerate(F['order']):
    P = raw(cid + '_S12_poly'); T = P[-1]; E = hull(T, 15.0, C[0], 20.05); PU, PL, Sc = banks(P)
    Xc = crossings(E, P); XU = crossings(E, PU); XL = crossings(E, PL)
    rings = [raw(f'{cid}_ring{h}') for h in (1, 2, 3)]
    e = {'area_mm2': green(E), 'areaClosedForm_mm2': 0.5 * 20.05 ** 2 * (math.pi + 2 * E['alpha']) + 0.5 * 15 ** 2 * (math.pi - 2 * E['alpha']) + (15 + 20.05) * E['d'] * math.cos(E['alpha']),
         'tipBuffer_mm': dist_b(E, T) - 15, 'ringBuffer_mm': dist_b(E, C[0]) - R, 'ringPolygonToBoundary_mm': min(dist_b(E, v) for v in rings[0]),
         'collarMargin_mm': dist_b(E, T) - 3.3, 'ring2Margin_mm': (dist_b(E, C[1]) - R) if not inside(E, C[1]) else -1.0, 'ring3Margin_mm': dist_b(E, C[2]) - R,
         'nCross': [len(Xc), len(XU), len(XL)]}
    xs = [p for q in E['comps'] for p in ([q[1], q[2]] if q[0] == 'seg' else [q[1] + q[2] * np.array([math.cos(x), math.sin(x)]) for x in np.linspace(q[3], q[4], 2001)])]
    xs = np.array(xs); e['plateMargin_mm'] = float(min(xs[:, 0].min(), W - xs[:, 0].max(), xs[:, 1].min(), H - xs[:, 1].max()))
    ok = len(Xc) == 1 and len(XU) == 1 and len(XL) == 1
    if ok:
        u_, l_ = XU[0], XL[0]; k = u_['seg']
        sU = Sc[k] + u_['xi'] * (Sc[k + 1] - Sc[k]); sL = Sc[l_['seg']] + l_['xi'] * (Sc[l_['seg'] + 1] - Sc[l_['seg']])
        e.update({'component': [u_['comp'], l_['comp']], 'segment': [u_['seg'] + 1, l_['seg'] + 1], 'stations_mm': [sU, sL], 'mismatch_mm': abs(sU - sL),
                  'angle_deg': [u_['ang'], l_['ang']], 'minJoin_mm': min(Xc[0]['join'], u_['join'], l_['join']),
                  'upperVertex_mm': float(np.min(np.abs(sU - Sc))), 'lowerVertex_mm': float(np.min(np.abs(sL - Sc))), 'meanVertex_mm': float(np.min(np.abs(0.5 * (sU + sL) - Sc))),
                  'minCadPiece_mm': min(pieces(E, u_, l_)), 'cadPieces': len(pieces(E, u_, l_))})
        Sd = seeding(PU, PL, Sc, E)
        e.update({'seedMinUpper_mm': Sd['minU'], 'seedMinLower_mm': Sd['minL'], 'seedMinUpperIndex': Sd['iU'], 'seedMinLowerIndex': Sd['iL'], 'seedCount': Sd['n'],
                  'forcedPairs': Sd['nForced'], 'forcedUpper': Sd['QU'][Sd['forced']].tolist(), 'forcedLower': Sd['QL'][Sd['forced']].tolist()})
    m = A['cases'][cid]; di = m['design']['info']; sd = m['seed']
    cmp = {'area': abs(e['area_mm2'] - di['envelopeArea_mm2']), 'closedForm': abs(e['area_mm2'] - e['areaClosedForm_mm2']), 'tipBuffer': abs(e['tipBuffer_mm'] - di['tipGuideBuffer_mm']),
           'ringBuffer': abs(e['ringBuffer_mm'] - di['ringDiskBuffer_mm']), 'meanVertex': abs(e.get('meanVertex_mm', 9) - di['crossingToPolylineVertex_mm']),
           'upperVertex': abs(e.get('upperVertex_mm', 9) - di['upperCrossingToVertex_mm']), 'lowerVertex': abs(e.get('lowerVertex_mm', 9) - di['lowerCrossingToVertex_mm']),
           'mismatch': abs(e.get('mismatch_mm', 9) - di['predictedMismatch_mm']), 'join': abs(e.get('minJoin_mm', 9) - di['minJoinDistance_mm']),
           'seedMinUpper': abs(e.get('seedMinUpper_mm', 9) - sd['minSpacingUpper_mm']), 'seedMinLower': abs(e.get('seedMinLower_mm', 9) - sd['minSpacingLower_mm']),
           'forcedSeed': float(max(np.linalg.norm(np.array(e.get('forcedUpper', [[9, 9]])[0]) - np.array(sd['forcedSeeds']['upper'])),
                                   np.linalg.norm(np.array(e.get('forcedLower', [[9, 9]])[0]) - np.array(sd['forcedSeeds']['lower'])))) if ok else 9}
    e['agreementWithMatlab'] = cmp
    e['vsReviewPrediction'] = {'meanVertex': e.get('meanVertex_mm', 9) - rp['meanVertexDistance_mm'][ic], 'minIndividual': min(e.get('upperVertex_mm', 9), e.get('lowerVertex_mm', 9)) - rp['minIndividualVertexDistance_mm'][ic],
                               'mismatch': e.get('mismatch_mm', 9) - rp['pairMismatch_mm'][ic], 'minJoin': e.get('minJoin_mm', 9) - rp['minJoinDistance_mm'][ic], 'area': e['area_mm2'] - rp['envelopeArea_mm2'][ic]}
    gates = ok and abs(e['tipBuffer_mm']) <= 1e-12 and e['ringBuffer_mm'] >= 1 - 1e-12 and e['ringPolygonToBoundary_mm'] >= 1 - 1e-12 and e['collarMargin_mm'] >= 1 \
        and e['ring2Margin_mm'] >= 1 and e['ring3Margin_mm'] >= 1 and e['plateMargin_mm'] >= 1 and e['mismatch_mm'] <= 2 * w and e['minJoin_mm'] >= 1.5 \
        and min(e['upperVertex_mm'], e['lowerVertex_mm'], e['meanVertex_mm']) >= Hmin and e['minCadPiece_mm'] >= 1.5 \
        and min(e['seedMinUpper_mm'], e['seedMinLower_mm']) >= Hmin and e['forcedPairs'] == 1
    e['independentGatesPass'] = bool(gates); e['agreement'] = bool(all(v <= 1e-9 for v in cmp.values()))
    e['pass'] = bool(gates and e['agreement'] and m['design']['pass'] and m['seed']['pass'])
    if not e['pass']:
        res['problems'].append(cid)
    res['cases'][cid] = e
res['pass'] = not res['problems']
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
for cid, e in res['cases'].items():
    print(cid, 'pass', e['pass'], 'area %.6f' % e['area_mm2'], 'vtx U/L/mean %.6f/%.6f/%.6f' % (e['upperVertex_mm'], e['lowerVertex_mm'], e['meanVertex_mm']),
          'seed min U/L %.6f/%.6f' % (e['seedMinUpper_mm'], e['seedMinLower_mm']), 'mis %.6f join %.4f piece %.4f' % (e['mismatch_mm'], e['minJoin_mm'], e['minCadPiece_mm']),
          'maxdiff %.1e' % max(e['agreementWithMatlab'].values()))
print('V2_INDEPENDENT', 'PASS' if res['pass'] else 'FAIL', res['problems'])
