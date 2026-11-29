"""Read-only protected-record check for LP2-B2.1-WP2-R4A. Use a SHORT output path (nested checkers append temporary suffixes).
1 the R3C checker scripts/g2/lp2b2v2c/lp2b2v2c_r3c_protected.py runs UNCHANGED (evidence commit eea421f): PASS with union 1572 (c92d357c...);
  its file list is rebuilt by executing it in a namespace with the same arguments
2 the R4A outputs (outputs/g2_lp2b2_1_v2/gradation_r4a_static) equal the output members of the R4A archive record and both copies; no new
  experiment folder exists (zero new meshes: experiment_v2c holds exactly E0..E2 and their drivers; experiment_v2c_e3 absent)
3 the committed R4A evidence (docs/research/G2_LP2B2_1_evidence/r4a/**, the memo, and the files under matlab/g2/lp2b2v2c and scripts/g2/lp2b2v2c
  NOT in the 1572) equals its blobs at the evidence commit
4 union = 1572 + R4A outputs + new R4A evidence; no GO; removable off-device drive
usage: python -I lp2b2v2c_r4a_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> <evidenceCommit> [--previous prev.json]"""
import hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF, EC = sys.argv[1:6]; prev = sys.argv[7] if len(sys.argv) > 7 and sys.argv[6] == '--previous' else None
R3CC = 'eea421f7403e08f5522f782086a81de510a1cc15'; U1572 = 'c92d357ca00e'; ZN = 'NewMetacomp_G2_LP2B2_1_Gradation_20261129.zip'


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
r3c = os.path.join(R, 'scripts', 'g2', 'lp2b2v2c', 'lp2b2v2c_r3c_protected.py'); tmp = out + '.e'; assert not os.path.exists(tmp)
pr = subprocess.run([sys.executable, '-I', r3c, R, tmp, BK, OFF, R3CC], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
okC = E['pass'] and E['unionFiles'] == 1572 and E['unionManifestSHA256'].startswith(U1572)
ns = {'__name__': 'r4a'}; argv0 = sys.argv; sys.argv = ['x', R, out + '.f', BK, OFF, R3CC]
try:
    exec(compile(open(r3c, encoding='utf-8').read(), 'lp2b2v2c_r3c_protected_rebuild', 'exec'), ns)
finally:
    sys.argv = argv0
os.remove(out + '.f'); u = ns['union']; rebuilt = len(u) == 1572 and dig(u).startswith(U1572)
AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r4a', 'post', 'R4A_ARCHIVE_RECORD.json'), encoding='utf-8'))
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}; curOut = tree('outputs/g2_lp2b2_1_v2/gradation_r4a_static')
o2 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2'); noNewMesh = not os.path.exists(os.path.join(o2, 'experiment_v2c_e3')) and sorted(os.listdir(os.path.join(o2, 'experiment_v2c'))) == ['E0', 'E0_driver', 'E1', 'E1_driver', 'E2', 'E2_driver']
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
roots = ['docs/research/G2_LP2B2_1_evidence/r4a', 'docs/research/G2_LP2B2_1_GRADATION_MEMO_UA.md', 'matlab/g2/lp2b2v2c', 'scripts/g2/lp2b2v2c']
ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + roots, capture_output=True, text=True).stdout.split()
ev = {}; evOK = bool(ls); already = 0
for f in ls:
    if f in u:
        already += 1; continue
    b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
    p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
overlap = sorted(set(curOut) & set(u)); union = dict(sorted({**u, **curOut, **ev}.items()))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r4a', 'r3cCheckerPassUnion1572': okC, 'union1572Rebuilt': rebuilt, 'r4aOutputs': len(curOut), 'r4aOutputsEqualArchiveRecord': okOut,
       'noNewMeshFolders': noNewMesh, 'archiveCopies': zc, 'r4aEvidenceCommit': EC, 'r4aEvidenceFiles': len(ev), 'evidenceRootFilesAlreadyProtected': already, 'r4aEvidenceEqualCommit': evOK,
       'outputOverlapWithPreviouslyProtected': overlap, 'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'unionFormula': '1572 (R3C) + R4A outputs + new R4A evidence',
       'goFiles': E['goFiles'], 'offDeviceRemovable': E['offDeviceRemovable']}
res['pass'] = okC and rebuilt and okOut and noNewMesh and all(e['pass'] for e in zc.values()) and evOK and not overlap and not E['goFiles'] and E['offDeviceRemovable']
if prev:
    Pp = json.load(open(prev, encoding='utf-8')); res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('R3C checker', okC, '| 1572 rebuilt', rebuilt, '| R4A outputs', len(curOut), okOut, {k: v['pass'] for k, v in zc.items()}, '| no new mesh', noNewMesh, '| R4A evidence', len(ev), evOK,
      '(already', already, ') | union', len(union), res['unionManifestSHA256'][:12], '| GO', E['goFiles'], 'PASS' if res['pass'] else 'FAIL')
