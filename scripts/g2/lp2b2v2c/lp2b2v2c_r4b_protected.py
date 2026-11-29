"""Read-only protected-record check for LP2-B2.1-WP2-R4B (E3). Pass the output with the Windows long-path prefix (nested checkers append suffixes).
guard mode (before and right after E3):
  1 the R4A checker scripts/g2/lp2b2v2c/lp2b2v2c_r4a_protected.py runs UNCHANGED (evidence commit 7925be6); every one of its criteria must be true
    EXCEPT noNewMeshFolders, which may be false only if outputs/g2_lp2b2_1_v2/experiment_v2c_e3 holds exactly E3 and E3_driver (or is absent) AND
    experiment_v2c holds exactly E0..E2 and their drivers; the union must be the full 1617 digest 271861c2...9126 (the E3 outputs are new)
final mode (closure): guard + the E3 outputs (experiment_v2c_e3, gradation_r4b_*) equal the R4B archive record and both copies, the committed R4B
  evidence (docs/research/G2_LP2B2_1_evidence/r4b/**, the memo, new files under matlab/g2/lp2b2v2c and scripts/g2/lp2b2v2c) equals its blobs at the
  evidence commit; union = 1617 + R4B outputs + new R4B evidence
usage: python -I lp2b2v2c_r4b_protected.py guard <execRepo> <out.json> <localBackupDir> <offDeviceDir>
       python -I lp2b2v2c_r4b_protected.py final <execRepo> <out.json> <localBackupDir> <offDeviceDir> <evidenceCommit>"""
import hashlib, json, os, subprocess, sys, zipfile
mode, R, out, BK, OFF = sys.argv[1:6]; EC = sys.argv[6] if mode == 'final' else None
R4AC = '7925be6213336497caeb4de4e6e4f878a0326b9d'; U1617 = '271861c230bcb41f138b0bd2ff211ea1db1869da5c4556033c4d28b083eb9126'; ZN = 'NewMetacomp_G2_LP2B2_1_E3_20261129.zip'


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
r4a = os.path.join(R, 'scripts', 'g2', 'lp2b2v2c', 'lp2b2v2c_r4a_protected.py'); tmp = out + '.g'; assert not os.path.exists(tmp)
pr = subprocess.run([sys.executable, '-I', r4a, R, tmp, BK, OFF, R4AC], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
o2 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2'); e3d = os.path.join(o2, 'experiment_v2c_e3')
e3 = sorted(os.listdir(e3d)) if os.path.isdir(e3d) else []; e3OK = e3 in ([], ['E3', 'E3_driver'])
v2cOK = sorted(os.listdir(os.path.join(o2, 'experiment_v2c'))) == ['E0', 'E0_driver', 'E1', 'E1_driver', 'E2', 'E2_driver']
crit = {k: E[k] for k in ('r3cCheckerPassUnion1572', 'union1572Rebuilt', 'r4aOutputsEqualArchiveRecord', 'r4aEvidenceEqualCommit', 'offDeviceRemovable')}
crit['archiveCopies'] = all(v['pass'] for v in E['archiveCopies'].values()); crit['noOverlap'] = not E['outputOverlapWithPreviouslyProtected']; crit['noGO'] = not E['goFiles']
crit['noNewMeshExceptE3'] = bool(E['noNewMeshFolders'] or (e3OK and v2cOK)); crit['union1617Full'] = E['unionFiles'] == 1617 and E['unionManifestSHA256'] == U1617
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r4b', 'mode': mode, 'r4aCriteria': crit, 'experimentE3Folders': e3, 'experimentV2cFolders': v2cOK, 'unionFiles': 1617, 'unionManifestSHA256': U1617}
ok = all(crit.values())
if mode == 'final':
    ns = {'__name__': 'r4b'}; argv0 = sys.argv; sys.argv = ['x', R, out + '.h', BK, OFF, R4AC]
    try:
        exec(compile(open(r4a, encoding='utf-8').read(), 'lp2b2v2c_r4a_protected_rebuild', 'exec'), ns)
    finally:
        sys.argv = argv0
    os.remove(out + '.h'); u = ns['union']; rebuilt = len(u) == 1617 and dig(u) == U1617
    AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r4b', 'post', 'R4B_ARCHIVE_RECORD.json'), encoding='utf-8'))
    recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
    curOut = {}
    for d in sorted(os.listdir(o2)):
        if d == 'experiment_v2c_e3' or d.startswith('gradation_r4b_'):
            curOut.update(tree('outputs/g2_lp2b2_1_v2/' + d))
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
    roots = ['docs/research/G2_LP2B2_1_evidence/r4b', 'docs/research/G2_LP2B2_1_E3_MEMO_UA.md', 'matlab/g2/lp2b2v2c', 'scripts/g2/lp2b2v2c']
    ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + roots, capture_output=True, text=True).stdout.split()
    ev = {}; evOK = bool(ls); already = 0
    for f in ls:
        if f in u:
            already += 1; continue
        b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
        p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
    overlap = sorted(set(curOut) & set(u)); union = dict(sorted({**u, **curOut, **ev}.items()))
    res.update({'union1617Rebuilt': rebuilt, 'r4bOutputs': len(curOut), 'r4bOutputsEqualArchiveRecord': curOut == recOut, 'archiveCopiesR4B': zc, 'r4bEvidenceCommit': EC, 'r4bEvidenceFiles': len(ev),
                'evidenceRootFilesAlreadyProtected': already, 'r4bEvidenceEqualCommit': evOK, 'outputOverlap': overlap, 'unionFiles': len(union), 'unionManifestSHA256': dig(union),
                'unionFormula': '1617 (R4A) + R4B outputs + new R4B evidence'})
    ok = ok and rebuilt and curOut == recOut and all(e['pass'] for e in zc.values()) and evOK and not overlap and e3 == ['E3', 'E3_driver']
res['pass'] = bool(ok)
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('R4B', mode, 'r4a criteria', crit, '| E3 folders', e3, '| union', res['unionFiles'], res['unionManifestSHA256'][:12], 'PASS' if ok else 'FAIL')
