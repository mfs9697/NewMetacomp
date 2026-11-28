"""Read-only protected-record check for LP2-B1-S11 readiness (zero writes under the clone). Backup locations are arguments.
1. The accepted LP2-B1-S10 checker scripts/g2/lp2b1s10/lp2b1s10_protected.py is run UNCHANGED (subprocess) against its committed final
   output (eef3f63). Its readiness-only predicate "S10 roots absent" is obsolete after the accepted campaign; it is NOT satisfied by moving
   records. Required instead (as the accepted LP2-B1-S10 final adjudication): every protection subcheck passes, the union is exactly the
   accepted 918 files with manifest e1ed9be0..., unchanged since eef3f63, and the absence pattern is exactly {run root and parent present,
   receipt root and parent present, summary present, GO absent}.
2. The 918 union rebuilt here with the accepted rules (known 832 manifest + 43 LP2-B1 outputs + LP2-B1-EQ policy pins + 23 LP2-B1-EQ
   campaign outputs + LP2-B1-S10 policy pins): count and digest equal the checker output.
3. The 16 LP2-B1-S10 campaign outputs against the committed campaign archive record AND the member bytes inside both archive copies
   (78a17e5b..., 188 members); disjoint from the 918.
4. The WP1 outputs (outputs/g2_lp2b1s11_geometry_v1): exactly the 7 files pinned by the S11 policy qualification, unchanged.
5. Every file pinned by the LP2-B1-S11 policy re-hashed and equal to its pin.
6. Unique union 918 + 16 + S11 pins (explicit set union; count and manifest digest).
7. LP2-B1-S11 run/receipt roots, summary and GO absent; readiness outputs outside every protected path.
8. Optional: both copies of the S11 readiness archive (name, SHA-256, member count); off-device root is a removable drive (type 2).
9. Optional previous-run comparison (before/after): identical union manifest.
usage: python -I lp2b1s11_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> [--archive NAME SHA MEMBERS] [--previous prev.json]"""
import ctypes, hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF = sys.argv[1:5]; rest = sys.argv[5:]
arch = None; prev = None
while rest:
    if rest[0] == '--archive':
        arch = (rest[1], rest[2], int(rest[3])); rest = rest[4:]
    elif rest[0] == '--previous':
        prev = rest[1]; rest = rest[2:]
    else:
        raise SystemExit('bad argument ' + rest[0])
S10ZIP = 'NewMetacomp_G2_LP2B1S10_Campaign_20261128.zip'; S10SHA = '78a17e5bce134ac14ea5babb1facb3c08ee424da3221bb78c1b081472ceae966'
U918 = 'e1ed9be06011cb3e430386ce193b36ea2e779afb8d89e8eee610c60ad94b2d39'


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


# ---- 1 unchanged LP2-B1-S10 checker + adjudication
tmp = out + '.lp2b1s10_part.json'; assert not os.path.exists(tmp), tmp
PREV10 = os.path.join(R, 'docs', 'research', 'G2_LP2B1S10_evidence', 'campaign', 'post', 'LP2B1S10_PROTECTED_FINAL_eef3f63.json')
pr = subprocess.run([sys.executable, '-I', os.path.join(R, 'scripts', 'g2', 'lp2b1s10', 'lp2b1s10_protected.py'), R, tmp, BK, OFF, PREV10], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
expAbsent = {'outputs/g2_lp2b1_s10_v1/run_lp2b1_s10_v1': False, 'outputs/g2_lp2b1_s10_receipts/G2-LP2B1-S10-001': False, 'matlab/g2/lp2b1s10/G2_LP2B1S10_GO.json': True,
             'outputs/LP2B1S10_CAMPAIGN.json': False, 'outputs/g2_lp2b1_s10_v1': False, 'outputs/g2_lp2b1_s10_receipts': False}
s10Sub = {'lp2b1eqSubchecks': all(E['lp2b1eqSubchecks'].values()), 'union891': E['union891Files'] == 891 and E['union891ManifestSHA256'].startswith('e351f5ac'),
          'eqCampaignOutputs23': E['eqCampaignOutputs'] == 23 and E['eqCampaignOutputsEqualRecord'] and not E['eqCampaignOutputsChanged'] and E['eqCampaignOutputsDisjointFrom891'],
          'eqArchives': all(v['pass'] for v in E['eqCampaignArchiveCopies'].values()) and all(v['pass'] for v in E['eqReadinessArchiveCopies'].values()),
          's10Pins': E['s10PolicyPinnedFiles'] == 60 and E['s10PolicyPinnedUnchanged'] and not E['s10PolicyPinnedChanged'],
          'union918Unchanged': E['unionFiles'] == 918 and E['unionManifestSHA256'] == U918 and E.get('unchangedSincePrevious') is True,
          'noOverlap': not E['overlapWithProtected'], 'removable': E['offDeviceRemovable'] and E['backupLocal'],
          'absencePatternPostCampaign': E['s10RootsAndGoAbsent'] == expAbsent}
# ---- 2 rebuild the 918 union with the accepted rules
K832 = J('docs/research/G2_LP2B1_evidence/closure/LP2B1_KNOWN_PROTECTED_MANIFEST.json')['hashes']
cur43 = tree('outputs/g2_lp2b1_geometry_v1')
eqp = pinsOf(J('matlab/g2/lp2b1eq/G2_LP2B1EQ_POLICY_v1.json'))
u891 = {**K832, **cur43, **{k: v for k, v in ((k, cur(k)) for k in eqp) if v}}
cur23 = {**tree('outputs/g2_lp2b1_eq_v1'), **tree('outputs/g2_lp2b1_eq_receipts'), 'outputs/LP2B1EQ_CAMPAIGN.json': cur('outputs/LP2B1EQ_CAMPAIGN.json')}
s10p = pinsOf(J('matlab/g2/lp2b1s10/G2_LP2B1S10_POLICY_v1.json'))
u918 = dict(sorted({**u891, **cur23, **{k: v for k, v in ((k, cur(k)) for k in s10p) if v}}.items()))
rebuilt918 = len(u918) == 918 and dig(u918) == U918 == E['unionManifestSHA256']
# ---- 3 the 16 S10 campaign outputs
AR = J('docs/research/G2_LP2B1S10_evidence/campaign/post/LP2B1S10_CAMPAIGN_ARCHIVE_RECORD.json')
rec16 = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
cur16 = {**tree('outputs/g2_lp2b1_s10_v1'), **tree('outputs/g2_lp2b1_s10_receipts'), 'outputs/LP2B1S10_CAMPAIGN.json': cur('outputs/LP2B1S10_CAMPAIGN.json')}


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


z16 = {t: zipCheck(os.path.join(d, S10ZIP), S10SHA, AR['memberSHA256'], 188, cur16) for t, d in (('local', BK), ('offDevice', OFF))}
ok16 = len(cur16) == 16 and cur16 == rec16 and AR['sha256'] == S10SHA
disj16 = not (set(cur16) & set(u918))
# ---- 4 WP1 outputs, 5 S11 pins
pol = J('matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json'); au = pol['authorization']; q = pol['qualification']
wp1 = tree('outputs/g2_lp2b1s11_geometry_v1')
wp1pins = {q[k]['path']: q[k]['sha256'] for k in ('arrays', 'attemptJson', 'repeatArrays', 'repeatJson', 'wp0Target', 'wp1Target', 'wp1Repeat')}
okWP1 = len(wp1) == 7 and wp1 == wp1pins
s11p = pinsOf(pol); curS = {k: cur(k) for k in s11p}; okS = curS == s11p
# ---- 6 union
union = dict(sorted({**u918, **cur16, **{k: v for k, v in curS.items() if v}}.items()))
newPins = sorted(k for k in s11p if k not in u918 and k not in cur16)
# ---- 7 roots, 8 readiness archive and drive type
absent = {p: not os.path.exists(os.path.join(R, *p.split('/'))) for p in (au['runRoot'], au['receiptRoot'], au['goPath'], au['summaryPath'], 'outputs/g2_lp2b1_s11_v1', 'outputs/g2_lp2b1_s11_receipts')}
newroots = [d for d in os.listdir(os.path.join(R, 'outputs')) if d.startswith('g2_lp2b1s11_readiness') or d.startswith('g2_lp2b1_s11')]
overlap = [k for k in union if any(k.startswith('outputs/' + d + '/') for d in newroots)]
za = None
if arch:
    za = {t: zipCheck(os.path.join(d, arch[0]), arch[1], None, arch[2], {}) for t, d in (('local', BK), ('offDevice', OFF))}
dt = ctypes.windll.kernel32.GetDriveTypeW(os.path.splitdrive(os.path.abspath(OFF))[0] + '\\') if os.name == 'nt' else -1
res = {'schema': 'NewMetacomp.G2.LP2B1S11.ProtectedCheck.v1', 'lp2b1s10CheckerExit': pr.returncode, 'lp2b1s10CheckerStdout': pr.stdout.strip(),
       'lp2b1s10Subchecks': s10Sub, 'lp2b1s10OverallFlagReadinessOnly': E['pass'], 'lp2b1s10Absence': E['s10RootsAndGoAbsent'],
       'union918Files': len(u918), 'union918ManifestSHA256': dig(u918), 'union918RebuiltEqualsChecker': rebuilt918,
       's10CampaignOutputs': len(cur16), 's10CampaignOutputsEqualRecord': ok16, 's10CampaignOutputsChanged': sorted(k for k in set(cur16) | set(rec16) if cur16.get(k) != rec16.get(k)),
       's10CampaignOutputsDisjointFrom918': disj16, 's10CampaignArchiveCopies': z16,
       'wp1Outputs': len(wp1), 'wp1OutputsEqualPolicyPins': okWP1, 'wp1OutputsChanged': sorted(k for k in set(wp1) | set(wp1pins) if wp1.get(k) != wp1pins.get(k)),
       's11PolicyPinnedFiles': len(s11p), 's11PolicyPinnedUnchanged': okS, 's11PolicyPinnedChanged': sorted(k for k in s11p if curS[k] != s11p[k]),
       's11PinsNewToUnion': len(newPins), 's11PinsNew': newPins,
       'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'unionFormula': 'set union of the accepted 918, the 16 LP2-B1-S10 campaign outputs and the LP2-B1-S11 policy pins',
       's11RootsAndGoAbsent': absent, 'readinessRoots': newroots, 'overlapWithProtected': overlap, 'readinessArchiveCopies': za,
       'backupLocal': os.path.isdir(BK), 'offDeviceDriveType': dt, 'offDeviceRemovable': dt == 2}
res['pass'] = (all(s10Sub.values()) and rebuilt918 and ok16 and disj16 and all(e['pass'] for e in z16.values()) and okWP1 and okS
               and all(absent.values()) and not overlap and res['offDeviceRemovable'] and len(union) == 918 + 16 + len(newPins)
               and (za is None or all(e['pass'] for e in za.values())))
if prev:
    Pp = json.load(open(prev, encoding='utf-8'))
    res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
    res['pass'] = res['pass'] and res['unchangedSincePrevious']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('918', s10Sub['union918Unchanged'] and rebuilt918, '| s10 subchecks', all(s10Sub.values()), '| 16', ok16, {k: v['pass'] for k, v in z16.items()}, '| wp1', okWP1,
      '| s11 pins', len(s11p), okS, 'new', len(newPins), '| union', len(union), res['unionManifestSHA256'][:12], '| absent', all(absent.values()),
      '| removable', res['offDeviceRemovable'], 'PASS' if res['pass'] else 'FAIL')
