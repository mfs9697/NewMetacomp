"""Read-only protected-record check for LP2-B2.1-WP2-R2 (renewed pilot). Backup locations are arguments; zero writes under the clone.
1 the v2b checker scripts/g2/lp2b2v2b/lp2b2v2b_protected.py runs UNCHANGED with the v2b readiness: PASS with union 1127 (2c039bb3...)
2 the R2 outputs (outputs/g2_lp2b2_1_v2/pilot_v2b, pilot_v2b_preflight) equal the output members of the R2 HOLD archive record and both copies
  of the archive; pilot_v2b holds only H, H_driver, H_export (no later candidate)
3 the committed R2 evidence (docs/research/G2_LP2B2_1_evidence/r2/**) equals its blobs at the given evidence commit
4 union = 1127 + R2 outputs + R2 evidence; no GO; removable off-device drive
usage: python -I lp2b2v2b_r2_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> <evidenceCommit> [--previous prev.json]"""
import ctypes, hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF, EC = sys.argv[1:6]; prev = sys.argv[7] if len(sys.argv) > 7 and sys.argv[6] == '--previous' else None
U1127 = '2c039bb3a33c'; ZN = 'NewMetacomp_G2_LP2B2_1_V2B_Pilot_HOLD_20261129.zip'


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


dig = lambda d: hashlib.sha256('\n'.join(f'{k} {v}' for k, v in sorted(d.items())).encode()).hexdigest()
def tree(root):
    o = {}
    for d, _, fs in os.walk(os.path.join(R, *root.split('/'))):
        for n in fs:
            p = os.path.join(d, n); o[os.path.relpath(p, R).replace('\\', '/')] = fsha(p)
    return o
# 1 unchanged v2b checker
tmp = out + '.v2b_part.json'; assert not os.path.exists(tmp)
pr = subprocess.run([sys.executable, '-I', os.path.join(R, 'scripts', 'g2', 'lp2b2v2b', 'lp2b2v2b_protected.py'), R, tmp, BK, OFF, '--readiness',
                     os.path.join(R, 'matlab', 'g2', 'lp2b2v2b', 'G2_LP2B2_1_V2B_READINESS.json')], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
v2bok = E['pass'] and E['unionFiles'] == 1127 and E['unionManifestSHA256'].startswith(U1127)
# rebuild the 1127 file list: the v2b checker's union is not exported, so its formula is recomputed from its own inputs
# (the v2 checker's 1053 + HOLD outputs + WP2 evidence + v2b pins) by importing its run through a namespace exec of its body
src = open(os.path.join(R, 'scripts', 'g2', 'lp2b2v2b', 'lp2b2v2b_protected.py'), encoding='utf-8').read()
ns = {'__name__': 'r2', 'sys': sys}
argv0 = sys.argv; sys.argv = ['x', R, out + '.v2b_rebuild.json', BK, OFF, '--readiness', os.path.join(R, 'matlab', 'g2', 'lp2b2v2b', 'G2_LP2B2_1_V2B_READINESS.json')]
try:
    exec(compile(src, 'lp2b2v2b_protected_rebuild', 'exec'), ns)
finally:
    sys.argv = argv0
os.remove(out + '.v2b_rebuild.json'); u1127 = ns['union']; rebuilt = len(u1127) == 1127 and dig(u1127).startswith(U1127)
# 2 R2 outputs vs the archive record and both copies
AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r2', 'post', 'PILOT_HOLD_ARCHIVE_RECORD.json'), encoding='utf-8'))
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
curOut = {**tree('outputs/g2_lp2b2_1_v2/pilot_v2b'), **tree('outputs/g2_lp2b2_1_v2/pilot_v2b_preflight')}
zc = {}
for t_, d in (('local', BK), ('offDevice', OFF)):
    z = os.path.join(d, ZN); e = {'present': os.path.isfile(z)}
    if e['present']:
        e['sha256'] = fsha(z)
        with zipfile.ZipFile(z) as Z:
            mem = {i.filename: hashlib.sha256(Z.read(i)).hexdigest() for i in Z.infolist() if not i.is_dir()}
        e['pass'] = e['sha256'] == AR['sha256'] and all(mem.get(k) == v for k, v in AR['memberSHA256'].items())
    else:
        e['pass'] = False
    zc[t_] = e
okOut = curOut == recOut
pv = sorted(os.listdir(os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'pilot_v2b'))); onlyH = pv == ['H', 'H_driver', 'H_export']
# 3 committed R2 evidence vs blobs at the evidence commit
ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--', 'docs/research/G2_LP2B2_1_evidence/r2'], capture_output=True, text=True).stdout.split()
ev = {}; evOK = bool(ls)
for f in ls:
    b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
    p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
union = dict(sorted({**u1127, **curOut, **ev}.items()))
dt = ctypes.windll.kernel32.GetDriveTypeW(os.path.splitdrive(os.path.abspath(OFF))[0] + '\\') if os.name == 'nt' else -1
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r2', 'v2bCheckerStdout': pr.stdout.strip(), 'v2bCheckerPassUnion1127': v2bok, 'union1127Rebuilt': rebuilt,
       'r2Outputs': len(curOut), 'r2OutputsEqualArchiveRecord': okOut, 'archiveCopies': zc, 'pilotV2bContents': pv, 'onlyHAttempted': onlyH,
       'r2EvidenceCommit': EC, 'r2EvidenceFiles': len(ev), 'r2EvidenceEqualCommit': evOK, 'unionFiles': len(union), 'unionManifestSHA256': dig(union),
       'unionFormula': '1127 (v2b) + R2 outputs (pilot_v2b, pilot_v2b_preflight) + committed R2 evidence', 'goFiles': E['goFiles'], 'offDeviceRemovable': dt == 2}
res['pass'] = v2bok and rebuilt and okOut and all(e['pass'] for e in zc.values()) and onlyH and evOK and not E['goFiles'] and res['offDeviceRemovable']
if prev:
    Pp = json.load(open(prev, encoding='utf-8')); res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('v2b checker', v2bok, '| 1127 rebuilt', rebuilt, '| R2 outputs', len(curOut), okOut, {k: v['pass'] for k, v in zc.items()}, '| only H', onlyH,
      '| R2 evidence', len(ev), evOK, '| union', len(union), res['unionManifestSHA256'][:12], '| GO', E['goFiles'], '| removable', res['offDeviceRemovable'], 'PASS' if res['pass'] else 'FAIL')
