"""Independent hashcheck of the LP2-B1-S11 readiness pins (Python only; reads files; writes one JSON). Backup locations are arguments.
Recomputes, without MATLAB: the policy SHA-256; every file pin of the policy; the g2, lp2, lp2a2, lp2a3, lp2b1, lp2b1eq, closure, lp2b1s10,
lp2b1s11 (WP1) and lp2b1s11/campaign source digests; the fields of the accepted S10 token that bind the inherited code; the parent,
qualification and S10 campaign evidence manifest digests and the full S11 token string exactly as g2_lp2b1s11_context builds them; the
canonical digest of the WP1 qualification and the geometry-replay arrays from raw little-endian exports; six archives on both devices;
absence of the GO, run/receipt roots and summary; the token, policy and source digests recorded in the zero-FEM tests, the target
qualification and the geometry replay.
usage: python -I lp2b1s11_hashcheck.py <execRepo> <testsJson> <wp0Json> <replayJson> <exportDir> <localBackupDir> <offDeviceDir> <out.json>"""
import hashlib, json, os, sys
R, tj, wj, rj, xd, BK, OFF, out = sys.argv[1:9]


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


P = lambda rel: os.path.join(R, *rel.split('/'))
sha = lambda rel: fsha(P(rel))
d1 = lambda s: hashlib.sha256(s.encode('utf-8')).hexdigest()


def folder(rel):
    d = P(rel); return d1('\n'.join(f'{n} {fsha(os.path.join(d, n))}' for n in sorted(x for x in os.listdir(d) if x.endswith('.m'))))


def g2digest():
    d = P('matlab/g2'); L = [(n, os.path.join(d, n)) for n in os.listdir(d) if n.endswith('.m')]
    v = os.path.join(d, 'vendor_p010_a14d8872'); L += [('vendor_p010_a14d8872/' + n, os.path.join(v, n)) for n in os.listdir(v) if n.endswith('.m')]
    return d1('\n'.join(f'{r} {fsha(p)}' for r, p in sorted(L)))


polf = 'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json'; pol = json.load(open(P(polf), encoding='utf-8')); ps = sha(polf)
pr = json.load(open(P(pol['policyPins']['lp2b1s11Prereg']['path']), encoding='utf-8'))
c = {}; detail = {}; pins = []


def walk(x):
    if isinstance(x, dict):
        if isinstance(x.get('path'), str) and isinstance(x.get('sha256'), str):
            pins.append((x['path'], x['sha256'].lower()))
        for v in x.values():
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)


walk(pol)
bad = [p for p, h in pins if not os.path.isfile(P(p)) or sha(p) != h]
c['allPolicyFilePins'] = not bad and len(pins) >= 50; detail['filePins'] = len(pins); detail['filePinsBad'] = bad
src = {'g2SourceSHA256': g2digest(), 'lp2SourceSHA256': folder('matlab/g2/lp2'), 'lp2a2SourceSHA256': folder('matlab/g2/lp2a2'),
       'lp2a3SourceSHA256': folder('matlab/g2/lp2a3'), 'lp2b1SourceSHA256': folder('matlab/g2/lp2b1'), 'lp2b1eqSourceSHA256': folder('matlab/g2/lp2b1eq'),
       'closureSourceSHA256': folder('scripts/g2/lp2a2/closure'), 'lp2b1s10SourceSHA256': folder('matlab/g2/lp2b1s10'),
       'lp2b1s11SourceSHA256': folder('matlab/g2/lp2b1s11'), 'lp2b1s11CampaignSourceSHA256': folder('matlab/g2/lp2b1s11/campaign')}
sp = pol['sourcePins']
c['sourceDigests'] = all(src[k] == sp[k].lower() for k in src); detail['sourceDigests'] = src
s10 = json.load(open(P('matlab/g2/lp2b1s10/G2_LP2B1S10_POLICY_v1.json'), encoding='utf-8'))
c['inheritedDigestsEqualAcceptedS10'] = all(s10['sourcePins'][k] == sp[k] for k in ('g2SourceSHA256', 'lp2SourceSHA256', 'lp2a2SourceSHA256', 'lp2a3SourceSHA256',
                                                                                 'lp2b1SourceSHA256', 'lp2b1eqSourceSHA256', 'closureSourceSHA256', 'lp2b1s10SourceSHA256'))
c['wp1DigestEqualsPreregistration'] = src['lp2b1s11SourceSHA256'] == pr['sourcePins']['lp2b1s11SourceSHA256'] == 'f8e4af867c0ff7001276e851f705a58c5fd96eebc7a82c7d90ed0cae670f3f6b'
# ---- the accepted S10 token: its code-binding fields equal the recomputed digests, and it equals the token of the accepted summary
t10 = pol['parent']['s10Token']; f10 = dict(x.split('=', 1) for x in t10.split('|')[1:] if '=' in x)
summ = json.load(open(P('outputs/LP2B1S10_CAMPAIGN.json'), encoding='utf-8'))
c['s10TokenBindsRecomputedCode'] = (t10.startswith('G2LP2B1S10|') and f10['policy'] == sha('matlab/g2/lp2b1s10/G2_LP2B1S10_POLICY_v1.json') and f10['g2source'] == src['g2SourceSHA256']
                                    and f10['lp2source'] == src['lp2SourceSHA256'] and f10['lp2a2source'] == src['lp2a2SourceSHA256'] and f10['lp2a3source'] == src['lp2a3SourceSHA256']
                                    and f10['lp2b1source'] == src['lp2b1SourceSHA256'] and f10['lp2b1eqsource'] == src['lp2b1eqSourceSHA256']
                                    and f10['closure'] == src['closureSourceSHA256'] and f10['lp2b1s10source'] == src['lp2b1s10SourceSHA256']
                                    and summ['driver']['token'] == t10 and f10['campaign'] == 'G2-LP2B1-S10-001')
c['parentEqualsPreregistration'] = pol['parent'] == pr['parent']
# ---- manifests and token, exactly as g2_lp2b1s11_context
L = lambda x: f"{x['path']} {x['sha256']}"
p = pol['parent']; q = pol['qualification']; e = pol['s10Evidence']; tg = pol['target']
pl = []
for k in ('STATE', 'PHASE', 'SOLUTION', 'TERMINAL', 'ADMIT', 'RECEIPT'):
    pl += [L(p[k]['record']), L(p[k]['manifest'])]
pl += [L(p['MESH']), L(p['summary']), 's10token ' + d1(p['s10Token']), 'originalS9 ' + p['originalS9StateSHA256'], 'expectedTip %.17g %.17g' % tuple(tg['expectedTip_mm'])]
ql = [L(q[k]) for k in ('arrays', 'attemptJson', 'repeatArrays', 'repeatJson', 'wp0Target', 'wp1Target', 'wp1Repeat')]
ql += ['canonical ' + q['canonicalSHA256'], 'metadata ' + q['metadataSHA256'], 'expected T3=%d minAngle=%.17g maxRatio=%.17g' % (q['T3'], q['minAngle_deg'], q['maxNeighborRatio'])]
el = [L(e['archiveRecord']), L(e['policy']), L(e['independentAudit']), 's10archive ' + e['archiveSHA256']] + [L(x) for x in e['outputs']]
pman = d1('\n'.join(sorted(pl))); qman = d1('\n'.join(sorted(ql))); eman = d1('\n'.join(sorted(el))); au = pol['authorization']
tok = ('G2LP2B1S11|policy=%s|g2source=%s|lp2source=%s|lp2a2source=%s|lp2a3source=%s|lp2b1source=%s|lp2b1eqsource=%s|closure=%s|lp2b1s10source=%s|'
       'lp2b1s11source=%s|campaignsource=%s|parent=%s|qualification=%s|s10campaign=%s|case=soft1|state=S11|admissions=1|seed=0.40|campaign=%s|run=%s') % (
       ps, sp['g2SourceSHA256'].lower(), sp['lp2SourceSHA256'].lower(), sp['lp2a2SourceSHA256'].lower(), sp['lp2a3SourceSHA256'].lower(), sp['lp2b1SourceSHA256'].lower(),
       sp['lp2b1eqSourceSHA256'].lower(), sp['closureSourceSHA256'].lower(), sp['lp2b1s10SourceSHA256'].lower(), src['lp2b1s11SourceSHA256'], src['lp2b1s11CampaignSourceSHA256'],
       pman, qman, eman, au['campaignId'], au['runName'])
T = json.load(open(tj, encoding='utf-8')); W = json.load(open(wj, encoding='utf-8')); G = json.load(open(rj, encoding='utf-8'))
c['tokenReconstructedEqualsTestsWp0Replay'] = tok == T['token'] == W['token'] == G['token']
c['testsPolicyAndSource'] = (T['policySHA256'] == ps == W['policySHA256'] and T['campaignSourceSHA256'] == src['lp2b1s11CampaignSourceSHA256'] == W['campaignSourceSHA256']
                             and T['lp2b1s11SourceSHA256'] == src['lp2b1s11SourceSHA256'])
c['testsAllPassedZeroFEM'] = T['passed'] == T['total'] and T['physicalSolves'] == 0 and T['total'] >= 40
c['targetQualificationPass'] = W['target']['pass'] is True and W['physicalSolves'] == 0 and W['rootsAbsent'] is True
g = G['geometry']; ex = pol['meshFamily']['expected']
c['geometryReplayPass'] = (G['stage'] == 'GEOMETRY_REPLAY_NO_SOLVE' and g['pass'] is True and g['canonicalSHA256'] == q['canonicalSHA256'] and g['metadataSHA256'] == q['metadataSHA256']
                           and g['T3'] == ex['T3'] and g['minAngle_deg'] == ex['minAngle_deg'] and g['maxNeighborRatio'] == ex['maxNeighborRatio'] and g['chordsPerCircle'] == [76, 76, 76]
                           and g['actualClassification'] == 'MATRIX_ADVANCE' and min(g['guideRingGap_mm']) >= 1 and G['solveCalls'] == 0 and g['attemptChecks'] == '40/40'
                           and g['stations']['nearTip'] == ex['nearTipStations'])
detail.update(parentManifestSHA256=pman, qualificationManifestSHA256=qman, s10EvidenceManifestSHA256=eman, token=tok, testsPassed=f"{T['passed']}/{T['total']}")
# ---- canonical digests from raw exports
X = json.load(open(os.path.join(xd, 'EXPORT_INDEX.json'), encoding='utf-8')); can = {}
for s in X['sets']:
    h = hashlib.sha256()
    for a in s['arrays']:
        b = open(os.path.join(xd, a['file']), 'rb').read(); assert len(b) == 8 * a['numel'], a
        h.update(b''.join(int(v).to_bytes(8, 'little', signed=True) for v in a['size'])); h.update(b)
    can[s['name']] = {'recomputed': h.hexdigest(), 'expected': s['expectedCanonicalSHA256'], 'sourceFileSHA256': s['sourceFileSHA256']}
c['canonicalFromRawExports'] = len(can) == 2 and all(v['recomputed'] == q['canonicalSHA256'] == v['expected'] for v in can.values())
c['qualificationArraysFileEqualsPin'] = can['Q_soft1_S11']['sourceFileSHA256'] == q['arrays']['sha256']
detail['canonical'] = can
# ---- archives, GO and roots
AR = {'NewMetacomp_G2_LP2A3_Records_20261126.zip': 'e089d749737f6c5259e6ad391c785b6ac222a636ca4716aaefbbde2fd5186dc6',
      'NewMetacomp_G2_LP2B1_Geometry_20261126.zip': '5a5a4179c987d04dcf14cf3d2552b8f9f1d9c370c370b0a6bd6c930748bbbd42',
      'NewMetacomp_G2_LP2B1EQ_Readiness_20261126.zip': '2187ec2cbb36fb7d1e8fb311ef41fa918e9822a6277f3a6d98dbcf97e6867c24',
      'NewMetacomp_G2_LP2B1EQ_Campaign_20261127.zip': '1d739f80fe77597e3749de7e939abf8f572bc48f27bb703c28d02f94634d6e8a',
      'NewMetacomp_G2_LP2B1S10_Readiness_20261127.zip': 'c21ead0996f6e29d83c1b2b0c14ce530ce1c5dff727d487125a49fad7cb42e37',
      e['archiveName']: e['archiveSHA256']}
cp = {}
for nm, h in AR.items():
    cp[nm] = {t: (fsha(os.path.join(d, nm)) if os.path.isfile(os.path.join(d, nm)) else None) for t, d in (('local', BK), ('offDevice', OFF))}
c['archivesBothCopies'] = all(all(v == AR[nm] for v in cp[nm].values()) for nm in AR); detail['archiveCopies'] = cp
c['noGoNoRootsNoSummary'] = not any(os.path.exists(P(x)) for x in (au['goPath'], au['runRoot'], au['receiptRoot'], au['summaryPath'], 'outputs/g2_lp2b1_s11_v1', 'outputs/g2_lp2b1_s11_receipts'))
c['policyNotAuthorized'] = pol['status'] == 'PROPOSED_NOT_AUTHORIZED' and au['goPresent'] is False
res = {'schema': 'NewMetacomp.G2.LP2B1S11.Hashcheck.v1', 'policySHA256': ps, 'checks': c, 'detail': detail, 'pass': all(c.values()), 'failed': [k for k, v in c.items() if not v]}
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('hashcheck', sum(c.values()), '/', len(c), 'PASS' if res['pass'] else 'FAIL', res['failed'])
