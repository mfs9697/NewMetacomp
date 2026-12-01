"""Read-only protected-record check for LP2-B2.1-WP2-R1 (v2b). Backup locations are arguments; zero writes under the clone.
1. The v2 checker scripts/g2/lp2b2v2/lp2b2v2_protected.py is run UNCHANGED: it must PASS with the union 1053 (d6a32dc8...); its file list
   is rebuilt by executing its committed union sections verbatim (as it does for the v1 checker).
2. WP2 HOLD outputs (outputs/g2_lp2b2_1_v2/pilot_preflight_v1, pilot_v1) equal the members of the HOLD archive record and the bytes in both
   copies of NewMetacomp_G2_LP2B2_1_V2Pilot_HOLD_20261129.zip (6dc23833..., 45 members); the H attempt folder pilot_v1/H exists and is EMPTY
   (one-attempt guard preserved).
3. The committed WP2 evidence (docs/research/G2_LP2B2_1_evidence/v2pilot/** and docs/research/G2_LP2B2_1_V2_PILOT_HOLD_UA.md) equals its blobs at
   the HOLD commit 2ae9598.
4. Optional: every file pinned by the v2b readiness record (--readiness) re-hashed and equal to its pin.
5. Unique union = 1053 + WP2 HOLD outputs + WP2 evidence + v2b pins; v2b roots contain no previously protected file; no GO; removable D:.
usage: python -I lp2b2v2b_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> [--readiness PATH] [--previous prev.json]"""
import ctypes, hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF = sys.argv[1:5]; rest = sys.argv[5:]; RDY = None; prev = None
while rest:
    if rest[0] == '--readiness':
        RDY = rest[1]; rest = rest[2:]
    elif rest[0] == '--previous':
        prev = rest[1]; rest = rest[2:]
    else:
        raise SystemExit('bad argument ' + rest[0])
U1053 = 'd6a32dc81444140e07daca86803048cc557d90268a43e2fad8af54c6f0f07097'; HOLDC = '2ae95984a31f34ffada66b17ec535d538aee8eff'
HZIP = ('NewMetacomp_G2_LP2B2_1_V2Pilot_HOLD_20261129.zip', '6dc2383300c30881f1d169479337bbe5126fc1437a647bbac62742be7f0cb6ca', 45)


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


# ---- 1 unchanged v2 checker + its 1053 file list
tmp = out + '.v2_part.json'; assert not os.path.exists(tmp), tmp
pr = subprocess.run([sys.executable, '-I', os.path.join(R, 'scripts', 'g2', 'lp2b2v2', 'lp2b2v2_protected.py'), R, tmp, BK, OFF], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
v2ok = E['pass'] and E['unionFiles'] == 1053 and E['unionManifestSHA256'] == U1053
src = open(os.path.join(R, 'scripts', 'g2', 'lp2b2v2', 'lp2b2v2_protected.py'), encoding='utf-8').read()
body = src[src.index("U1001 ="):src.index("# ---- 1 unchanged v1 checker")] + src[src.index("# ---- 2 v1 outputs"):src.index("v2roots =")]
ns = {'R': R, 'BK': BK, 'OFF': OFF, 'E': None}
# the executed v2 sections rebuild the 1001 through the v1 rules, which reference the v1 checker output E: supply it from an unchanged v1 run
pr1 = subprocess.run([sys.executable, '-I', os.path.join(R, 'scripts', 'g2', 'lp2b2', 'lp2b2_protected.py'), R, tmp + '.v1.json', BK, OFF,
                      '--prereg', os.path.join(R, 'matlab', 'g2', 'lp2b2', 'G2_LP2B2_1_PREREG_v1.json')], capture_output=True, text=True)
ns['E'] = json.load(open(tmp + '.v1.json', encoding='utf-8')); os.remove(tmp + '.v1.json')
exec(compile('import ctypes, hashlib, json, os, re, subprocess, sys, zipfile\n' + body, 'lp2b2v2_protected_rebuild', 'exec'), ns)
u1053 = ns['union']; rebuilt = len(u1053) == 1053 and dig(u1053) == U1053
# ---- 2 WP2 HOLD outputs vs the HOLD archive record, both copies; empty H guard folder
AR = J('docs/research/G2_LP2B2_1_evidence/v2pilot/PILOT_HOLD_ARCHIVE_RECORD.json')
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
curOut = {**tree('outputs/g2_lp2b2_1_v2/pilot_preflight_v1'), **tree('outputs/g2_lp2b2_1_v2/pilot_v1')}
zc = {}
for t_, d in (('local', BK), ('offDevice', OFF)):
    z = os.path.join(d, HZIP[0]); e = {'present': os.path.isfile(z)}
    if e['present']:
        e['sha256'] = fsha(z)
        with zipfile.ZipFile(z) as Z:
            mem = {i.filename: hashlib.sha256(Z.read(i)).hexdigest() for i in Z.infolist() if not i.is_dir()}
        e['members'] = len(mem); e['pass'] = e['sha256'] == HZIP[1] and e['members'] == HZIP[2] and all(mem.get(k) == v for k, v in AR['memberSHA256'].items())
    else:
        e['pass'] = False
    zc[t_] = e
okHold = AR['sha256'] == HZIP[1] and curOut == recOut and len(curOut) == len(recOut)
hDir = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'pilot_v1', 'H'); guard = os.path.isdir(hDir) and not os.listdir(hDir)
# ---- 3 committed WP2 evidence equal to its blobs at the HOLD commit
evRoots = ['docs/research/G2_LP2B2_1_evidence/v2pilot', 'docs/research/G2_LP2B2_1_V2_PILOT_HOLD_UA.md']
ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', HOLDC, '--'] + evRoots, capture_output=True, text=True).stdout.split()
ev = {}; evOK = True
for f in ls:
    blob = subprocess.run(['git', '-C', R, 'show', f'{HOLDC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(blob).hexdigest()
    ev[f] = h; evOK = evOK and cur(f) == h
# ---- 4 v2b readiness pins
pb = pinsOf(json.load(open(RDY, encoding='utf-8'))) if RDY else {}
cb = {k: cur(k) for k in pb}; okB = cb == pb
# ---- 5 union
base = {**u1053, **curOut, **ev}
union = dict(sorted({**base, **{k: v for k, v in cb.items() if v}}.items()))
roots = sorted(d for d in os.listdir(os.path.join(R, 'outputs', 'g2_lp2b2_1_v2')) if d.startswith('pilot_v2b') or d.startswith('recovery_v2b'))
overlap = sorted(k for k in u1053 if any(k.startswith('outputs/g2_lp2b2_1_v2/' + d + '/') for d in roots))
dt = ctypes.windll.kernel32.GetDriveTypeW(os.path.splitdrive(os.path.abspath(OFF))[0] + '\\') if os.name == 'nt' else -1
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.v2b', 'v2CheckerStdout': pr.stdout.strip(), 'v2CheckerPassUnion1053': v2ok, 'union1053Rebuilt': rebuilt,
       'holdOutputs': len(curOut), 'holdOutputsEqualArchiveRecord': okHold, 'holdArchiveCopies': zc, 'hAttemptGuardFolderPresentAndEmpty': guard,
       'wp2EvidenceFiles': len(ev), 'wp2EvidenceEqualHoldCommit': evOK, 'v2bPinnedFiles': len(pb), 'v2bPinnedUnchanged': okB,
       'v2bPinnedChanged': sorted(k for k in pb if cb[k] != pb[k]), 'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'newToUnion': len(set(union) - set(u1053)),
       'unionFormula': 'set union of the 1053, the WP2 HOLD outputs, the committed WP2 evidence and the v2b readiness pins', 'v2bRoots': roots,
       'overlapOfV2bRootsWithPreviouslyProtected': overlap, 'goFiles': E['goFiles'], 'offDeviceRemovable': dt == 2, 'backupLocal': os.path.isdir(BK)}
res['pass'] = v2ok and rebuilt and okHold and all(e['pass'] for e in zc.values()) and guard and evOK and okB and not overlap and not E['goFiles'] and res['offDeviceRemovable']
if prev:
    Pp = json.load(open(prev, encoding='utf-8')); res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('v2 checker', v2ok, '| 1053 rebuilt', rebuilt, '| HOLD outputs', len(curOut), okHold, {k: v['pass'] for k, v in zc.items()}, '| H guard', guard,
      '| WP2 evidence', len(ev), evOK, '| v2b pins', len(pb), okB, '| union', len(union), res['unionManifestSHA256'][:12], '| overlap', len(overlap),
      '| GO', E['goFiles'], '| removable', res['offDeviceRemovable'], 'PASS' if res['pass'] else 'FAIL')
