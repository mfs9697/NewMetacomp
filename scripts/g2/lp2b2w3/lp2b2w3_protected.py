"""Read-only protected-record check for LP2-B2.1-WP2-R6 / WP3-PREP. Pass the output with the Windows long-path prefix (run from PowerShell).
guard mode:
 1 the R5B checker scripts/g2/lp2b2v2d/lp2b2v2d_r5b_protected.py runs UNCHANGED in-process in FINAL mode with its evidence commit d42f985:
   every one of its criteria true, pass, both copies of the E4 archive verified, union 1865 with the FULL digest
   a5a4eab7c51ad55e66525eb727952a07004933d64ac30bafdada2670d0ab8ad3 (all 1865 files re-hashed on disk by that checker and its nested checkers)
 2 the new output root outputs/g2_lp2b2_1_w3 contains ONLY the preparation folders prep1 / prep2 (no 'campaign' folder: zero S12 CAD and zero
   meshes in WP3-PREP); no file of the 1865 union lies under it
final mode: guard + the W3 outputs equal the W3 archive record and both archive copies; the committed R6 / WP3 evidence (docs/research/
 G2_LP2B2_1_evidence/r6/**, w3/**, the two Ukrainian memos, the WP4 design, scripts/g2/lp2b2w3/**, matlab/g2/lp2b2w3/**) equals its blobs at the
 evidence commit; union = 1865 + W3 outputs + new evidence (no overlap)
usage: python -I lp2b2w3_protected.py guard <execRepo> <out.json> <localBackupDir> <offDeviceDir>
       python -I lp2b2w3_protected.py final <execRepo> <out.json> <localBackupDir> <offDeviceDir> <evidenceCommit> <archiveRecord.json>"""
import hashlib, json, os, subprocess, sys, zipfile
mode, R, out, BK, OFF = sys.argv[1:6]; EC = sys.argv[6] if mode == 'final' else None; ARJ = sys.argv[7] if mode == 'final' else None
R5BEC = 'd42f98579862df48e6b57a29912c405285b78130'; U1865 = 'a5a4eab7c51ad55e66525eb727952a07004933d64ac30bafdada2670d0ab8ad3'
ROOTS = ['docs/research/G2_LP2B2_1_evidence/r6', 'docs/research/G2_LP2B2_1_evidence/w3', 'docs/research/G2_LP2B2_1_E4_ADJUDICATION_UA.md',
         'docs/research/G2_LP2B2_1_WP3_PREPARATION_UA.md', 'docs/research/G2_LP2B2_1_WP4_EQUIVALENCE_DESIGN_UA.md', 'scripts/g2/lp2b2w3', 'matlab/g2/lp2b2w3']


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


dig = lambda d: hashlib.sha256('\n'.join(f'{k} {v}' for k, v in sorted(d.items())).encode()).hexdigest()
r5b = os.path.join(R, 'scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_r5b_protected.py'); tmp = out + '.r5b'
ns = {'__name__': 'r5b'}; argv0 = sys.argv; sys.argv = ['x', 'final', R, tmp, BK, OFF, R5BEC]
try:
    exec(compile(open(r5b, encoding='utf-8').read(), 'lp2b2v2d_r5b_protected_inprocess', 'exec'), ns)
finally:
    sys.argv = argv0
r5res = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
u1865 = dict(ns['union']); crit = {}
crit['r5bFinalPass'] = r5res.get('pass') is True and all(r5res['criteria'].values())
crit['r5bUnion1865FullDigest'] = len(u1865) == 1865 and dig(u1865) == U1865 == r5res.get('unionManifestSHA256')
crit['r5bArchiveBothCopies'] = all(e.get('pass') for e in r5res.get('archiveCopiesR5B', {}).values()) and len(r5res.get('archiveCopiesR5B', {})) == 2
W3 = os.path.join(R, 'outputs', 'g2_lp2b2_1_w3'); top = sorted(os.listdir(W3)) if os.path.isdir(W3) else []
w3out = {}
for d, _, fs in os.walk(W3):
    for n in fs:
        p = os.path.join(d, n); w3out[os.path.relpath(p, R).replace('\\', '/')] = fsha(p)
crit['w3OnlyPreparationFolders'] = set(top) <= {'prep1', 'prep2'} and 'campaign' not in top
crit['noS12CadOrMeshRecord'] = not any('/campaign/' in k or k.endswith('ARM_ARRAYS.mat') for k in w3out)
crit['w3DisjointFrom1865'] = not (set(w3out) & set(u1865))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.w3', 'mode': mode, 'criteria': crit, 'r5bCriteria': r5res.get('criteria'), 'r5bUnionFiles': len(u1865),
       'r5bUnionManifestSHA256': dig(u1865), 'w3TopFolders': top, 'w3Outputs': len(w3out), 'unionFiles': len(u1865), 'unionManifestSHA256': dig(u1865)}
ok = all(crit.values())
if mode == 'final':
    AR = json.load(open(ARJ, encoding='utf-8')); recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}; eqOut = w3out == recOut
    zc = {}
    for t_, d in (('local', BK), ('offDevice', OFF)):
        z = os.path.join(d, AR['archive']); e = {'present': os.path.isfile(z)}
        if e['present']:
            e['sha256'] = fsha(z)
            with zipfile.ZipFile(z) as Z:
                mem = {i.filename: hashlib.sha256(Z.read(i)).hexdigest() for i in Z.infolist() if not i.is_dir()}
            e['pass'] = e['sha256'] == AR['sha256'] and all(mem.get(k) == v for k, v in AR['memberSHA256'].items())
        else:
            e['pass'] = False
        zc[t_] = e
    lsf = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + ROOTS, capture_output=True, text=True).stdout.split()
    ev = {}; evOK = bool(lsf); already = 0
    for f in lsf:
        if f in u1865:
            already += 1; continue
        b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
        p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
    overlap = sorted(set(w3out) & set(ev)); union = dict(sorted({**u1865, **w3out, **ev}.items()))
    res.update({'w3OutputsEqualArchiveRecord': eqOut, 'archiveCopiesW3': zc, 'evidenceCommit': EC, 'evidenceFiles': len(ev), 'evidenceAlreadyProtected': already,
                'evidenceEqualCommit': evOK, 'outputOverlap': overlap, 'unionFiles': len(union), 'unionManifestSHA256': dig(union),
                'unionFormula': '1865 (R5B) + W3 outputs + new R6 / WP3 evidence', 'archiveRecord': {'path': ARJ.replace('\\', '/').split('/docs/', 1)[-1], 'sha256': fsha(ARJ)}})
    ok = ok and eqOut and all(e['pass'] for e in zc.values()) and evOK and not overlap
res['pass'] = bool(ok)
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('W3', mode, crit, '| w3 outputs', len(w3out), '| union', res['unionFiles'], res['unionManifestSHA256'][:12], 'PASS' if ok else 'FAIL')
