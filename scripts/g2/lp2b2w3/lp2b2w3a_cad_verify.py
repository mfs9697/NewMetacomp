"""LP2-B2.1-WP3 amendment W3A (review 6128611424, correction 3): copy of lp2b2w3_cad_verify.py (unchanged checks v01-v05, v07-v10) with
 v06 split into v06a (arcs, unchanged), v06b tangent segments and v06c arc spans, v11 dl export = record dl, and the hashes of every input
 actually checked (inputsSHA256), so that a later acceptance can detect a stale verification. Geometry, parameters and tolerances unchanged.
 v06b tangentSegments  the two analytic external common tangents of the unequal-radius hull (A+/-: tip circle, B+/-: c1 circle) are computed
                  independently; dl LINES whose both endpoints lie on a tangent support line (<= 1e-9 mm) and inside [A, B] are classified as
                  tangent pieces, all other envelope-labelled lines as slit / bank / other lines; per tangent: >= 1 piece, pieces collinear, sorted,
                  contiguous (<= 1e-9 mm), first starts at A and last ends at B (<= 1e-9 mm: full coverage, legitimate subdivisions allowed),
                  labels {envelope face, exterior face} on every piece, A is an endpoint of a radius-15 arc and B of a radius-20.05 arc
                  (connectivity); no tangent-line piece outside [A, B]
 v06c arcSpans    summed angular span of the radius-20.05 arcs = pi + 2 alpha and of the radius-15 arcs = pi - 2 alpha - droppedLength / 15
                  (the one dropped channel piece of the MATLAB cad record), alpha = asin((r2 - r1)/d), both <= 1e-9 rad
 v11 dlExport     the exported dl.f64 (10 x N, column-major) equals the dl of the arm record exactly
LP2-B2.1-WP3 PROSPECTIVE independent verification of ONE S12 CAD arm (read-only, numpy only, no MATLAB function reused). NOT RUN in WP3-PREP.
Reads the decomposed geometry dl of the CAD arm record (columns: 1 type (2 line, 1 circle arc), 2-3 x0 x1, 4-5 y0 y1, 6-7 left / right face,
8-9 centre, 10 radius; arcs counter-clockwise), the W3 input contract (parent exports with SHA-256, envelope) and the W3 readiness.
 v01 parents      contract parent exports present with their SHA-256; the arm export parentRing1..3 / parentHole1..3 byte-identical to them
 v02 holeArcs     152 sub-arcs per hole, exact hole centre and radius 6.35, labels (0 void, ring face of that circle)
 v03 holeChain    per hole the 152 sub-arcs run parent vertex i -> i+1 (counter-clockwise, <= 1e-12 mm), every parent step exactly once
 v04 ringArcs     76 sub-arcs per ring circle, exact centre and radius 19.05; labels {ring face k, outer face}: outer = envelope face for ring 1,
                  exterior face for rings 2 and 3
 v05 ringChain    the same chain test against the 76 parent ring vertices
 v06 envelope     every arc of radius 15 is centred at the contract tip and every arc of radius 20.05 at c1 (exactly); every envelope-arc and
                  tangent-line endpoint lies on the analytic hull conv(D(T,15) U D(c1,20.05)) (<= 1e-9 mm); both radii present; the envelope face
                  label occurs on the hull pieces
 v07 faceAreas    closed-form signed area per face label equal to the MATLAB cad faceArea_mm2 (relative 1e-12); each ring face = pi (19.05^2 -
                  6.35^2) (relative 1e-12); five face labels
 v08 physical     pin (25.4, 0), roller (482.6, 0), load (254, 203.2) and the four plate corners are line endpoints (<= 1e-12 mm)
 v09 edgeIDs      holeEdgeIDs 456 distinct, ringEdgeIDs 228 distinct, disjoint, within [1, cadEdges]; cadEdges = dl columns; hedgeEdges holes
                  [152 152 152], rings [76 76 76]
 v10 subdivision  ring and hole subdivision records pass with every check true, subArcs as planned, mismatch <= 1e-12 mm, parentOrdered = contract
usage: python -P lp2b2w3a_cad_verify.py <execRepo> <contract.json> <case> <cadArmDir> <out.json>"""
import hashlib, json, math, os, sys
import numpy as np
R, CJ, CASE, AD, OUT = sys.argv[1:6]
CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]]); RH, RR, TOL = 6.35, 19.05, 1e-12
K = json.load(open(CJ, encoding='utf-8')); cs = K['cases'][CASE]; A = json.load(open(os.path.join(AD, 'ARM.json'), encoding='utf-8')); X = A.get('v2d') or {}
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None
poly = lambda p: np.fromfile(p, dtype='<f8').reshape((-1, 2), order='F')
c = {}; info = {}
src = {k: os.path.join(R, *e['path'].split('/')) for k, e in cs['parentPolygons'].items()}
c['v01_parents'] = all(fsha(src[k]) == cs['parentPolygons'][k]['sha256'] for k in src) and all(
    os.path.isfile(os.path.join(AD, 'export', f'parent{k[:4].capitalize()}{k[4]}.f64')) and open(os.path.join(AD, 'export', f'parent{k[:4].capitalize()}{k[4]}.f64'), 'rb').read() == open(src[k], 'rb').read() for k in src)
PH = [poly(src[f'hole{i}']) for i in (1, 2, 3)]; PR = [poly(src[f'ring{i}']) for i in (1, 2, 3)]
D = np.array(X.get('dl', np.zeros((10, 0))), dtype=float); D = D if D.shape[0] == 10 else D.T
S = X.get('summary') or {}; FI = S.get('faceIDs') or {}; rf = [int(v) for v in np.ravel(FI.get('rings', [0, 0, 0]))]; ef = int(FI.get('envelope', -1)); xf = int(FI.get('exterior', -1))
cls = []
for j in range(D.shape[1]):
    t = 'other'
    if D[0, j] == 1:
        for k in range(3):
            if np.max(np.abs(D[7:9, j] - CEN[k])) <= TOL:
                t = ('hole', k) if abs(D[9, j] - RH) <= TOL else (('ring', k) if abs(D[9, j] - RR) <= TOL else t)
    cls.append(t)
ordered = lambda P, cc: P[np.argsort(np.mod(np.arctan2(P[:, 1] - cc[1], P[:, 0] - cc[0]), 2 * np.pi))]
def chain(cols, P, cc, n):
    Q = ordered(P, cc)
    if len(Q) != n or len(np.unique(Q, axis=0)) != n or len(cols) != n:
        return False
    cover = np.zeros(n, int); ok = True
    for j in cols:
        i0 = np.where(np.max(np.abs(Q - D[[1, 3], j]), axis=1) <= TOL)[0]; i1 = np.where(np.max(np.abs(Q - D[[2, 4], j]), axis=1) <= TOL)[0]
        if len(i0) != 1 or len(i1) != 1 or (i0[0] + 1) % n != i1[0]:
            ok = False; continue
        cover[i0[0]] += 1
    return bool(ok and np.all(cover == 1))
hc = {k: [j for j, t in enumerate(cls) if t == ('hole', k)] for k in range(3)}; rc = {k: [j for j, t in enumerate(cls) if t == ('ring', k)] for k in range(3)}
c['v02_holeArcs'] = all(len(hc[k]) == 152 and all(D[5, j] == 0 and D[6, j] == rf[k] for j in hc[k]) for k in range(3)) and len(rf) == 3
c['v03_holeChain'] = all(chain(hc[k], PH[k], CEN[k], 152) for k in range(3))
outer = [ef, xf, xf]
c['v04_ringArcs'] = all(len(rc[k]) == 76 and all({int(D[5, j]), int(D[6, j])} == {rf[k], outer[k]} for j in rc[k]) for k in range(3))
c['v05_ringChain'] = all(chain(rc[k], PR[k], CEN[k], 76) for k in range(3))
env = cs['envelope']; T = np.array(env['tip_mm']); C1 = np.array(env['centre_mm']); r1, r2 = env['r1_mm'], env['r2_mm']
def hulldist(p):
    d = np.linalg.norm(C1 - T); u = (C1 - T) / d; up = np.array([-u[1], u[0]]); sa = (r2 - r1) / d; ca = math.sqrt(1 - sa * sa)
    best = abs(np.linalg.norm(p - T) - r1) if np.dot(p - T, u) <= r1 * (-sa) + 1e-6 else float('inf')
    best = min(best, abs(np.linalg.norm(p - C1) - r2) if np.dot(p - C1, u) >= r2 * (-sa) - 1e-6 else float('inf'))
    for nu in (-sa * u + ca * up, -sa * u - ca * up):
        a = T + r1 * nu; b = C1 + r2 * nu; v = b - a; l = min(1, max(0, np.dot(p - a, v) / np.dot(v, v))); best = min(best, float(np.linalg.norm(p - (a + l * v))))
    return best
ea = [j for j in range(D.shape[1]) if D[0, j] == 1 and (abs(D[9, j] - r1) <= TOL or abs(D[9, j] - r2) <= TOL)]
el = [j for j in range(D.shape[1]) if D[0, j] == 2 and ef in (int(D[5, j]), int(D[6, j])) and cls[j] == 'other']
arcCentresOK = all((abs(D[9, j] - r1) <= TOL and np.max(np.abs(D[7:9, j] - T)) == 0) or (abs(D[9, j] - r2) <= TOL and np.max(np.abs(D[7:9, j] - C1)) == 0) for j in ea)
hullPts = [D[[1, 3], j] for j in ea] + [D[[2, 4], j] for j in ea]
info['envelopeArcs'] = len(ea); info['envelopeLabelledLines'] = len(el); info['maxArcEndpointHullDistance_mm'] = max([hulldist(p) for p in hullPts] or [float('inf')])
c['v06a_envelopeArcs'] = bool(arcCentresOK and any(abs(D[9, j] - r1) <= TOL for j in ea) and any(abs(D[9, j] - r2) <= TOL for j in ea) and info['maxArcEndpointHullDistance_mm'] <= 1e-9
                              and all(ef in (int(D[5, j]), int(D[6, j])) for j in ea))
# v06b: independent tangent-segment classification and coverage
dd = float(np.linalg.norm(C1 - T)); u = (C1 - T) / dd; up = np.array([-u[1], u[0]]); sa = (r2 - r1) / dd; ca = math.sqrt(1 - sa * sa); alpha = math.asin(sa)
TG = []
for nu in (-sa * u + ca * up, -sa * u - ca * up):
    TG.append((T + r1 * nu, C1 + r2 * nu))
lineCols = [j for j in range(D.shape[1]) if D[0, j] == 2]
def onLine(p, a, b):
    v = b - a; L = float(np.linalg.norm(v)); t = float(np.dot(p - a, v) / L); dist = abs(float(v[0] * (p[1] - a[1]) - v[1] * (p[0] - a[0]))) / L
    return dist, t, L
tan = {0: [], 1: []}; outside = []
for j in lineCols:
    p0, p1 = D[[1, 3], j], D[[2, 4], j]
    for k, (a, b) in enumerate(TG):
        d0, t0, L = onLine(p0, a, b); d1, t1, _ = onLine(p1, a, b)
        if d0 <= 1e-9 and d1 <= 1e-9:
            if min(t0, t1) >= -1e-9 and max(t0, t1) <= L + 1e-9:
                tan[k].append((min(t0, t1), max(t0, t1), j))
            else:
                outside.append(j)
r1End = [D[[1, 3], j] for j in ea if abs(D[9, j] - r1) <= TOL] + [D[[2, 4], j] for j in ea if abs(D[9, j] - r1) <= TOL]
r2End = [D[[1, 3], j] for j in ea if abs(D[9, j] - r2) <= TOL] + [D[[2, 4], j] for j in ea if abs(D[9, j] - r2) <= TOL]
near = lambda P, q: bool(P) and min(float(np.linalg.norm(x - q)) for x in P) <= 1e-9
tinfo = []; okT = not outside
for k, (a, b) in enumerate(TG):
    L = float(np.linalg.norm(b - a)); pcs = sorted(tan[k]); gaps = [pcs[i + 1][0] - pcs[i][1] for i in range(len(pcs) - 1)]
    lab = all({int(D[5, j]), int(D[6, j])} == {ef, xf} for _, _, j in pcs)
    cov = bool(pcs) and abs(pcs[0][0]) <= 1e-9 and abs(pcs[-1][1] - L) <= 1e-9 and all(abs(g) <= 1e-9 for g in gaps)
    con = near(r1End, a) and near(r2End, b)
    tinfo.append({'pieces': len(pcs), 'length_mm': L, 'startGap_mm': pcs[0][0] if pcs else None, 'endGap_mm': (L - pcs[-1][1]) if pcs else None,
                  'maxInteriorGap_mm': max([abs(g) for g in gaps] or [0.0]), 'labels': lab, 'connectivity': con})
    okT &= cov and lab and con
otherEnvLines = sorted(set(el) - {j for k in tan for _, _, j in tan[k]})
info.update({'tangentSegments': tinfo, 'tangentLinesOutsideSegment': outside, 'otherEnvelopeLabelledLines': len(otherEnvLines)})
c['v06b_tangentSegments'] = bool(okT)
# v06c: arc spans
span = lambda j: (math.atan2(D[4, j] - D[8, j], D[2, j] - D[7, j]) - math.atan2(D[3, j] - D[8, j], D[1, j] - D[7, j])) % (2 * math.pi)
s1 = sum(span(j) for j in ea if abs(D[9, j] - r1) <= TOL); s2 = sum(span(j) for j in ea if abs(D[9, j] - r2) <= TOL)
drop = float(((X.get('cad') or {}).get('droppedLength_mm')) or float('nan'))
info.update({'arcSpanR1_rad': s1, 'arcSpanR2_rad': s2, 'expectedR1_rad': math.pi - 2 * alpha - drop / r1, 'expectedR2_rad': math.pi + 2 * alpha, 'droppedLength_mm': drop})
c['v06c_arcSpans'] = bool(abs(s2 - (math.pi + 2 * alpha)) <= 1e-9 and abs(s1 - (math.pi - 2 * alpha - drop / r1)) <= 1e-9 and (X.get('cad') or {}).get('droppedPieces') == 1)
def areas():
    out = {}
    for j in range(D.shape[1]):
        x0, x1, y0, y1 = D[1:5, j]
        if D[0, j] == 2:
            g = 0.5 * (x0 + x1) * (y1 - y0)
        else:
            cx, cy, r = D[7:10, j]; a0 = math.atan2(y0 - cy, x0 - cx); a1 = math.atan2(y1 - cy, x1 - cx); a1 = a0 + (a1 - a0) % (2 * math.pi)
            a1 = a0 + 2 * math.pi if a1 == a0 else a1
            g = cx * r * (math.sin(a1) - math.sin(a0)) + r * r * ((a1 - a0) / 2 + (math.sin(2 * a1) - math.sin(2 * a0)) / 4)
        for lab, s in ((D[5, j], 1), (D[6, j], -1)):
            if lab > 0:
                out[int(lab)] = out.get(int(lab), 0.0) + s * g
    return out
fa = areas(); mf = {int(r[0]): float(r[1]) for r in (X.get('holeSubdivision') or {}).get('faceAreas_mm2', [])}; ring = math.pi * (RR ** 2 - RH ** 2)
info['faceAreas_mm2'] = fa
c['v07_faceAreas'] = bool(len(fa) == 5 and set(fa) == set(mf) and all(abs(fa[k] - mf[k]) <= 1e-12 * abs(mf[k]) for k in fa) and all(abs(fa[f] - ring) <= 1e-12 * ring for f in rf))
lines = np.array([D[[1, 3], j] for j in range(D.shape[1]) if D[0, j] == 2] + [D[[2, 4], j] for j in range(D.shape[1]) if D[0, j] == 2])
pts = [(25.4, 0), (482.6, 0), (254, 203.2), (0, 0), (508, 0), (508, 203.2), (0, 203.2)]
c['v08_physical'] = bool(len(lines) and all(np.min(np.max(np.abs(lines - np.array(p)), axis=1)) <= TOL for p in pts))
lst = lambda x: [int(v) for v in np.ravel(x)] if x is not None else []
hid = [v for q in (S.get('holeEdgeIDs') or []) for v in lst(q)]; rid = [v for q in (S.get('ringEdgeIDs') or []) for v in lst(q)]; ne = D.shape[1]; he = S.get('hedgeEdges') or {}
c['v09_edgeIDs'] = bool(len(hid) == 456 == len(set(hid)) and len(rid) == 228 == len(set(rid)) and not set(hid) & set(rid) and all(1 <= v <= ne for v in hid + rid)
                        and S.get('cadEdges') == ne and lst(he.get('holes')) == [152, 152, 152] and lst(he.get('rings')) == [76, 76, 76])
def sub(n, kind, P):
    s = X.get(n) or {}; po = s.get('parentOrdered') or []
    return bool(s.get('pass') is True and all(v is True for v in (s.get('checks') or {}).values()) and (s.get('checks') or {}) and lst(s.get('subArcs')) == K['plannedSubdivision'][kind]['subArcs']
                and max(np.ravel(s.get('breakpointMismatch_mm', [9]))) <= TOL and len(po) == 3
                and all(sorted(map(tuple, np.array(po[i], dtype=float).tolist())) == sorted(map(tuple, P[i].tolist())) for i in range(3)))
c['v10_subdivision'] = sub('ringSubdivision', 'ring', PR) and sub('holeSubdivision', 'hole', PH)
xdl = os.path.join(AD, 'export', 'dl.f64')
try:
    E = np.fromfile(xdl, dtype='<f8').reshape((10, -1), order='F'); c['v11_dlExport'] = bool(E.shape == D.shape and np.array_equal(E, D))
except Exception:
    c['v11_dlExport'] = False
relp = lambda p: os.path.relpath(os.path.abspath(p), os.path.abspath(R)).replace('\\', '/')
ins = {relp(os.path.join(AD, 'ARM.json')): fsha(os.path.join(AD, 'ARM.json')), relp(CJ): fsha(CJ), relp(xdl): fsha(xdl)}
for k in ('Ring', 'Hole'):
    for i in (1, 2, 3):
        q = os.path.join(AD, 'export', f'parent{k}{i}.f64'); ins[relp(q)] = fsha(q)
res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ACadVerify.v1', 'case': CASE, 'checks': {k: bool(v) for k, v in c.items()}, 'failed': [k for k, v in c.items() if not v],
       'verdict': 'W3A_CAD_VERIFY_PASS' if all(c.values()) and all(ins.values()) else 'W3A_CAD_VERIFY_HOLD', 'info': info, 'contractSHA256': fsha(CJ), 'inputsSHA256': ins, 'matlabFunctionsReused': 0}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('W3A CAD VERIFY', CASE, res['verdict'], res['failed'])
