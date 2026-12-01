"""Read-only protected-record check for LP2-B2.1-WP2-R3C. Use a SHORT output path (nested checkers append temporary suffixes).
1 the R3B checker scripts/g2/lp2b2v2c/lp2b2v2c_r3b_protected.py runs UNCHANGED (evidence commit f04b3ca): PASS with union 1446 (664a2d30...);
  its file list is rebuilt by executing it in a namespace with the same arguments
2 the R3C outputs (outputs/g2_lp2b2_1_v2/experiment_v2c, experiment_v2c_preflight) equal the output members of the R3C archive record and both
  copies; none previously protected; experiment_v2c holds exactly E0, E0_driver, E1, E1_driver, E2, E2_driver (one attempt per arm)
3 the committed R3C evidence (docs/research/G2_LP2B2_1_evidence/r3c/**, the memo, and the files under scripts/g2/lp2b2v2c NOT in the 1446)
  equals its blobs at the evidence commit
4 union = 1446 + R3C outputs + new R3C evidence; no GO; removable off-device drive
usage: python -I lp2b2v2c_r3c_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> <evidenceCommit> [--previous prev.json]"""
import hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF, EC = sys.argv[1:6]; prev = sys.argv[7] if len(sys.argv) > 7 and sys.argv[6] == '--previous' else None
R3BC = 'f04b3ca49cd7473c824ab2c5fef7826ac03b5eeb'; U1446 = '664a2d30083a'; ZN = 'NewMetacomp_G2_LP2B2_1_V2C_Experiment_20261129.zip'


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
r3b = os.path.join(R, 'scripts', 'g2', 'lp2b2v2c', 'lp2b2v2c_r3b_protected.py'); tmp = out + '.c'; assert not os.path.exists(tmp)
pr = subprocess.run([sys.executable, '-I', r3b, R, tmp, BK, OFF, R3BC], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
okB = E['pass'] and E['unionFiles'] == 1446 and E['unionManifestSHA256'].startswith(U1446)
ns = {'__name__': 'r3c'}; argv0 = sys.argv; sys.argv = ['x', R, out + '.d', BK, OFF, R3BC]
try:
    exec(compile(open(r3b, encoding='utf-8').read(), 'lp2b2v2c_r3b_protected_rebuild', 'exec'), ns)
finally:
    sys.argv = argv0
os.remove(out + '.d'); u = ns['union']; rebuilt = len(u) == 1446 and dig(u).startswith(U1446)
AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r3c', 'post', 'R3C_ARCHIVE_RECORD.json'), encoding='utf-8'))
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
curOut = {**tree('outputs/g2_lp2b2_1_v2/experiment_v2c'), **tree('outputs/g2_lp2b2_1_v2/experiment_v2c_preflight')}
arms = sorted(os.listdir(os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c'))); armsOK = arms == ['E0', 'E0_driver', 'E1', 'E1_driver', 'E2', 'E2_driver']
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
roots = ['docs/research/G2_LP2B2_1_evidence/r3c', 'docs/research/G2_LP2B2_1_V2C_EXPERIMENT_MEMO_UA.md', 'scripts/g2/lp2b2v2c']
ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + roots, capture_output=True, text=True).stdout.split()
ev = {}; evOK = bool(ls); already = 0
for f in ls:
    if f in u:
        already += 1; continue
    b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
    p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
overlap = sorted(set(curOut) & set(u)); union = dict(sorted({**u, **curOut, **ev}.items()))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r3c', 'r3bCheckerPassUnion1446': okB, 'union1446Rebuilt': rebuilt, 'r3cOutputs': len(curOut), 'r3cOutputsEqualArchiveRecord': okOut,
       'experimentFolders': arms, 'oneAttemptPerArm': armsOK, 'archiveCopies': zc, 'r3cEvidenceCommit': EC, 'r3cEvidenceFiles': len(ev), 'evidenceRootFilesAlreadyProtected': already,
       'r3cEvidenceEqualCommit': evOK, 'outputOverlapWithPreviouslyProtected': overlap, 'unionFiles': len(union), 'unionManifestSHA256': dig(union),
       'unionFormula': '1446 (R3B) + R3C outputs + new R3C evidence', 'goFiles': E['goFiles'], 'offDeviceRemovable': E['offDeviceRemovable']}
res['pass'] = okB and rebuilt and okOut and armsOK and all(e['pass'] for e in zc.values()) and evOK and not overlap and not E['goFiles'] and E['offDeviceRemovable']
if prev:
    Pp = json.load(open(prev, encoding='utf-8')); res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('R3B checker', okB, '| 1446 rebuilt', rebuilt, '| R3C outputs', len(curOut), okOut, {k: v['pass'] for k, v in zc.items()}, '| arms', armsOK, '| R3C evidence', len(ev), evOK,
      '(already', already, ') | union', len(union), res['unionManifestSHA256'][:12], '| GO', E['goFiles'], 'PASS' if res['pass'] else 'FAIL')
