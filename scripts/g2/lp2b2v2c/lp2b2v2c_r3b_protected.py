"""Read-only protected-record check for LP2-B2.1-WP2-R3B. Backup locations are arguments; zero writes under the clone. Use a SHORT output
path (nested checkers append temporary suffixes).
1 the R3A checker scripts/g2/lp2b2v2c/lp2b2v2c_r3a_protected.py runs UNCHANGED (evidence commit 9d5c044): PASS with union 1398 (2c559e56...);
  its file list is rebuilt by executing it in a namespace with the same arguments
2 the R3B outputs (outputs/g2_lp2b2_1_v2/v2c_r3b_software_controls*, v2c_r3b_callgraph) equal the output members of the R3B archive record and
  both archive copies; none of them was previously protected; the empty run-1 folder exists
3 the committed R3B evidence (docs/research/G2_LP2B2_1_evidence/r3b/**, the readiness addendum, and every file under matlab/g2/lp2b2v2c and
  scripts/g2/lp2b2v2c NOT already in the 1398) equals its blobs at the given evidence commit; previously protected files are covered by step 1
4 union = 1398 + R3B outputs + R3B evidence; no GO; removable off-device drive
usage: python -I lp2b2v2c_r3b_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> <evidenceCommit> [--previous prev.json]"""
import hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF, EC = sys.argv[1:6]; prev = sys.argv[7] if len(sys.argv) > 7 and sys.argv[6] == '--previous' else None
R3AC = '9d5c044e6460abaf401d397c119b22fb63dc79a9'; U1398 = '2c559e564942'; ZN = 'NewMetacomp_G2_LP2B2_1_V2C_Readiness_20261129.zip'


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
r3a = os.path.join(R, 'scripts', 'g2', 'lp2b2v2c', 'lp2b2v2c_r3a_protected.py'); tmp = out + '.a'; assert not os.path.exists(tmp)
pr = subprocess.run([sys.executable, '-I', r3a, R, tmp, BK, OFF, R3AC], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
r3aok = E['pass'] and E['unionFiles'] == 1398 and E['unionManifestSHA256'].startswith(U1398)
ns = {'__name__': 'r3b'}; argv0 = sys.argv; sys.argv = ['x', R, out + '.b', BK, OFF, R3AC]
try:
    exec(compile(open(r3a, encoding='utf-8').read(), 'lp2b2v2c_r3a_protected_rebuild', 'exec'), ns)
finally:
    sys.argv = argv0
os.remove(out + '.b'); u1398 = ns['union']; rebuilt = len(u1398) == 1398 and dig(u1398).startswith(U1398)
AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r3b', 'post', 'R3B_ARCHIVE_RECORD.json'), encoding='utf-8'))
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
o2 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2'); roots = sorted(d for d in os.listdir(o2) if d.startswith('v2c_r3b_'))
curOut = {}
for d in roots:
    curOut.update(tree('outputs/g2_lp2b2_1_v2/' + d))
run1Empty = os.path.isdir(os.path.join(o2, 'v2c_r3b_software_controls')) and not os.listdir(os.path.join(o2, 'v2c_r3b_software_controls'))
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
evRoots = ['docs/research/G2_LP2B2_1_evidence/r3b', 'docs/research/G2_LP2B2_1_V2C_READINESS_UA.md', 'matlab/g2/lp2b2v2c', 'scripts/g2/lp2b2v2c']
ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + evRoots, capture_output=True, text=True).stdout.split()
ev = {}; evOK = bool(ls); prevProt = 0
for f in ls:
    if f in u1398:
        prevProt += 1; continue
    b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
    p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
overlap = sorted(set(curOut) & set(u1398))
union = dict(sorted({**u1398, **curOut, **ev}.items()))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r3b', 'r3aCheckerStdout': pr.stdout.strip()[-400:], 'r3aCheckerPassUnion1398': r3aok, 'union1398Rebuilt': rebuilt,
       'r3bOutputRoots': roots, 'r3bOutputs': len(curOut), 'r3bOutputsEqualArchiveRecord': okOut, 'run1FolderPresentEmpty': run1Empty, 'archiveCopies': zc,
       'r3bEvidenceCommit': EC, 'r3bEvidenceFiles': len(ev), 'evidenceRootFilesAlreadyProtected': prevProt, 'r3bEvidenceEqualCommit': evOK, 'outputOverlapWithPreviouslyProtected': overlap,
       'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'unionFormula': '1398 (R3A) + R3B outputs + new R3B evidence', 'goFiles': E['goFiles'], 'offDeviceRemovable': E['offDeviceRemovable']}
res['pass'] = r3aok and rebuilt and okOut and run1Empty and all(e['pass'] for e in zc.values()) and evOK and not overlap and not E['goFiles'] and E['offDeviceRemovable']
if prev:
    Pp = json.load(open(prev, encoding='utf-8')); res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('R3A checker', r3aok, '| 1398 rebuilt', rebuilt, '| R3B outputs', len(curOut), okOut, {k: v['pass'] for k, v in zc.items()}, '| run1 empty', run1Empty, '| R3B evidence', len(ev), evOK,
      '(already protected', prevProt, ') | union', len(union), res['unionManifestSHA256'][:12], '| GO', E['goFiles'], 'PASS' if res['pass'] else 'FAIL')
