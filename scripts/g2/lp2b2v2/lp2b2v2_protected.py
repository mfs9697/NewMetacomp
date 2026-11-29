"""Read-only protected-record check for LP2-B2.1-A1 (v2). Backup locations are arguments; zero writes under the clone.
1. The v1 checker scripts/g2/lp2b2/lp2b2_protected.py is run UNCHANGED with the v1 preregistration pins and its committed final output as
   previous: it must PASS with the union 1001 (manifest 6833452e...) unchanged.
2. The 42 v1 outputs (outputs/g2_lp2b2_1_v1) equal the members of the v1 design archive record and the bytes in both copies of
   NewMetacomp_G2_LP2B2_1_Design_20261129.zip (c3e71e87..., 94 members).
3. Every file pinned by preregistration v2 and its amendment v2a re-hashed and equal to its pin.
4. Unique union = 1001 + v1 outputs + v2/v2a pins (explicit set union; count and manifest digest); the v2 root (outputs/g2_lp2b2_1_v2)
   contains no previously protected file (its own pins excepted); no GO file; removable off-device drive.
usage: python -I lp2b2v2_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> [--previous prev.json]"""
import ctypes, hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF = sys.argv[1:5]; prev = sys.argv[6] if len(sys.argv) > 6 and sys.argv[5] == '--previous' else None
U1001 = '6833452ecc88c29b924ba1c3aa9cee86b6b5cb714e67d7da149d08a30ae0cdae'
V1ZIP = ('NewMetacomp_G2_LP2B2_1_Design_20261129.zip', 'c3e71e87b4be38de12ee506b4f1ca002fc453b39b419c4737c5ee5f2ca712080', 94)
EV1 = 'docs/research/G2_LP2B2_1_evidence/post/'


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


# ---- 1 unchanged v1 checker
tmp = out + '.v1_part.json'; assert not os.path.exists(tmp), tmp
pr = subprocess.run([sys.executable, '-I', os.path.join(R, 'scripts', 'g2', 'lp2b2', 'lp2b2_protected.py'), R, tmp, BK, OFF,
                     '--prereg', os.path.join(R, 'matlab', 'g2', 'lp2b2', 'G2_LP2B2_1_PREREG_v1.json'), '--previous', os.path.join(R, *(EV1 + 'LP2B2_PROTECTED_FINAL.json').split('/'))],
                    capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
v1ok = E['pass'] and E['unionFiles'] == 1001 and E['unionManifestSHA256'] == U1001 and E.get('unchangedSincePrevious') is True
# ---- 2 v1 outputs vs the v1 archive record and both copies
AR = J(EV1 + 'LP2B2_1_ARCHIVE_RECORD.json')
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
curOut = tree('outputs/g2_lp2b2_1_v1')
zc = {}
for t, d in (('local', BK), ('offDevice', OFF)):
    z = os.path.join(d, V1ZIP[0]); e = {'present': os.path.isfile(z)}
    if e['present']:
        e['sha256'] = fsha(z)
        with zipfile.ZipFile(z) as Z:
            mem = {i.filename: hashlib.sha256(Z.read(i)).hexdigest() for i in Z.infolist() if not i.is_dir()}
        e['members'] = len(mem); e['outputsEqualMemberBytes'] = all(mem.get(k) == v for k, v in curOut.items())
        e['pass'] = e['sha256'] == V1ZIP[1] and e['members'] == V1ZIP[2] and e['outputsEqualMemberBytes'] and all(mem.get(k) == v for k, v in AR['memberSHA256'].items())
    else:
        e['pass'] = False
    zc[t] = e
okOut = AR['sha256'] == V1ZIP[1] and len(curOut) == 42 and curOut == recOut
# ---- 3 v2 / v2a pins
p2 = {**pinsOf(J('matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2.json')), **pinsOf(J('matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2a.json'))}
c2 = {k: cur(k) for k in p2}; ok2 = c2 == p2
# ---- 4 union: the 1001 file list is rebuilt by executing, verbatim, the committed sections 2-6 of the v1 checker (constants and helpers
#      included); its digest must equal the v1 checker output above
v1src = open(os.path.join(R, 'scripts', 'g2', 'lp2b2', 'lp2b2_protected.py'), encoding='utf-8').read()
cut = v1src.index('# ---- 2 rebuild the 945 union'); end = v1src.index('# ---- 7 roots and GO files')
ns = {'R': R, 'BK': BK, 'OFF': OFF, 'prereg': os.path.join(R, 'matlab', 'g2', 'lp2b2', 'G2_LP2B2_1_PREREG_v1.json'), 'E': E}
head = v1src[v1src.index('U945 ='):v1src.index('# ---- 1 unchanged LP2-B1-S11 checker')]
exec(compile('import ctypes, hashlib, json, os, re, subprocess, sys, zipfile\n' + head + v1src[cut:end], 'lp2b2_protected_rebuild', 'exec'), ns)
u1001 = ns['union']; rebuilt = len(u1001) == 1001 and dig(u1001) == U1001
union = dict(sorted({**u1001, **curOut, **{k: v for k, v in c2.items() if v}}.items()))
new = sorted(set(union) - set(u1001))
v2roots = sorted(d for d in os.listdir(os.path.join(R, 'outputs')) if d.startswith('g2_lp2b2_1_v2'))
overlap = sorted(k for k in u1001 if any(k.startswith('outputs/' + d + '/') for d in v2roots))
gos = E['goFiles']
dt = ctypes.windll.kernel32.GetDriveTypeW(os.path.splitdrive(os.path.abspath(OFF))[0] + '\\') if os.name == 'nt' else -1
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.v2', 'v1CheckerExit': pr.returncode, 'v1CheckerStdout': pr.stdout.strip(), 'v1CheckerPassUnion1001Unchanged': v1ok,
       'union1001RebuiltFromV1Rules': rebuilt, 'v1Outputs': len(curOut), 'v1OutputsEqualArchiveRecord': okOut, 'v1ArchiveCopies': zc,
       'v2PinnedFiles': len(p2), 'v2PinnedUnchanged': ok2, 'v2PinnedChanged': sorted(k for k in p2 if c2[k] != p2[k]),
       'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'newToUnion': len(new), 'newFiles': new,
       'unionFormula': 'set union of the 1001 (v1 final), the 42 v1 outputs and the v2/v2a preregistration pins', 'v2Roots': v2roots,
       'overlapOfV2RootsWithPreviouslyProtected': overlap, 'goFiles': gos, 'offDeviceDriveType': dt, 'offDeviceRemovable': dt == 2, 'backupLocal': os.path.isdir(BK)}
res['pass'] = v1ok and rebuilt and okOut and all(e['pass'] for e in zc.values()) and ok2 and not overlap and not gos and res['offDeviceRemovable']
if prev:
    Pp = json.load(open(prev, encoding='utf-8')); res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('v1 checker', v1ok, '| 1001 rebuilt', rebuilt, '| v1 outputs', len(curOut), okOut, {k: v['pass'] for k, v in zc.items()}, '| v2 pins', len(p2), ok2,
      '| union', len(union), res['unionManifestSHA256'][:12], 'new', len(new), '| overlap', len(overlap), '| GO', gos, '| removable', res['offDeviceRemovable'], 'PASS' if res['pass'] else 'FAIL')
