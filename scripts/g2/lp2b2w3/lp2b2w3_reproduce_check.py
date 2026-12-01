"""LP2-B2.1-WP3-PREP: INDEPENDENT reproduction of the four S12 candidates (Python + numpy; no MATLAB function reused). Inputs: the raw exports
of g2_lp2b2w3_reproduce (parent S11 polyline, parent tangent, [K_I K_II], the MATLAB re-derived S12 polyline, parent ring / hole polygons),
the frozen record raw exports and the W3 spec. Per candidate (H, stiff13, soft2, soft1):
 r1 signed MTS angle from K_I, K_II in the cancellation-free closed form theta = 2 atan(-2 K_II / (K_I + sqrt(K_I^2 + 8 K_II^2))); stationarity
    of the tangential factor and a tensile maximum; equal to the frozen record mtsTheta_deg (<= 1e-12 deg)
 r2 S12 tip = S11 tip + 4 (cos theta t + sin theta n), n = t rotated +90 deg; <= 1e-12 mm from the frozen polyline tip (bitwise informative);
    the S12 polyline = parent polyline (bitwise prefix) + that tip; 14 vertices; arc 73.4 mm (<= 1e-9)
 r3 the MATLAB re-derived S12 polyline is BITWISE equal to the frozen raw polyline; the frozen raw tangent equals the last-segment direction
 r4 Issue #85 pins: tips (exact decimal transcription, <= 1e-12 mm), legacy guide gaps ||T - c_1|| - 19.05 - 15 and nominal tip-to-ring-1
    distances ||T - c_1|| - 19.05 (<= 1e-12 mm); parent / terminal SHA-256: spec pins = MATLAB identity = frozen record; soft2 parent = the
    corrected Issue #87 value and the Issue #85 63-hex transcription is a subsequence of it
 r5 parent polygons: 76 ring and 152 hole vertices on their circles (<= 1e-9 mm); canonical: equal as row sets to the protected R3A soft1
    exports (<= 1e-12 mm, bytewise reported); longest ring sub-arc < Hedge_ring 1.75 and longest hole sub-arc < Hedge_hole 0.31 (W3 spec)
usage: python -P lp2b2w3_reproduce_check.py <execRepo> <analysisDir> <spec.json> <out.json>"""
import hashlib, json, math, os, sys
import numpy as np
R, AD, SP, OUT = sys.argv[1:5]
P = lambda *a: os.path.join(R, *a); J = lambda p: json.load(open(p, encoding='utf-8'))
S = J(SP); A = J(os.path.join(AD, 'W3_ANALYSIS.json'))
IX = {x['file'][:-4]: x for x in J(os.path.join(AD, 'export', 'RAW_INDEX.json'))}
rd = lambda n: np.fromfile(os.path.join(AD, 'export', IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
FD = P('outputs', 'g2_lp2b2_1_v1', 'wp0_freeze_v1'); F = J(os.path.join(FD, 'S12_CANDIDATES.json'))
FX = {x['file'][:-4]: x for x in J(os.path.join(FD, 'raw', 'RAW_INDEX.json'))}
fr = lambda n: np.fromfile(os.path.join(FD, 'raw', FX[n]['file']), dtype='<f8').reshape([int(s) for s in FX[n]['shape']], order='F')
fb = lambda n: open(os.path.join(FD, 'raw', FX[n]['file']), 'rb').read()
ISSUE85 = {'H': {'parent': '591c894b68e29751dbd8b06b5af50a6ce832e5b2bcf82c3c1052784d61781e7f', 'terminal': '5dfc398f5ecf4881c9177d0f0be775331f7a475ea124e2f7acc255ceb038d197',
                 'tip': (118.41326101517032, 70.16742796998204), 'gap': -0.06177869703875061, 'ring1': 14.93822130296125},
           'stiff13': {'parent': 'dfe386d5a48f0421489715a2b050b8dda960c5535c8b6c53151441107160599f', 'terminal': '26dd99bdca58f8096fbc462ca84b78b612c4401387be72542bb13c413c36ac07',
                       'tip': (118.36404023088942, 70.24276852840778), 'gap': -0.011774069123074327, 'ring1': 14.988225930876926},
           'soft2': {'parent': '77f0916df6b2d8f42c007836ab163065c0bebecd94f333ac7fb0fb791d51c1a', 'terminal': '1866fee8fdd3fd576d72fd28b082f73d16e76b837103a5846b5520e982d55dc1',
                     'tip': (118.74660097116804, 70.03276762451665), 'gap': -0.3961046801657666, 'ring1': 14.603895319834233},
           'soft1': {'parent': '71deed2b8e742b2c20e3ef0bcd04f867636e325f00602fae480c50bf2419b5f0', 'terminal': '5f8ee80e44be22af5b327ac1df51bbb3d2691bd5c1905aafc39d96268cfad635',
                     'tip': (118.15878234437274, 70.18966482659393), 'gap': 0.19290231178521466, 'ring1': 15.192902311785215}}
ISSUE87_SOFT2 = '77f0916df6b2d8f42c007836ab163065c0bebaecd94f333ac7fb0fb791d51c1a'
C1 = np.array([152.4, 69.85]); CEN = np.array([[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]])
REF = P('outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c', 'S11_soft1')
refp = lambda n: np.fromfile(os.path.join(REF, n + '.f64'), dtype='<f8').reshape((-1, 2), order='F')


def subseq(a, b):
    it = iter(b); return all(ch in it for ch in a)


def mts(KI, KII):
    th = 2.0 * math.atan(-2.0 * KII / (KI + math.sqrt(KI * KI + 8.0 * KII * KII)))
    g = lambda x: KI * math.sin(x) + KII * (3.0 * math.cos(x) - 1.0)          # d sigma_tt / d theta  (up to a positive factor)
    f = lambda x: math.cos(x / 2) * (KI * math.cos(x / 2) ** 2 - 1.5 * KII * math.sin(x)); h = 1e-6
    return th, abs(g(th)) / math.hypot(KI, KII), f(th) > 0 and (f(th + h) - 2 * f(th) + f(th - h)) / h / h < 0


def rowsclose(a, b, tol):
    if a.shape != b.shape:
        return False, float('inf')
    d = max(float(np.min(np.max(np.abs(a - x), axis=1))) for x in b); d2 = max(float(np.min(np.max(np.abs(b - x), axis=1))) for x in a)
    return max(d, d2) <= tol, max(d, d2)


out = {}; allok = True
for c in S['order']:
    cs = F['cases'][c]; ac = A['cases'][c]; iss = ISSUE85[c]; ck = {}; inf = {}
    P11 = rd(f'{c}_S11_poly'); t = rd(f'{c}_S11_tangent').ravel(); KI, KII = rd(f'{c}_K').ravel(); P12m = rd(f'{c}_S12_poly'); P12f = fr(f'{c}_S12_poly')
    th, stat, tens = mts(KI, KII); n = np.array([-t[1], t[0]]); tip = P11[-1] + 4.0 * (math.cos(th) * t + math.sin(th) * n)
    inf.update({'theta_deg': math.degrees(th), 'frozenTheta_deg': cs['forecast']['mtsTheta_deg'], 'stationarity_rel': stat, 'tip_mm': tip.tolist(),
                'tipDiff_mm': float(np.max(np.abs(tip - P12f[-1]))), 'tipBitwise_informative': bool(np.array_equal(tip, P12f[-1]))})
    ck['r1_mts'] = abs(math.degrees(th) - cs['forecast']['mtsTheta_deg']) <= 1e-12 and stat <= 1e-12 and tens and abs(math.degrees(th) - ac['reproduction']['mtsTheta_deg']) <= 1e-12
    arc = float(np.sum(np.linalg.norm(np.diff(P12f, axis=0), axis=1))); inf['arc_mm'] = arc
    ck['r2_tip'] = inf['tipDiff_mm'] <= 1e-12 and P12f.shape == (14, 2) and np.array_equal(P12f[:-1], P11) and abs(arc - 73.4) <= 1e-9
    tf = fr(f'{c}_S12_tangent').ravel(); tl = (P12f[-1] - P12f[-2]) / np.linalg.norm(P12f[-1] - P12f[-2]); inf['tangentDiff'] = float(np.max(np.abs(tf - tl)))
    ck['r3_bitwiseFrozen'] = P12m.tobytes(order='F') == fb(f'{c}_S12_poly') and inf['tangentDiff'] <= 1e-15 and np.array_equal(np.asarray(ac['reproduction']['tip_mm']), P12f[-1])
    d1 = float(np.linalg.norm(P12f[-1] - C1)); gap = d1 - 19.05 - 15.0; nom = d1 - 19.05
    inf.update({'guideGap1_mm': gap, 'nominalTipToRing1_mm': nom, 'issueTipDiff_mm': float(np.max(np.abs(P12f[-1] - np.array(iss['tip']))))})
    pin = S['parentPins'][c]; idn = ac['identity']
    pinsOK = pin['state'] == idn['stateSHA256'] == cs['stateSHA256'] and pin['terminal'] == idn['terminalSHA256'] == cs['terminalSHA256'] == iss['terminal']
    if c == 'soft2':
        pinsOK = pinsOK and pin['state'] == ISSUE87_SOFT2 and len(iss['parent']) == 63 and subseq(iss['parent'], pin['state']) and iss['parent'] != pin['state']
    else:
        pinsOK = pinsOK and pin['state'] == iss['parent']
    ck['r4_issuePins'] = inf['issueTipDiff_mm'] <= 1e-12 and abs(gap - iss['gap']) <= 1e-12 and abs(nom - iss['ring1']) <= 1e-12 and pinsOK
    pol = {}; okp = True; arcs = {'ring': [], 'hole': []}; canon = {}
    for kind, rad, nv in (('ring', 19.05, 76), ('hole', 6.35, 152)):
        for i in (1, 2, 3):
            Q = rd(f'{c}_{kind}{i}'); cc = CEN[i - 1]; okp &= Q.shape == (nv, 2) and float(np.max(np.abs(np.linalg.norm(Q - cc, axis=1) - rad))) <= 1e-9
            ang = np.mod(np.arctan2(Q[:, 1] - cc[1], Q[:, 0] - cc[0]), 2 * np.pi); Qo = Q[np.argsort(ang)]; ch = np.linalg.norm(np.roll(Qo, -1, axis=0) - Qo, axis=1)
            arcs[kind].append(float(np.max(2 * rad * np.arcsin(np.minimum(ch / (2 * rad), 1.0)))))
            ref = refp(f'state{kind.capitalize()}{i}'); same, dmax = rowsclose(Q, ref, 1e-12)
            canon[f'{kind}{i}'] = {'rowSetEqualR3Asoft1_le1e-12': same, 'maxRowDiff_mm': dmax, 'bytewiseEqualR3Asoft1': Q.tobytes(order='F') == open(os.path.join(REF, f'state{kind.capitalize()}{i}.f64'), 'rb').read()}
            okp &= same
    inf.update({'longestRingSubArc_mm': max(arcs['ring']), 'longestHoleSubArc_mm': max(arcs['hole']), 'canonical': canon,
                'ringHedgeOverLongest': S['controls']['RingHedge_mm'] / max(arcs['ring']), 'holeHedgeOverLongest': S['controls']['HoleHedge_mm'] / max(arcs['hole'])})
    ck['r5_parentPolygons'] = bool(okp and max(arcs['ring']) < S['controls']['RingHedge_mm'] and max(arcs['hole']) < S['controls']['HoleHedge_mm'])
    out[c] = {'checks': {k: bool(v) for k, v in ck.items()}, 'info': inf, 'pass': all(ck.values())}; allok &= out[c]['pass']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ReproduceIndependent.v1', 'pass': bool(allok), 'cases': out, 'analysisSHA256': hashlib.sha256(open(os.path.join(AD, 'W3_ANALYSIS.json'), 'rb').read()).hexdigest(),
       'specSHA256': hashlib.sha256(open(SP, 'rb').read()).hexdigest(), 'matlabFunctionsReused': 0}
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print('W3 REPRODUCE CHECK', 'PASS' if allok else 'FAIL', {c: (v['pass'], [k for k, x in v['checks'].items() if not x]) for c, v in out.items()})
