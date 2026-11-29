"""Independent read-only audit of campaign G2-LP2B1-S11-001 (Python + numpy only; no MATLAB function is reused).
Inputs: the execution clone (records, policy, git), the MATLAB closure dump (record scalars), the raw little-endian float64 exports,
the parent-chain histories of the four architectures and their four TERMINAL records. Everything numerical is RE-IMPLEMENTED here:
canonical digest, arrays vs WP1 qualification, bank stations, mesh angles/areas/topology and edge-neighbour ratio, the protected
near-tip disk against the accepted S10 MESH in the LOCAL TIP FRAME (no same-geometry baseline exists), phase owners -> labels -> areas,
G and J identity, the MTS root (cancellation-free form, stationarity and tensile maximum), the 4 mm recurrence of every state of every
history, heading, ring/hole circle AND actual polygon distances (polygons extracted from the mesh nodes), the 1 mm guide guard, the four
information-only S12 candidates with their classification under the original guard, and the four-architecture comparison at s = 69.4 mm.
Any discrepancy is a problem (=> VERIFY_HOLD, not accepted).
usage: python -I s11_audit.py <execRepo> <runDir(scratch lp2b1s11run)> <out.json>"""
import hashlib, json, math, os, re, subprocess, sys
import numpy as np

EX, RD, OUT = sys.argv[1:4]
AUTH_HEAD = '0d80cc17a7f6f717676c2d99006fce14f8388bae'
GO_HEAD = '2b86d4fa5359915f37f5d478ddf595bc1d2bbb04'
REV_HEAD = 'a9386daf72150e37cac58d03bc17cb6ca973fa2e'
GO_PATH = 'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json'
POL_PATH = 'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json'
URL = 'https://github.com/mfs9697/NewMetacomp/pull/84#issuecomment-7251379465'
PARENT_S10 = '58705b2db430caf5eb98224153445da131a9a2af8a3622373a72b5a9f5cb50f3'
RUNP = 'run_lp2b1_s11_v1/soft1/'
problems, checks, detail = [], {}, {}


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def chk(name, ok, info=None):
    checks[name] = bool(ok)
    if info is not None:
        detail[name] = info
    if not ok:
        problems.append(name)
    return ok


P = lambda rel: os.path.join(EX, *rel.split('/'))
git = lambda *a: subprocess.run(['git', '-C', EX] + list(a), capture_output=True).stdout.decode().strip()
pol = json.load(open(P(POL_PATH), encoding='utf-8'))
au, geo, tol, guard = pol['authorization'], pol['geometry'], pol['tolerances'], pol['ringProximityGuard']
E_MPa = pol['bvp']['E_MPa']
A = json.load(open(os.path.join(RD, 'verify', 'LP2B1S11_RECORD_DUMP.json'), encoding='utf-8'))
for _k in ('meshFileSHA256', 'phaseSHA256', 'solutionSHA256', 'stateSHA256', 'terminalSHA256'):   # MATLAB reader returns upper case
    A[_k] = A[_k].lower()
A['terminal']['parentSHA256'] = A['terminal']['parentSHA256'].lower(); A['terminal']['stateSHA256'] = A['terminal']['stateSHA256'].lower()
HI = json.load(open(os.path.join(RD, 'verify', 'LP2B1S11_HISTORIES.json'), encoding='utf-8'))
for _c in HI.values():
    for _e in (_c if isinstance(_c, list) else [_c]):
        _e['sha256'] = _e['sha256'].lower(); _e['parentSHA256'] = (_e['parentSHA256'] or '').lower()
TE = json.load(open(os.path.join(RD, 'verify', 'LP2B1S11_TERMINALS.json'), encoding='utf-8'))


def index(d):
    return {x['file'][:-4]: (d, x) for x in json.load(open(os.path.join(RD, 'verify', d, 'RAW_INDEX.json'), encoding='utf-8'))}


IX = {**index('raw'), **index('raw_hist')}


def raw(name):
    d, x = IX[name]
    a = np.fromfile(os.path.join(RD, 'verify', d, x['file']), dtype='<f8')
    shp = [int(s) for s in x['shape']]
    assert a.size == int(np.prod(shp)), name
    return a.reshape(shp, order='F')


# ------------------------------------------------------------------ 1 exact run / ledger / summary sets
runRoot, recRoot = P(au['runRoot']), P(au['receiptRoot'])


def tree(root):
    out = {}
    for r, _, fs in os.walk(root):
        for f in fs:
            out[os.path.relpath(os.path.join(r, f), root).replace('\\', '/')] = fsha(os.path.join(r, f))
    return out


found = tree(P('outputs/g2_lp2b1_s11_v1'))
want = sorted(RUNP + e for e in ['S11/GEOMETRY_h040/ATTEMPT.json', 'S11/GEOMETRY_h040/ATTEMPT_ARRAYS.mat', 'S11/MESH.mat',
    'S11/PHASE.mat', 'S11/PHASE.mat.manifest.json', 'S11/SOLUTION.mat', 'S11/SOLUTION.mat.manifest.json', 'S11/STATE.mat', 'S11/STATE.mat.manifest.json',
    'TERMINAL.mat', 'TERMINAL.mat.manifest.json'])
chk('runSetExact11', sorted(found) == want, {'files': len(found), 'unexpected': sorted(set(found) - set(want)), 'missing': sorted(set(want) - set(found))})
recf = tree(P('outputs/g2_lp2b1_s11_receipts'))
wantR = sorted('G2-LP2B1-S11-001/' + e for e in ['RECEIPT.mat', 'RECEIPT.mat.manifest.json', 'ADMIT_soft1_S11.mat', 'ADMIT_soft1_S11.mat.manifest.json'])
chk('ledgerSetExact4', sorted(recf) == wantR, sorted(recf))
chk('noHoldOrClosedFiles', not any(('HOLD' in k) or ('CLOSED' in k) for k in list(found) + list(recf)))
dr = A['files']['run']; dumpRun = {p: h for p, h in zip(dr['path'], dr['sha256'])} if isinstance(dr, dict) else {x['path']: x['sha256'] for x in dr}
chk('dumpRunHashesEqualAudit', {('outputs/g2_lp2b1_s11_v1/' + k): v for k, v in found.items()} == dumpRun)
man = {}
for base, fs in (('outputs/g2_lp2b1_s11_v1', found), ('outputs/g2_lp2b1_s11_receipts', recf)):
    for k in [k for k in fs if k.endswith('.manifest.json')]:
        m = json.load(open(os.path.join(P(base), *k.split('/')), encoding='utf-8'))
        man[k] = m['SHA256'].lower() == fs[k[:-len('.manifest.json')]]
chk('manifestsMatchFiles', len(man) == 6 and all(man.values()), man)
summ = P(au['summaryPath']); summOut = os.path.join(RD, 'campaign', 'LP2B1S11_CAMPAIGN.json')
S = json.load(open(summ, encoding='utf-8'))
chk('summaryCopiesIdentical', fsha(summ) == fsha(summOut), fsha(summ))
chk('summaryOutcome', S['outcome'] == 'STATE_ACCEPTED' and S['admissions'] == 1 and S['solveCalls'] == 1 and S['reason'] == ''
    and S['verification']['outcome'] == 'VERIFIED_ACCEPTED' and S['driver']['stage'] == 'STATE_ACCEPTED',
    {'outcome': S['outcome'], 'admissions': S['admissions'], 'solveCalls': S['solveCalls'], 'verify': S['verification']['outcome'], 'wall_s': S['wallSeconds']})
pc = S['precheck']
chk('precheck', pc['tokenEqualsContext'] is True and pc['engines'] == 1 and pc['release'] == '2023a' and pc['pde'] == '3.10' and pc['memgate']['pass'] is True
    and pc['parentCheck']['pass'] is True and pc['parentCheck']['head'] == GO_HEAD and pc['parentCheck']['parent'] == AUTH_HEAD
    and pc['parentCheck']['changedFiles'] in ([GO_PATH], GO_PATH) and list(pc['parentCheck']['statuses']) == [0, 0, 0],
    {'memgateFreeGiB': pc['memgate']['freeGiB']})

# ------------------------------------------------------------------ 2 activation, revocation, receipt, ledger
goBytes = subprocess.run(['git', '-C', EX, 'show', f'{GO_HEAD}:{GO_PATH}'], capture_output=True).stdout
goSha = hashlib.sha256(goBytes).hexdigest(); GO = json.loads(goBytes.decode('utf-8'))
authRec = json.load(open(os.path.join(RD, 'pre', 'AUTH_ACTIVATION_RECORD.json'), encoding='utf-8')); authRec['decisionUrl'] = URL
chk('goEqualsAuthorizationRecord', GO == authRec and list(GO) == list(authRec) and GO['approvedHead'] == AUTH_HEAD, goSha)
chk('activationCommit', git('rev-parse', f'{GO_HEAD}~1') == AUTH_HEAD and git('diff', '--name-only', AUTH_HEAD, GO_HEAD).split() == [GO_PATH])
treeEq = git('rev-parse', f'{REV_HEAD}^{{tree}}') == git('rev-parse', f'{AUTH_HEAD}^{{tree}}')
chk('revocationCommit', git('rev-parse', f'{REV_HEAD}~1') == GO_HEAD and git('diff', '--name-only', GO_HEAD, REV_HEAD).split() == [GO_PATH] and treeEq
    and git('rev-parse', 'HEAD') == REV_HEAD and not os.path.exists(P(GO_PATH)), {'treeEqualsApproved': treeEq})
tok = GO['token']; polSha = fsha(P(POL_PATH))
d1 = lambda s: hashlib.sha256(s.encode()).hexdigest()
fold = lambda rel: d1('\n'.join(f'{n} {fsha(os.path.join(P(rel), n))}' for n in sorted(x for x in os.listdir(P(rel)) if x.endswith('.m'))))
s11d, cmpd = fold('matlab/g2/lp2b1s11'), fold('matlab/g2/lp2b1s11/campaign')
chk('tokenComponents', f'policy={polSha}' in tok and f'lp2b1s11source={s11d}' in tok and f'campaignsource={cmpd}' in tok and A['token'] == tok
    and A['policySHA256'] == polSha, {'policy': polSha, 'lp2b1s11source': s11d, 'campaignsource': cmpd})
R = A['receipt']['record']
chk('receiptLinks', A['receipt']['manifestOK'] is True and R['token'] == tok and R['approvedHead'] == AUTH_HEAD and R['activationHead'] == GO_HEAD
    and R['goFileSHA256'] == goSha and R['campaignId'] == 'G2-LP2B1-S11-001' and R['runName'] == 'run_lp2b1_s11_v1' and R['sourceCommit'] == GO_HEAD,
    {'openedUTC': R['openedUTC']})
Ad = A['admit']['record']
chk('admitAndLedger', A['admit']['manifestOK'] is True and Ad['stateKey'] == 'soft1_S11' and Ad['caseId'] == 'soft1' and Ad['stateIndex'] == 11
    and Ad['token'] == tok and Ad['campaignId'] == 'G2-LP2B1-S11-001' and A['ledger'] == {'integrityOK': True, 'nAdmits': 1, 'nHolds': 0, 'closed': False},
    {'ledger': A['ledger'], 'note': 'single-state policy: no CLOSED ledger entry is written by design'})

# ------------------------------------------------------------------ 3 record links and identity
st, so, ph, tr, K = A['state'], A['solution'], A['phase'], A['terminal'], A['K']
f = lambda n: found[RUNP + n]
chk('recordLinks', A['stateManifestOK'] and A['solutionManifestOK'] and A['phaseManifestOK'] and A['terminalManifestOK']
    and st['meshSHA256'] == f('S11/MESH.mat') == so['meshSHA256'] == ph['meshSHA256'] == A['meshFileSHA256']
    and st['phaseSHA256'] == f('S11/PHASE.mat') == so['phaseSHA256'] == A['phaseSHA256'] and st['solutionSHA256'] == f('S11/SOLUTION.mat') == A['solutionSHA256']
    and tr['stateSHA256'] == tr['parentSHA256'] == f('S11/STATE.mat') == A['stateSHA256'] and A['terminalSHA256'] == f('TERMINAL.mat'))
chk('activationLinksInRecords', st['token'] == so['token'] == ph['token'] == tr['token'] == tok and so['approvedHead'] == AUTH_HEAD and so['activationHead'] == GO_HEAD
    and so['goFileSHA256'] == goSha and st['sourceCommit'] == GO_HEAD and st['policySHA256'] == so['policySHA256'] == polSha
    and st['lp2b1s11SourceSHA256'] == so['lp2b1s11SourceSHA256'] == s11d and st['campaignSourceSHA256'] == so['campaignSourceSHA256'] == cmpd)
chk('parentIsAcceptedS10', st['parentSHA256'] == tr['originalParentSHA256'] == PARENT_S10 == A['target']['parentSHA256'].lower()
    and st['parentSchema'] == 'NewMetacomp.G2.LP2B1S10.State.v1' and fsha(P('outputs/g2_lp2b1_s10_v1/run_lp2b1_s10_v1/soft1/S10/STATE.mat')) == PARENT_S10)
chk('identity', st['caseId'] == so['caseId'] == ph['caseId'] == tr['caseId'] == 'soft1' and st['stateIndex'] == so['stateIndex'] == ph['stateIndex'] == 11
    and list(st['mask']) == list(ph['mask']) == list(tr['mask']) == [1, 0, 0] and st['ratio'] == 0.5 and st['numericalStatus'] == 'ACCEPTED'
    and st['physicalFractureGrowthProven'] is False and tr['physicalArrest'] is False and tr['interfaceEncounter'] is False
    and tr['classification'] == 'CAMPAIGN_LIMIT_REACHED' and tr['lastAcceptedState'] == 11 and tr['candidateIsInformationOnly'] is True)
chk('targetQualification', A['target']['pass'] is True and all(A['target']['checks'].values()) and len(A['target']['checks']) == 7, A['target']['checks'])

# ------------------------------------------------------------------ 4 geometry: canonical digest, arrays, polyline, quality, topology
order = ['X3', 'T3', 'X6', 'T6', 'upperBankT6', 'lowerBankT6', 'nodalQ', 'qActiveT6Rows', 'crackPolyline']


def canon(arrs):
    h = hashlib.sha256()
    for a in arrs:
        h.update(np.asarray(a.shape, dtype='<i8').tobytes()); h.update(np.asarray(a, dtype='<f8').flatten(order='F').tobytes())
    return h.hexdigest()


new = {k: raw('new_' + k) for k in order}; qual = {k: raw('qual_' + k) for k in order}
cn, cq = canon([new[k] for k in order]), canon([qual[k] for k in order])
chk('canonicalDigest', cn == cq == pol['qualification']['canonicalSHA256'] == A['meshCanonical'] == st['canonicalSHA256'] == ph['canonicalSHA256'], cn)
qnames = sorted(k[5:] for k in IX if k.startswith('qual_'))
eqAll = {k: (('new_' + k) in IX and np.array_equal(raw('new_' + k), raw('qual_' + k))) for k in qnames if ('new_' + k) in IX}
chk('arraysEqualQualification', all(eqAll.values()) and set(order) <= set(eqAll) and A['qualificationArraysSHA256'] == pol['qualification']['arrays']['sha256']
    == fsha(P(pol['qualification']['arrays']['path'])) == st['qualificationArraysSHA256'], {'compared': sorted(eqAll), 'qualificationOnly': sorted(set(qnames) - set(eqAll))})
Ps = raw('new_statePoly'); Pf = raw('target_forecastPoly')
chk('polylineIdentity', np.array_equal(new['crackPolyline'], Ps) and np.array_equal(Ps, Pf) and Ps.shape[0] == pol['target']['expectedVertices']
    and list(Ps[-1]) == pol['target']['expectedTip_mm'] == list(st['tip_mm']))
X3, T3 = new['X3'], new['T3'].astype(int) - 1


def tri_area(X, T):
    a, b, c = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
    return 0.5 * ((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]))


def min_angle(X, T):
    a, b, c = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
    ang = []
    for p, q, r in ((a, b, c), (b, c, a), (c, a, b)):
        u, v = q - p, r - p
        ang.append(np.degrees(np.arctan2(np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]), np.sum(u * v, axis=1))))
    return float(np.min(np.minimum(np.minimum(ang[0], ang[1]), ang[2])))


ar = tri_area(X3, T3); mang = min_angle(X3, T3); ex = pol['meshFamily']['expected']
# topology and edge-sharing neighbour ratio (candidate size measures; which one reproduces the recorded ratio is reported, not assumed)
E = np.sort(np.concatenate([T3[:, [0, 1]], T3[:, [1, 2]], T3[:, [2, 0]]]), axis=1); eid = np.repeat(np.arange(len(T3)), 1)
own = np.concatenate([np.arange(len(T3))] * 3)
key = E[:, 0].astype(np.int64) * (len(X3) + 1) + E[:, 1]; o = np.argsort(key, kind='stable'); ks = key[o]
uk, cnt = np.unique(ks, return_counts=True)
nE, nB, nonman = len(uk), int(np.sum(cnt == 1)), int(np.sum(cnt > 2))
usedN = len(np.unique(T3)); euler = usedN - nE + len(T3)
dup = np.where(ks[1:] == ks[:-1])[0]; pa, pb = own[o][dup], own[o][dup + 1]
Lmax = np.max(np.stack([np.linalg.norm(X3[T3[:, i]] - X3[T3[:, (i + 1) % 3]], axis=1) for i in range(3)]), axis=0)
meas = {'longestEdge': Lmax, 'sqrtArea': np.sqrt(np.abs(ar)), 'sqrt2Area': np.sqrt(2 * np.abs(ar))}
ratios = {k: float(np.max(np.maximum(v[pa] / v[pb], v[pb] / v[pa]))) for k, v in meas.items()}
matchR = [k for k, v in ratios.items() if abs(v - ex['maxNeighborRatio']) <= 1e-12]
at = A['attempt']; ind = at.get('independent', {})
chk('meshQuality', len(T3) == ex['T3'] == st['T3'] and float(ar.min()) > 0 and abs(mang - ex['minAngle_deg']) <= 1e-9 and mang >= 20
    and ind.get('minAngle_deg') == ex['minAngle_deg'] and ind.get('maxNeighborRatio') == ex['maxNeighborRatio'] and ex['maxNeighborRatio'] <= 1.8
    and len(matchR) >= 1 and int(new['qActiveT6Rows'].size) == ex['qActiveT6Parents'] and st['pairingGates'] == 10 and st['meshAuditGates'] == 34
    and at['checksPassed'] == at['checksTotal'] == 40 and at['canonicalSHA256'] == pol['qualification']['canonicalSHA256']
    and at['metadataSHA256'] == pol['qualification']['metadataSHA256'] and at['pass'] is True,
    {'T3': len(T3), 'minArea_mm2': float(ar.min()), 'minAngleRecomputed_deg': mang, 'minAngleRecorded_deg': ind.get('minAngle_deg'),
     'edgeNeighbourRatiosRecomputed': ratios, 'measureReproducingRecordedRatio': matchR, 'maxNeighborRatioRecorded': ind.get('maxNeighborRatio'),
     'qActiveT6Parents': int(new['qActiveT6Rows'].size), 'attemptChecks': f"{at['checksPassed']}/{at['checksTotal']}"})
chk('topology', euler == -2 and nonman == 0 and euler == ind.get('euler') and nE == ind.get('edges') and nB == ind.get('boundaryEdges'),
    {'nodesUsed': usedN, 'edges': nE, 'boundaryEdges': nB, 'nonmanifold': nonman, 'euler': euler})


def stations(X, Pl):
    tt = np.diff(Pl, axis=0); L = np.linalg.norm(tt, axis=1); tt = tt / L[:, None]; Sv = np.concatenate([[0], np.cumsum(L)])
    dk = np.empty((len(X), len(L))); lk = np.empty_like(dk)
    for q in range(len(L)):
        l = np.clip((X - Pl[q]) @ tt[q], 0, L[q]); dk[:, q] = np.linalg.norm(X - (Pl[q] + l[:, None] * tt[q]), axis=1); lk[:, q] = l
    k = np.argmin(dk, axis=1)
    return Sv[k] + lk[np.arange(len(X)), k], k


X6 = new['X6']; up = new['upperBankT6'].astype(int).ravel() - 1; lo = new['lowerBankT6'].astype(int).ravel() - 1
su, _ = stations(X6[up], Ps); sl, _ = stations(X6[lo], Ps); up = up[np.argsort(su, kind='stable')]; lo = lo[np.argsort(sl, kind='stable')]
pair = float(np.max(np.linalg.norm(X6[up] - X6[lo], axis=1))); shared = sorted(set(up.tolist()) & set(lo.tolist())); tip = Ps[-1]
tipNode = int(raw('qual_physicalTipNode').ravel()[0]) - 1 if 'qual_physicalTipNode' in IX else shared[0]
chk('banksAndUniqueTip', pair <= 1e-9 and len(shared) == 1 and shared[0] == tipNode and up[-1] == lo[-1] == tipNode and np.all(up[:-1] != lo[:-1])
    and float(np.linalg.norm(X6[tipNode] - tip)) <= 1e-9, {'stations': int(len(up)), 'pairResidual_mm': pair, 'tipOffset_mm': float(np.linalg.norm(X6[tipNode] - tip))})

# protected near-tip disk against the accepted S10 MESH, compared in the LOCAL tip frame (rigid motion), never in global coordinates
T6 = new['T6'].astype(int) - 1; P10 = raw('s10_crackPolyline'); X610 = raw('s10_X6'); T610 = raw('s10_T6').astype(int) - 1
rad = pol['meshFamily']['expected']['collarRadius_mm'] + 1e-9


def local_disk(X, T, Pl):
    tp = Pl[-1]; t = (Pl[-1] - Pl[-2]) / np.linalg.norm(Pl[-1] - Pl[-2]); n = np.array([-t[1], t[0]])
    inside = np.all(np.linalg.norm(X[T] - tp, axis=2) <= rad, axis=1)
    L = np.stack([(X - tp) @ t, (X - tp) @ n], axis=1)
    el = L[T[inside]]                                            # (m, 6, 2) local coordinates, element node order kept
    cen = el.mean(axis=1); o = np.lexsort((np.round(cen[:, 1], 6), np.round(cen[:, 0], 6)))
    return el[o], int(inside.sum())


dn, cn_ = local_disk(X6, T6, Ps); d10, c10 = local_disk(X610, T610, P10)
dd = float(np.max(np.abs(dn - d10))) if dn.shape == d10.shape else float('inf')
gl = float(np.max(np.abs(X6[T6[np.all(np.linalg.norm(X6[T6] - tip, axis=2) <= rad, axis=1)]].mean(axis=1)))) if cn_ else 0.0
chk('protectedDiskLocalFrameEqualsS10', dn.shape == d10.shape and cn_ > 0 and dd <= tol['nodeMatch_mm'],
    {'elementsInDisk': cn_, 'elementsInS10Disk': c10, 'radius_mm': rad - 1e-9, 'maxLocalDiff_mm': dd,
     'note': 'rigid-motion invariance only; no same-geometry baseline exists, so this is not an equivalence claim'})

# ------------------------------------------------------------------ 5 phase owners, labels, areas; solver gates; BVP
on, ln = raw('new_owner').ravel().astype(int), raw('new_labels').ravel().astype(int)
expectLab = np.where(on == 1, 2, 1)                              # mask 100: only ring 1 is active
Aabs = np.abs(ar); Aact = float(np.sum(Aabs[ln == 2])); oc = [int(np.sum(on == i)) for i in range(4)]
ownArea = [float(np.sum(Aabs[on == i])) for i in range(4)]
# ring polygons extracted from the mesh: T3 nodes on each ring circle / hole circle, sorted by angle
cen = np.array(geo['centres_mm']); Rr, Rh = geo['ringR_mm'], geo['holeR_mm']


def poly_from_nodes(c, R):
    d = np.linalg.norm(X3 - c, axis=1); sel = X3[np.abs(d - R) <= 1e-9]
    return sel[np.argsort(np.arctan2(sel[:, 1] - c[1], sel[:, 0] - c[0]))]


ringP = [poly_from_nodes(c, Rr) for c in cen]; holeP = [poly_from_nodes(c, Rh) for c in cen]
shoe = lambda Q: 0.5 * abs(float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1])))
annulus = [shoe(r) - shoe(h) for r, h in zip(ringP, holeP)]
chk('phase', np.array_equal(ln, expectLab) and len(on) == len(T3) and oc == [18295, 4094, 4084, 4088]
    and [int(np.sum(ln == 1)), int(np.sum(ln == 2))] == list(K['phaseCounts']) == list(st['phaseCounts'])
    and abs(Aact - K['activeArea_mm2']) <= 1e-9 * Aact and K['activeArea_mm2'] == st['activeArea_mm2'] and list(ph['chordsPerCircle']) == [76, 76, 76]
    and A['phaseAudit'] == {'auditPass': True, 'pairingPass': True, 'auditGates': 34, 'pairingGates': 10}
    and [len(r) for r in ringP] == [76, 76, 76] and [len(h) for h in holeP] == [152, 152, 152]
    and max(abs(ownArea[i + 1] - annulus[i]) for i in range(3)) <= 1e-9 * annulus[0],
    {'ownerCounts': oc, 'labelCounts': [int(np.sum(ln == 1)), int(np.sum(ln == 2))], 'ownerAreas_mm2': ownArea, 'polygonAnnulusAreas_mm2': annulus,
     'activeAreaRecomputed_mm2': Aact, 'activeAreaRecorded_mm2': K['activeArea_mm2'], 'ringVertices': [len(r) for r in ringP], 'holeVertices': [len(h) for h in holeP]})
gates = K['criteria']
chk('solverGates16', len(gates) == 16 and all(v is True for v in gates.values()) and K['pass'] is True and K['failedCriteria'] in ([], None, ''), sorted(gates))
u = raw('new_u').ravel(); ld = int(K['loadNode']) - 1
chk('uShapeLoadCompliance', u.size == 2 * len(X6) and np.all(np.isfinite(u)) and list(X6[ld]) == [254.0, 203.2] and u[2 * ld + 1] == K['uyLoad_mm']
    and K['compliance_mm_per_N'] == abs(K['uyLoad_mm']) == st['compliance_mm_per_N'], {'dofs': int(u.size), 'compliance_mm_per_N': K['compliance_mm_per_N']})
mg = so['memoryGate']
chk('memoryGateBeforeSolve', mg['pass'] is True and mg['freeGiB'] >= 7 and mg['minGiB'] == 7, mg)


# ------------------------------------------------------------------ 6 numerics recomputed; clearances (circles and actual polygons)
def mts(KI, KII):
    th = 2.0 * math.atan(-2.0 * KII / (KI + math.sqrt(KI * KI + 8.0 * KII * KII)))
    st_ = abs(KI * math.sin(th) + KII * (3 * math.cos(th) - 1)) / math.hypot(KI, KII)
    fh = lambda x: math.cos(x / 2) * (KI * math.cos(x / 2) ** 2 - 1.5 * KII * math.sin(x)); h = 1e-6
    return th, st_, fh(th) > 0 and (fh(th + h) - 2 * fh(th) + fh(th - h)) / h / h < 0


KI, KII = K['KI'], K['KII']; Kr = math.hypot(KI, KII); G = Kr * Kr / E_MPa
th, stn, tens = mts(KI, KII)
ed = raw('new_EDI_all')
rec = {'G': (G, st['G']), 'JoverGminus1': (K['J'] / G - 1, st['JoverGminus1']), 'KIIoverKI': (KII / KI, st['KIIoverKI']), 'MTS_deg': (math.degrees(th), st['MTS_deg']),
       'CODminusEDI_rel': (max(abs(K['KI_COD'] - KI), abs(K['KII_COD'] - KII)) / Kr, st['CODminusEDI_rel']),
       'pathSpread_rel': (float(np.max(np.max(ed[:, :2], axis=0) - np.min(ed[:, :2], axis=0))) / Kr, st['pathSpread_rel']),
       'quad4x4_rel': (max(abs(K['EDI4x4'][0] - KI), abs(K['EDI4x4'][1] - KII)) / Kr, st['quad4x4_rel']),
       'KI_MPa_sqrt_m_per_kN': (KI * 1000 / math.sqrt(1000), K['KI_MPa_sqrt_m_per_kN']), 'KII_MPa_sqrt_m_per_kN': (KII * 1000 / math.sqrt(1000), K['KII_MPa_sqrt_m_per_kN'])}
agree = {k: {'audit': a, 'recorded': b, 'absDiff': abs(a - b), 'ok': abs(a - b) <= 1e-12 * max(abs(a), abs(b), 1e-300) or abs(a - b) <= 1e-15} for k, (a, b) in rec.items()}
chk('numericsRecomputed', all(v['ok'] for v in agree.values()) and st['KI'] == KI and st['KII'] == KII and st['J'] == K['J'], {k: v for k, v in agree.items()})
chk('mtsAdmissible', KI > 0 and stn <= tol['mtsStationarity_rel'] and tens and A['newMTS']['status'] == 'OK' and A['newMTS']['admissibleForStep'] is True,
    {'stationarity': stn, 'tensileMaximum': tens})


def seg_dist(p, a, b):
    ab = b - a; t = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1); return float(np.linalg.norm(p - (a + t * ab)))


def seg_seg(a, b, c, d):
    return min(seg_dist(a, c, d), seg_dist(b, c, d), seg_dist(c, a, b), seg_dist(d, a, b))   # non-intersecting segments


def poly_dists(Pl, polys):
    a, b = Pl[-2], Pl[-1]; segD, tipD = [], []
    for Q in polys:
        e = list(zip(Q, np.roll(Q, -1, axis=0)))
        segD.append(min(seg_seg(a, b, c, d) for c, d in e)); tipD.append(min(seg_dist(b, c, d) for c, d in e))
    return segD, tipD


def classify(tp, ringActive):
    gap = np.linalg.norm(cen - tp, axis=1) - guard['ringR_mm'] - guard['guideRadius_mm']
    bad = [i for i in range(3) if gap[i] < guard['minGap_mm']]
    if not bad:
        return 'MATRIX_ADVANCE', gap
    i = min(bad, key=lambda j: gap[j])
    return ('INTERFACE_APPROACH' if ringActive[i] else 'PASSIVE_CONTOUR_APPROACH'), gap


dc = np.linalg.norm(cen - tip, axis=1)
sR, tR = poly_dists(Ps, ringP); sH, tH_ = poly_dists(Ps, holeP)
clsS11, gapS11 = classify(tip, [True, False, False])
cg = st.get('clearance', {}) if isinstance(st.get('clearance'), dict) else {}
chk('ringAndHoleDistances', np.max(np.abs(dc - Rr - np.array(st['tipToRingCircle_mm']))) <= 1e-12
    and np.max(np.abs(dc - Rh - np.array(st['tipToHoleCircle_mm']))) <= 1e-12 and st['classification'] == clsS11 == 'MATRIX_ADVANCE'
    and np.max(np.abs(gapS11 - np.array(st['guideRingGap_mm']))) <= 1e-12 and min(gapS11) >= 1.0
    and np.max(np.abs(np.array(st['guideRingGap_mm']) - np.array(pol['target']['guideRingGap_mm']))) <= 1e-12
    and abs(sR[0] - pol['target']['actualArchivedRing1PolygonDistance_mm']) <= 1e-9,
    {'tipToRingCircle_mm': (dc - Rr).tolist(), 'tipToHoleCircle_mm': (dc - Rh).tolist(), 'guideRingGap_mm': gapS11.tolist(),
     'segmentToRingPolygon_mm': sR, 'tipToRingPolygon_mm': tR, 'segmentToHolePolygon_mm': sH, 'tipToHolePolygon_mm': tH_})
chk('kinkAdmissibilityRecorded', st['kinkGatesPass'] is True)

# ------------------------------------------------------------------ 7 recurrence of every state of every history
hist = {c: sorted(v if isinstance(v, list) else [v], key=lambda e: e['stateIndex']) for c, v in HI.items()}
recur = {}
for c, ch in hist.items():
    chk(f'history_{c}_complete', [e['stateIndex'] for e in ch] == list(range(12)) and all(e['manifestOK'] for e in ch)
        and all(abs(e['arc_mm'] - (25.4 + 4 * e['stateIndex'])) <= 1e-9 for e in ch))
    worst = 0.0; worstAng = 0.0
    for a_, b_ in zip(ch[:-1], ch[1:]):
        Pa_ = raw(f'hist_{c}_S{a_["stateIndex"]}_poly'); Pb_ = raw(f'hist_{c}_S{b_["stateIndex"]}_poly')
        t = (Pa_[-1] - Pa_[-2]) / np.linalg.norm(Pa_[-1] - Pa_[-2]); n_ = np.array([-t[1], t[0]])
        thA, _, _ = mts(a_['KI'], a_['KII'])
        nxt = Pa_[-1] + 4.0 * (math.cos(thA) * t + math.sin(thA) * n_)
        worst = max(worst, float(np.linalg.norm(nxt - Pb_[-1])), float(np.max(np.abs(Pb_[:-1] - Pa_)) if Pb_.shape[0] == Pa_.shape[0] + 1 else 1e9))
        worstAng = max(worstAng, abs(math.degrees(thA) - a_['MTS_deg']))
    recur[c] = {'maxTipRecurrenceError_mm': worst, 'maxMTSdiff_deg': worstAng}
    chk(f'history_{c}_recurrence', worst <= 1e-9 and worstAng <= 1e-9, recur[c])
    gerr = max(abs((e['KI'] ** 2 + e['KII'] ** 2) / E_MPa / e['G'] - 1) for e in ch)
    chk(f'history_{c}_G_identity', gerr <= 1e-12, gerr)
chk('S11parentInHistory', hist['soft1'][10]['sha256'] == PARENT_S10 and hist['soft1'][11]['sha256'] == f('S11/STATE.mat')
    and hist['soft1'][11]['parentSHA256'] == PARENT_S10)
heading = math.degrees(math.atan2(Ps[-1, 1] - Ps[-2, 1], Ps[-1, 0] - Ps[-2, 0]))
t11 = (Ps[-1] - Ps[-2]) / np.linalg.norm(Ps[-1] - Ps[-2]); n11 = np.array([-t11[1], t11[0]])
chk('headingTangent', abs(heading - st['heading_deg']) <= 1e-12 * 100 and np.max(np.abs(t11 - np.array(st['tangent']))) <= 1e-15 and abs(np.linalg.norm(Ps[-1] - Ps[-2]) - 4) <= 1e-12,
    {'heading_deg': heading, 'stepLength_mm': float(np.linalg.norm(Ps[-1] - Ps[-2]))})

# ------------------------------------------------------------------ 8 the four information-only S12 candidates under the ORIGINAL guard
cases = ['H', 'stiff13', 'soft2', 'soft1']
masks = {c: list(TE[c]['record']['mask']) for c in cases}
s12 = {}
for c in cases:
    e = hist[c][11]; Pc = raw(f'hist_{c}_S11_poly'); tc = (Pc[-1] - Pc[-2]) / np.linalg.norm(Pc[-1] - Pc[-2]); nc = np.array([-tc[1], tc[0]])
    thc, stc, tensc = mts(e['KI'], e['KII']); tip12 = Pc[-1] + 4.0 * (math.cos(thc) * tc + math.sin(thc) * nc)
    trc = TE[c]['record']; cand = trc['candidate']; Pk = raw(f'term_{c}_S12_poly')
    act = [bool(m) for m in masks[c]]; cls, gap = classify(tip12, act)
    sRc, tRc = poly_dists(Pk, ringP); sHc, tHc = poly_dists(Pk, holeP)
    dcc = np.linalg.norm(cen - tip12, axis=1)
    near = int(np.argmin(gap))
    s12[c] = {'mask': masks[c], 'S11tip_mm': Pc[-1].tolist(), 'MTS_S11_deg': math.degrees(thc), 'S12tip_mm': tip12.tolist(),
              'S12tipRecordedError_mm': float(np.linalg.norm(Pk[-1] - tip12)), 'S12heading_deg': math.degrees(math.atan2(*(tip12 - Pc[-1])[::-1])),
              'tipToRingCircle_mm': (dcc - Rr).tolist(), 'tipToHoleCircle_mm': (dcc - Rh).tolist(), 'guideRingGap_mm': gap.tolist(),
              'segmentToRingPolygon_mm': sRc, 'tipToRingPolygon_mm': tRc, 'segmentToHolePolygon_mm': sHc, 'tipToHolePolygon_mm': tHc,
              'classificationAudit': cls, 'classificationRecorded': cand.get('classification'), 'nearestGuideRing': near + 1,
              'nearestGuideRingActive': act[near], 'guideOverlapsRingCircle_mm': float(max(0.0, -(gap[near]))),
              'crackSegmentIntersectsRingOrHole': bool(min(sRc + sHc) <= 0.0), 'terminalClassification': trc['classification'],
              'informationOnly': trc['candidateIsInformationOnly']}
    ok = (np.array_equal(Pk[:-1], Pc) and s12[c]['S12tipRecordedError_mm'] <= 1e-12 and cls == cand.get('classification')
          and np.max(np.abs(gap - np.array(cand['clearance']['guideRingMargin_mm']))) <= 1e-12
          and np.max(np.abs(dcc - Rr - np.array(cand['clearance']['tipToNominalRing_mm']))) <= 1e-12
          and trc['classification'] == 'CAMPAIGN_LIMIT_REACHED' and trc['candidateIsInformationOnly'] is True and trc['interfaceEncounter'] is False
          and trc['physicalArrest'] is False and TE[c]['manifestOK'] is True and min(sRc + sHc) > 0)
    if isinstance(cand.get('clearance'), dict) and 'segmentToRingPolygon_mm' in cand['clearance']:
        ok = ok and np.max(np.abs(np.array(sRc) - np.array(cand['clearance']['segmentToRingPolygon_mm']))) <= 1e-9 \
            and np.max(np.abs(np.array(sHc) - np.array(cand['clearance']['segmentToHolePolygon_mm']))) <= 1e-9
    chk(f'S12forecast_{c}', ok, s12[c])
chk('S12soft1EqualsDriverRecord', np.array_equal(raw('s12_poly'), raw('term_soft1_S12_poly')) and S['driver']['S12']['classification'] == s12['soft1']['classificationAudit'])

# ------------------------------------------------------------------ 9 counts from the log and records
logt = open(os.path.join(RD, 's11_campaign.log'), 'rb').read()
logt = logt.decode('utf-16') if logt[:2] in (b'\xff\xfe', b'\xfe\xff') else logt.decode('utf-8-sig', 'replace')
counts = {'entryCalls': logt.count('S11_ENTRY_CALL'), 'physicalSolveLines': len(re.findall(r'^G2_M4B_SIF ', logt, re.M)),
          'geometryAdmissionLines': len(re.findall(r'^G2_LP2B1S11_GEOMETRY GEOMETRY_h040', logt, re.M)), 'acceptedLines': logt.count('G2_LP2B1S11_ACCEPTED'),
          'admitRecords': sum(1 for k in recf if re.search(r'ADMIT_.*\.mat$', k)), 'solutionRecords': sum(1 for k in found if k.endswith('/SOLUTION.mat')),
          'attemptRecords': sum(1 for k in found if k.endswith('/ATTEMPT.json')), 'wrapperAdmissions': S['admissions'], 'wrapperSolveCalls': S['solveCalls']}
chk('countsActualFEM', counts == {'entryCalls': 1, 'physicalSolveLines': 1, 'geometryAdmissionLines': 1, 'acceptedLines': 1, 'admitRecords': 1,
                                  'solutionRecords': 1, 'attemptRecords': 1, 'wrapperAdmissions': 1, 'wrapperSolveCalls': 1}, counts)
mt = os.path.getmtime
seq = [mt(os.path.join(recRoot, 'RECEIPT.mat')), mt(os.path.join(recRoot, 'ADMIT_soft1_S11.mat')), mt(os.path.join(runRoot, 'soft1', 'S11', 'MESH.mat')),
       mt(os.path.join(runRoot, 'soft1', 'S11', 'SOLUTION.mat')), mt(os.path.join(runRoot, 'soft1', 'S11', 'STATE.mat')), mt(os.path.join(runRoot, 'soft1', 'TERMINAL.mat')), mt(summ)]
chk('ordering', all(a_ <= b_ for a_, b_ in zip(seq[:-1], seq[1:])), [s_ - seq[0] for s_ in seq])

# ------------------------------------------------------------------ 10 scientific comparison at s = 69.4 mm (original H/stiff13/soft2 S11)
sci = {'common_s_mm': 69.4, 'E_matrix_MPa': E_MPa, 'note': 'H, stiff13, soft2 S11 are the ORIGINAL LP2-A3 records; soft1 S10 is the accepted LP2-B1-S10 state'}
H11 = hist['H'][11]
assert H11['path'].endswith('run_lp2a3_s9_s11_v1/H/S11/STATE.mat')
PH = raw('hist_H_S11_poly'); tH = (PH[-1] - PH[-2]) / np.linalg.norm(PH[-1] - PH[-2]); nH = np.array([-tH[1], tH[0]])
tab = {}
for c in cases:
    e = hist[c][11]; Pc = raw(f'hist_{c}_S11_poly'); tipc = Pc[-1]; tc = (Pc[-1] - Pc[-2]) / np.linalg.norm(Pc[-1] - Pc[-2])
    Gc = (e['KI'] ** 2 + e['KII'] ** 2) / E_MPa; GH = (H11['KI'] ** 2 + H11['KII'] ** 2) / E_MPa; thc, _, _ = mts(e['KI'], e['KII'])
    dcc = np.linalg.norm(cen - tipc, axis=1); sRc, tRc = poly_dists(Pc, ringP); sHc, tHc = poly_dists(Pc, holeP); clc, gpc = classify(tipc, [bool(m) for m in masks[c]])
    tab[c] = {'mask': e['mask'], 'ratio': e['ratio'], 'path': e['path'], 'tip_mm': tipc.tolist(), 'KI': e['KI'], 'KII': e['KII'], 'KIIoverKI': e['KII'] / e['KI'],
              'mixityPsi_deg': math.degrees(math.atan2(e['KII'], e['KI'])), 'J': e['J'], 'JoverG': e['J'] / Gc, 'G': Gc, 'G_recorded': e['G'], 'F_G': Gc / GH - 1,
              'MTS_deg': math.degrees(thc), 'MTS_recorded_deg': e['MTS_deg'], 'heading_deg': math.degrees(math.atan2(tc[1], tc[0])),
              'offsetFromH_mm': float(np.linalg.norm(tipc - PH[-1])), 'signedLateralOffsetFromH_mm': float((tipc - PH[-1]) @ nH),
              'alongOffsetFromH_mm': float((tipc - PH[-1]) @ tH), 'tipToRingCircle_mm': (dcc - Rr).tolist(), 'tipToHoleCircle_mm': (dcc - Rh).tolist(),
              'segmentToRingPolygon_mm': sRc, 'tipToRingPolygon_mm': tRc, 'segmentToHolePolygon_mm': sHc, 'tipToHolePolygon_mm': tHc,
              'guideRingGap_mm': gpc.tolist(), 'classification': clc, 'compliance_mm_per_N': e['compliance_mm_per_N']}
sci['S11'] = tab
evo = {}
for c in cases:
    rows = []
    for k in range(12):
        e, h = hist[c][k], hist['H'][k]
        Gc = (e['KI'] ** 2 + e['KII'] ** 2) / E_MPa; GH = (h['KI'] ** 2 + h['KII'] ** 2) / E_MPa
        Pc = raw(f'hist_{c}_S{k}_poly'); Phk = raw(f'hist_H_S{k}_poly'); tk = (Phk[-1] - Phk[-2]) / np.linalg.norm(Phk[-1] - Phk[-2]); nk = np.array([-tk[1], tk[0]])
        tck = (Pc[-1] - Pc[-2]) / np.linalg.norm(Pc[-1] - Pc[-2]); thc, _, _ = mts(e['KI'], e['KII'])
        rows.append({'state': k, 's_mm': e['arc_mm'], 'G': Gc, 'F_G': Gc / GH - 1, 'KI': e['KI'], 'KII': e['KII'], 'KIIoverKI': e['KII'] / e['KI'],
                     'MTS_deg': math.degrees(thc), 'heading_deg': math.degrees(math.atan2(tck[1], tck[0])),
                     'lateralOffsetFromH_mm': float((Pc[-1] - Phk[-1]) @ nk), 'tipToRing1Circle_mm': float(np.linalg.norm(cen[0] - Pc[-1]) - Rr),
                     'compliance_mm_per_N': e['compliance_mm_per_N']})
    evo[c] = rows
sci['evolution'] = evo
for c in ('soft1', 'stiff13', 'soft2'):
    fc = [r['F_G'] for r in evo[c]]
    sci[f'{c}_F_G_increments'] = [fc[k + 1] - fc[k] for k in range(11)]
f1 = [r['F_G'] for r in evo['soft1']]
sci['soft1_F_G_S10_to_S11'] = {'S9': f1[9], 'S10': f1[10], 'S11': f1[11], 'change': f1[11] - f1[10], 'relativeChange': f1[11] / f1[10] - 1}
sci['G_increase_S10_to_S11'] = {c: hist[c][11]['G'] / hist[c][10]['G'] - 1 for c in cases}
sci['S12'] = s12
out = {'schema': 'NewMetacomp.G2.LP2B1S11.IndependentAudit.v1', 'pass': not problems, 'problems': problems, 'checks': checks, 'detail': detail,
       'outcome': 'ACCEPTED_INDEPENDENTLY_CONFIRMED' if not problems else 'VERIFY_HOLD', 'physicalSolvesAttempted': 1, 'physicalSolvesCompleted': 1, 'admissions': 1,
       'entryInvocations': counts['entryCalls'], 'goFileSHA256': goSha, 'recurrence': recur, 'science': sci}
assert not os.path.exists(OUT), OUT
json.dump(out, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print('AUDIT', 'PASS' if not problems else 'VERIFY_HOLD', f'{sum(checks.values())}/{len(checks)}', problems)
