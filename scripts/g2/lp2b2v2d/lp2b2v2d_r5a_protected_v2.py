"""Versioned v2 of lp2b2v2d_r5a_protected.py (preserved with its failed run 1). Difference: files under outputs/g2_lp2b2_1_v2 outside the 1693
union that lie in recovery_v2b (WP2-R1) are admitted ONLY if every one equals the committed v2b recovery archive record
(docs/research/G2_LP2B2_1_evidence/v2b/V2B_ARCHIVE_RECORD.json, archive 6e016fa8); they are then added to the union and reported as
preExistingArchivedOutsideLedger (a ledger gap of an earlier stage, not an R5A change).
Read-only protected-record check for LP2-B2.1-WP2-R5A (design only; zero CAD, mesh or FEM). Pass the output with the Windows long-path prefix
(nested checkers append suffixes).
 1 the R4B checker scripts/g2/lp2b2v2c/lp2b2v2c_r4b_protected.py runs UNCHANGED in final mode (R4B evidence commit 946fc67); it must pass with the
   union 1693 aeac21a6...40bc; the 1693-file union is rebuilt in-process from the same unchanged checker and must equal that digest
 2 no mesh-experiment folder of E4 (outputs/g2_lp2b2_1_v2/experiment_v2d_e4) exists; the ONLY files under outputs/g2_lp2b2_1_v2 outside the 1693 union
   are in v2d_r5a_software_controls, and they equal the R5A archive record
 3 both copies of the R5A archive equal the record (SHA-256 and every member); the inherited noGO criterion of the chain is true
 4 the committed R5A evidence (docs/research/G2_LP2B2_1_evidence/r5a/**, the memo, matlab/g2/lp2b2v2d, scripts/g2/lp2b2v2d) equals its blobs at the
   evidence commit; union = 1693 + R5A outputs + new R5A evidence (no overlap)
usage: python -I lp2b2v2d_r5a_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> <r5aEvidenceCommit>"""
import hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF, EC = sys.argv[1:6]
R4BC = '946fc6780b2271be46503d543d283efe5dc5aa3a'; U1693 = 'aeac21a642cc033676e00de57d8d4c49d58ad67820df69d6e7d0c84e2be640bc'; ZN = 'NewMetacomp_G2_LP2B2_1_BoundaryContract_20261129.zip'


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
r4b = os.path.join(R, 'scripts', 'g2', 'lp2b2v2c', 'lp2b2v2c_r4b_protected.py'); tmp = out + '.g'; assert not os.path.exists(tmp)
pr = subprocess.run([sys.executable, '-I', r4b, 'final', R, tmp, BK, OFF, R4BC], capture_output=True, text=True)
B = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
crit = {'r4bCheckerPass': B.get('pass') is True, 'r4bUnion1693': B.get('unionFiles') == 1693 and B.get('unionManifestSHA256') == U1693}
ns = {'__name__': 'r5a'}; argv0 = sys.argv; sys.argv = ['x', 'final', R, out + '.h', BK, OFF, R4BC]
try:
    exec(compile(open(r4b, encoding='utf-8').read(), 'lp2b2v2c_r4b_protected_rebuild', 'exec'), ns)
finally:
    sys.argv = argv0
os.remove(out + '.h'); u = ns['union']; crit['union1693Rebuilt'] = len(u) == 1693 and dig(u) == U1693
o2 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2'); crit['noE4Folder'] = not os.path.exists(os.path.join(o2, 'experiment_v2d_e4'))
allOut = tree('outputs/g2_lp2b2_1_v2'); newOut = {k: v for k, v in allOut.items() if k not in u}
newTop = sorted({k.split('/')[2] for k in newOut})
V2B = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'v2b', 'V2B_ARCHIVE_RECORD.json'), encoding='utf-8'))['memberSHA256']
pre = {k: v for k, v in newOut.items() if k.split('/')[2] == 'recovery_v2b'}; preOK = all(V2B.get(k) == v for k, v in pre.items())
r5aOut = {k: v for k, v in newOut.items() if k.split('/')[2] == 'v2d_r5a_software_controls'}
crit['onlyR5AOutputsNew'] = set(newTop) <= {'recovery_v2b', 'v2d_r5a_software_controls'} and 'v2d_r5a_software_controls' in newTop and preOK
AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r5a', 'post', 'R5A_ARCHIVE_RECORD.json'), encoding='utf-8'))
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}; crit['r5aOutputsEqualArchiveRecord'] = r5aOut == recOut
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
crit['archiveCopiesR5A'] = all(e['pass'] for e in zc.values())
crit['noGO'] = (B.get('r4aCriteria') or {}).get('noGO') is True   # the inherited GO-file criterion of the unchanged chain
roots = ['docs/research/G2_LP2B2_1_evidence/r5a', 'docs/research/G2_LP2B2_1_BOUNDARY_CONTRACT_MEMO_UA.md', 'matlab/g2/lp2b2v2d', 'scripts/g2/lp2b2v2d']
ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + roots, capture_output=True, text=True).stdout.split()
ev = {}; evOK = bool(ls); already = 0
for f in ls:
    if f in u:
        already += 1; continue
    b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
    p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
crit['r5aEvidenceEqualCommit'] = evOK; overlap = sorted(set(newOut) & set(ev)); crit['noOverlap'] = not overlap
union = dict(sorted({**u, **newOut, **ev}.items()))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r5a.v2', 'preExistingArchivedOutsideLedger': pre, 'preExistingEqualV2bArchiveRecord': preOK, 'criteria': crit, 'r4bChecker': {k: B.get(k) for k in ('pass', 'unionFiles', 'unionManifestSHA256', 'r4aCriteria')},
       'r5aOutputs': len(r5aOut), 'newOutputFolders': newTop, 'archiveCopiesR5A': zc, 'r5aEvidenceCommit': EC, 'r5aEvidenceFiles': len(ev), 'evidenceRootFilesAlreadyProtected': already,
       'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'unionFormula': '1693 (R4B) + pre-existing archived recovery_v2b files outside the ledger + R5A outputs + new R5A evidence', 'pass': all(crit.values())}
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('R5A criteria', crit, '| union', res['unionFiles'], res['unionManifestSHA256'][:12], 'PASS' if res['pass'] else 'FAIL')
