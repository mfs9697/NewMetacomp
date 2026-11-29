"""Read-only protected-record check for LP2-B2.1 (zero writes under the clone). Backup locations are arguments.
1. The accepted LP2-B1-S11 checker scripts/g2/lp2b1s11/lp2b1s11_protected.py is run UNCHANGED (subprocess) against its committed final
   output (bfcf31f). Its readiness-only predicate "S11 roots absent" is obsolete after the accepted campaign; it is adjudicated exactly as
   the accepted post-campaign adjudication of PR #84 (every subcheck, union 945 manifest fdeb3831..., exact absence pattern), never
   satisfied by moving records.
2. The 945 union rebuilt here with the accepted rules (918 rules of the S11 checker, 16 LP2-B1-S10 campaign outputs, LP2-B1-S11 policy
   pins): count and digest equal to the checker output.
3. The 16 LP2-B1-S11 campaign outputs against the committed campaign archive record AND the member bytes inside both archive copies
   (69ea84ca..., 167 members); disjoint from the 945.
4. The supplementary S11 closure archive (245a48e7..., both copies, every member against its record) and its 13 committed documents.
5. Optional: every file pinned by the LP2-B2.1 preregistration (--prereg), re-hashed and equal to its pin.
6. Unique union = 945 + 16 + supplement documents + B2 pins (explicit set union; count and manifest digest).
7. LP2-B2.1 roots (outputs/g2_lp2b2*) are disjoint from the union; no GO file of any campaign exists.
8. Off-device root is a removable drive (type 2). Optional previous-run comparison (identical union manifest, --previous).
usage: python -I lp2b2_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> [--prereg PATH] [--previous prev.json]"""
import ctypes, hashlib, json, os, re, subprocess, sys, zipfile
R, out, BK, OFF = sys.argv[1:5]; rest = sys.argv[5:]
prereg = None; prev = None
while rest:
    if rest[0] == '--prereg':
        prereg = rest[1]; rest = rest[2:]
    elif rest[0] == '--previous':
        prev = rest[1]; rest = rest[2:]
    else:
        raise SystemExit('bad argument ' + rest[0])
U945 = 'fdeb3831d07191f9dff837bad932ec85633e10951b38269070c6d601a63e0541'
S11ZIP = ('NewMetacomp_G2_LP2B1S11_Campaign_20261129.zip', '69ea84ca4f0a0ad739938be885afce939aa172f987ec22d7034f0eee6569b07f', 167)
SUPZIP = ('NewMetacomp_G2_LP2B1S11_ClosureSupplement_20261129.zip', '245a48e7291b22e373f984e5e01ac8ca7c8108cc849866b1a4bda167a19af698', 16)
S10ZIP = ('NewMetacomp_G2_LP2B1S10_Campaign_20261128.zip', '78a17e5bce134ac14ea5babb1facb3c08ee424da3221bb78c1b081472ceae966', 188)
RDZIP = ('NewMetacomp_G2_LP2B1S11_Readiness_20261129.zip', 'e0a9e7158bde63a7fe7cf9fdf48a383acb015e602a5f936aa2e94d23d3305f1a', 80)
EV = 'docs/research/G2_LP2B1S11_evidence/campaign/post/'


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


J = lambda p: json.load(open(os.path.join(R, *p.split('/')), encoding='utf-8'))
dig = lambda d: hashlib.sha256('\n'.join(f'{k} {v}' for k, v in sorted(d.items())).encode()).hexdigest()
cur = lambda k: fsha(os.path.join(R, *k.split('/'))) if os.path.isfile(os.path.join(R, *k.split('/'))) else None


def tree(root):
    o = {}
    for d, _, fs in os.walk(os.path.join(R, *root.split('/'))):
        for n in fs:
            p = os.path.join(d, n); o[os.path.relpath(p, R).replace('\\', '/')] = fsha(p)
    return o


def pinsOf(pol):
    pins = {}

    def walk(x):
        if isinstance(x, dict):
            if set(x.keys()) >= {'path', 'sha256'} and isinstance(x.get('path'), str) and isinstance(x.get('sha256'), str):
                pins[x['path']] = x['sha256'].lower()
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(pol); return pins


def zipCheck(z, sha, rec, nmem, outputs):
    e = {'present': os.path.isfile(z)}
    if not e['present']:
        e['pass'] = False; return e
    e['sha256'] = fsha(z); e['shaOK'] = e['sha256'] == sha
    with zipfile.ZipFile(z) as Z:
        mem = {i.filename: hashlib.sha256(Z.read(i)).hexdigest() for i in Z.infolist() if not i.is_dir()}
    e['members'] = len(mem); e['memberBytesEqualRecord'] = rec is None or all(mem.get(k) == v for k, v in rec.items())
    e['outputsEqualMemberBytes'] = all(mem.get(k) == v for k, v in outputs.items())
    e['pass'] = e['shaOK'] and (nmem is None or e['members'] == nmem) and e['memberBytesEqualRecord'] and e['outputsEqualMemberBytes']
    return e


# ---- 1 unchanged LP2-B1-S11 checker + adjudication (as the accepted PR #84 post-campaign adjudication)
tmp = out + '.lp2b1s11_part.json'; assert not os.path.exists(tmp), tmp
pr = subprocess.run([sys.executable, '-I', os.path.join(R, 'scripts', 'g2', 'lp2b1s11', 'lp2b1s11_protected.py'), R, tmp, BK, OFF,
                     '--archive', RDZIP[0], RDZIP[1], str(RDZIP[2]), '--previous', os.path.join(R, *(EV + 'LP2B1S11_PROTECTED_FINAL_bfcf31f.json').split('/'))],
                    capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
expAbsent = {'outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1': False, 'outputs/g2_lp2b1_s11_receipts/G2-LP2B1-S11-001': False,
             'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json': True, 'outputs/LP2B1S11_CAMPAIGN.json': False,
             'outputs/g2_lp2b1_s11_v1': False, 'outputs/g2_lp2b1_s11_receipts': False}
okA = lambda d: all(v['pass'] if isinstance(v, dict) and 'pass' in v else bool(v) for v in d.values())
s11Sub = {'lp2b1s10Subchecks': all(E['lp2b1s10Subchecks'].values()),
          'union918': E['union918Files'] == 918 and E['union918ManifestSHA256'].startswith('e1ed9be0') and E['union918RebuiltEqualsChecker'],
          's10CampaignOutputs16': E['s10CampaignOutputs'] == 16 and E['s10CampaignOutputsEqualRecord'] and not E['s10CampaignOutputsChanged'] and E['s10CampaignOutputsDisjointFrom918'],
          's10CampaignArchives': okA(E['s10CampaignArchiveCopies']), 'wp1Outputs7': E['wp1Outputs'] == 7 and E['wp1OutputsEqualPolicyPins'] and not E['wp1OutputsChanged'],
          's11Pins': E['s11PolicyPinnedFiles'] == 36 and E['s11PolicyPinnedUnchanged'] and not E['s11PolicyPinnedChanged'] and E['s11PinsNewToUnion'] == 11 and len(E['s11PinsNew']) == 11,
          'union945Unchanged': E['unionFiles'] == 945 and E['unionManifestSHA256'] == U945 and E.get('unchangedSincePrevious') is True,
          'noOverlap': not E['overlapWithProtected'], 'readinessArchiveCopies': okA(E['readinessArchiveCopies']),
          'removable': E['offDeviceRemovable'] and E['backupLocal'], 'absencePatternPostCampaign': E['s11RootsAndGoAbsent'] == expAbsent}
# ---- 2 rebuild the 945 union with the accepted rules
K832 = J('docs/research/G2_LP2B1_evidence/closure/LP2B1_KNOWN_PROTECTED_MANIFEST.json')['hashes']
eqp = pinsOf(J('matlab/g2/lp2b1eq/G2_LP2B1EQ_POLICY_v1.json'))
u891 = {**K832, **tree('outputs/g2_lp2b1_geometry_v1'), **{k: v for k, v in ((k, cur(k)) for k in eqp) if v}}
cur23 = {**tree('outputs/g2_lp2b1_eq_v1'), **tree('outputs/g2_lp2b1_eq_receipts'), 'outputs/LP2B1EQ_CAMPAIGN.json': cur('outputs/LP2B1EQ_CAMPAIGN.json')}
s10p = pinsOf(J('matlab/g2/lp2b1s10/G2_LP2B1S10_POLICY_v1.json'))
u918 = {**u891, **cur23, **{k: v for k, v in ((k, cur(k)) for k in s10p) if v}}
s10out = {**tree('outputs/g2_lp2b1_s10_v1'), **tree('outputs/g2_lp2b1_s10_receipts'), 'outputs/LP2B1S10_CAMPAIGN.json': cur('outputs/LP2B1S10_CAMPAIGN.json')}
s11p = pinsOf(J('matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json'))
u945 = dict(sorted({**u918, **s10out, **{k: v for k, v in ((k, cur(k)) for k in s11p) if v}}.items()))
rebuilt945 = len(u945) == 945 and dig(u945) == U945 == E['unionManifestSHA256']
# ---- 3 the 16 LP2-B1-S11 campaign outputs
AR = J(EV + 'LP2B1S11_CAMPAIGN_ARCHIVE_RECORD.json')
rec16 = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
cur16 = {**tree('outputs/g2_lp2b1_s11_v1'), **tree('outputs/g2_lp2b1_s11_receipts'), 'outputs/LP2B1S11_CAMPAIGN.json': cur('outputs/LP2B1S11_CAMPAIGN.json')}
z16 = {t: zipCheck(os.path.join(d, S11ZIP[0]), S11ZIP[1], AR['memberSHA256'], S11ZIP[2], cur16) for t, d in (('local', BK), ('offDevice', OFF))}
ok16 = len(cur16) == 16 and cur16 == rec16 and AR['sha256'] == S11ZIP[1]
disj16 = not (set(cur16) & set(u945))
# ---- 4 supplementary closure archive and its committed documents
SR = J('docs/research/G2_LP2B2_1_evidence/wp0/LP2B1S11_CLOSURE_SUPPLEMENT_ARCHIVE_RECORD.json')
supDocs = {k: v for k, v in SR['memberSHA256'].items() if not k.startswith('logs/')}
curSup = {k: cur(k) for k in supDocs}
zSup = {t: zipCheck(os.path.join(d, SUPZIP[0]), SUPZIP[1], SR['memberSHA256'], SUPZIP[2], {}) for t, d in (('local', BK), ('offDevice', OFF))}
okSup = SR['sha256'] == SUPZIP[1] and len(supDocs) == 13 and curSup == supDocs
# ---- 5 B2 preregistration pins
b2p = pinsOf(json.load(open(prereg, encoding='utf-8'))) if prereg else {}
curB = {k: cur(k) for k in b2p}; okB = curB == b2p
# ---- 6 union
base = {**u945, **cur16, **curSup}
union = dict(sorted({**base, **{k: v for k, v in curB.items() if v}}.items()))
newB2 = sorted(k for k in b2p if k not in base)
# ---- 7 roots and GO files, 8 drive
b2roots = sorted(d for d in os.listdir(os.path.join(R, 'outputs')) if d.startswith('g2_lp2b2'))
overlap = sorted(k for k in base if any(k.startswith('outputs/' + d + '/') for d in b2roots))   # previously protected files only (attempt 1 also counted the B2 pins under the B2 root)
gos = sorted(os.path.relpath(os.path.join(d, n), R).replace('\\', '/') for d, _, fs in os.walk(os.path.join(R, 'matlab')) for n in fs
             if re.fullmatch(r'G2_[A-Z0-9_]+_GO\.json', n))   # campaign activation files (attempt 1 also matched evidence/.../pin_go.json)
dt = ctypes.windll.kernel32.GetDriveTypeW(os.path.splitdrive(os.path.abspath(OFF))[0] + '\\') if os.name == 'nt' else -1
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.v1', 'lp2b1s11CheckerExit': pr.returncode, 'lp2b1s11CheckerStdout': pr.stdout.strip(),
       'lp2b1s11Subchecks': s11Sub, 'lp2b1s11OverallFlagReadinessOnly': E['pass'], 'lp2b1s11Absence': E['s11RootsAndGoAbsent'],
       'union945Files': len(u945), 'union945ManifestSHA256': dig(u945), 'union945RebuiltEqualsChecker': rebuilt945,
       's11CampaignOutputs': len(cur16), 's11CampaignOutputsEqualRecord': ok16,
       's11CampaignOutputsChanged': sorted(k for k in set(cur16) | set(rec16) if cur16.get(k) != rec16.get(k)),
       's11CampaignOutputsDisjointFrom945': disj16, 's11CampaignArchiveCopies': z16,
       'supplementDocuments': len(curSup), 'supplementDocumentsEqualRecord': okSup, 'supplementArchiveCopies': zSup,
       'supplementDocumentsNewToUnion': len(set(curSup) - set(u945) - set(cur16)),
       'b2PinnedFiles': len(b2p), 'b2PinnedUnchanged': okB, 'b2PinnedChanged': sorted(k for k in b2p if curB[k] != b2p[k]),
       'b2PinsNewToUnion': len(newB2), 'b2PinsNew': newB2,
       'unionFiles': len(union), 'unionManifestSHA256': dig(union),
       'unionFormula': 'set union of the accepted 945, the 16 LP2-B1-S11 campaign outputs, the 13 supplementary closure documents and the LP2-B2.1 preregistration pins',
       'b2Roots': b2roots, 'overlapWithProtected': overlap, 'goFiles': gos,
       'backupLocal': os.path.isdir(BK), 'offDeviceDriveType': dt, 'offDeviceRemovable': dt == 2}
res['pass'] = (all(s11Sub.values()) and rebuilt945 and ok16 and disj16 and all(e['pass'] for e in z16.values()) and okSup
               and all(e['pass'] for e in zSup.values()) and okB and not overlap and not gos and res['offDeviceRemovable']
               and len(union) == len(base) + len(newB2))
if prev:
    Pp = json.load(open(prev, encoding='utf-8'))
    res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['previousUnionFiles'] = Pp['unionFiles']
    res['unionContainsPrevious'] = Pp['unionFiles'] <= res['unionFiles']
    res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('945', s11Sub['union945Unchanged'] and rebuilt945, '| s11 subchecks', all(s11Sub.values()), '| s11 16', ok16, {k: v['pass'] for k, v in z16.items()},
      '| supplement', okSup, {k: v['pass'] for k, v in zSup.items()}, '| b2 pins', len(b2p), okB, 'new', len(newB2),
      '| union', len(union), res['unionManifestSHA256'][:12], '| b2 roots', b2roots, 'overlap', len(overlap), '| GO', gos,
      '| removable', res['offDeviceRemovable'], 'PASS' if res['pass'] else 'FAIL')
