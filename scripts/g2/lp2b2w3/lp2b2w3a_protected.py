"""Read-only protected-record check of the W3A amendment (review 6128611424). Pass the output with the Windows long-path prefix (PowerShell).
Both modes:
 1 the W3 checker scripts/g2/lp2b2w3/lp2b2w3_protected.py runs UNCHANGED in-process in FINAL mode (evidence commit 99d92370..., archive record
   w3/final/W3_ARCHIVE_RECORD.json); it runs the R5B checker (1865, full digest) in-process. Its R5B criteria, the 1865 full digest, the E4
   archive copies, its evidence-equals-commit and the W3 archive copies must all hold. Its two folder criteria and its output-equals-archive
   criterion are RE-EVALUATED here on the preparation folders prep1 / prep2 only (the W3A prep3 folder and, in guard mode, the campaign
   folder are admitted below); the 1979-file W3 union is rebuilt and must equal 9519c2a7... in full
 2 W3A outputs (outputs/g2_lp2b2_1_w3/prep3) equal the W3A archive record and both copies; the W3A evidence equals its blobs at the W3A
   evidence commit; base union = 1979 + prep3 + W3A evidence (no overlap); its FULL digest is reported (baseUnionManifestSHA256)
final mode: no campaign folder may exist
guard mode (future campaign, before every launch): every W3-root file outside the base union lies under outputs/g2_lp2b2_1_w3/campaign/
 (campaignOnly); the base digest must equal the digest pinned in the release (checked by the launch gate / acceptance)
usage: python -I lp2b2w3a_protected.py <final|guard> <execRepo> <out.json> <localBackupDir> <offDeviceDir> <w3aEvidenceCommit> <w3aArchiveRecord.json>"""
import hashlib, json, os, subprocess, sys, zipfile
mode, R, out, BK, OFF, EC, ARJ = sys.argv[1:8]; assert mode in ('final', 'guard')
W3EC = '99d923701c4fe1295b4904a54c53c6cd10fff918'; U1979 = '9519c2a70112df2ea885356c18fff95a1d1820d1d4e106c2181ffa387c5043cb'
W3AR = os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'w3', 'final', 'W3_ARCHIVE_RECORD.json')
ROOTS = ['docs/research/G2_LP2B2_1_evidence/w3a', 'docs/research/G2_LP2B2_1_WP3_RELEASE_GUARDS_UA.md', 'matlab/g2/lp2b2w3', 'scripts/g2/lp2b2w3']


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


dig = lambda d: hashlib.sha256('\n'.join(f'{k} {v}' for k, v in sorted(d.items())).encode()).hexdigest()
w3 = os.path.join(R, 'scripts', 'g2', 'lp2b2w3', 'lp2b2w3_protected.py'); tmp = out + '.w3'
ns = {'__name__': 'w3'}; argv0 = sys.argv; sys.argv = ['x', 'final', R, tmp, BK, OFF, W3EC, W3AR]
try:
    exec(compile(open(w3, encoding='utf-8').read(), 'lp2b2w3_protected_inprocess', 'exec'), ns)
finally:
    sys.argv = argv0
w3res = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
u1865 = ns['u1865']; w3out = ns['w3out']; ev = ns['ev']; crit = {}
prep = {k: v for k, v in w3out.items() if k.split('/')[2] in ('prep1', 'prep2')}
AR = json.load(open(W3AR, encoding='utf-8')); recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
c3 = w3res['criteria']
crit['w3R5bCriteria'] = all(c3[k] for k in ('r5bFinalPass', 'r5bUnion1865FullDigest', 'r5bArchiveBothCopies', 'w3DisjointFrom1865'))
crit['w3EvidenceEqualCommit'] = w3res.get('evidenceEqualCommit') is True and not w3res.get('outputOverlap')
crit['w3ArchiveBothCopies'] = all(e.get('pass') for e in (w3res.get('archiveCopiesW3') or {}).values()) and len(w3res.get('archiveCopiesW3') or {}) == 2
crit['w3PrepOutputsEqualArchive'] = prep == recOut
u1979 = dict(sorted({**u1865, **prep, **ev}.items())); crit['w3Union1979FullDigest'] = len(u1979) == 1979 and dig(u1979) == U1979
W3 = os.path.join(R, 'outputs', 'g2_lp2b2_1_w3'); top = sorted(os.listdir(W3))
allowedTop = {'prep1', 'prep2', 'prep3'} | ({'campaign'} if mode == 'guard' else set())
crit['w3RootFolders'] = set(top) <= allowedTop and (mode == 'guard' or 'campaign' not in top)
p3 = {k: v for k, v in w3out.items() if k.split('/')[2] == 'prep3'}
A3 = json.load(open(ARJ, encoding='utf-8')); rec3 = {k: v for k, v in A3['memberSHA256'].items() if k.startswith('outputs/')}
crit['prep3EqualArchive'] = p3 == rec3
zc = {}
for t_, d in (('local', BK), ('offDevice', OFF)):
    z = os.path.join(d, A3['archive']); e = {'present': os.path.isfile(z)}
    if e['present']:
        e['sha256'] = fsha(z)
        with zipfile.ZipFile(z) as Z:
            mem = {i.filename: hashlib.sha256(Z.read(i)).hexdigest() for i in Z.infolist() if not i.is_dir()}
        e['pass'] = e['sha256'] == A3['sha256'] and all(mem.get(k) == v for k, v in A3['memberSHA256'].items())
    else:
        e['pass'] = False
    zc[t_] = e
crit['w3aArchiveBothCopies'] = all(e['pass'] for e in zc.values())
lsf = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + ROOTS, capture_output=True, text=True).stdout.split()
ev3 = {}; okE = bool(lsf); already = 0
for f in lsf:
    if f in u1979:
        already += 1; continue
    b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev3[f] = h
    p = os.path.join(R, *f.split('/')); okE = okE and os.path.isfile(p) and fsha(p) == h
crit['w3aEvidenceEqualCommit'] = okE
over = sorted((set(p3) & set(ev3)) | (set(p3) & set(u1979)) | (set(ev3) & set(u1979)))
crit['noOverlap'] = not over
base = dict(sorted({**u1979, **p3, **ev3}.items()))
extra = sorted(k for k in w3out if k not in base)
crit['campaignOnly'] = all(k.startswith('outputs/g2_lp2b2_1_w3/campaign/') for k in extra) and (mode == 'guard' or not extra)
ok = all(crit.values())
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.w3a', 'mode': mode, 'criteria': crit, 'w3Criteria': c3, 'w3TopFolders': top, 'prep3Outputs': len(p3), 'w3aEvidenceCommit': EC,
       'w3aEvidenceFiles': len(ev3), 'w3aEvidenceAlreadyProtected': already, 'archiveCopiesW3A': zc, 'overlap': over, 'campaignFiles': len(extra),
       'baseUnionFiles': len(base), 'baseUnionManifestSHA256': dig(base), 'campaignOnly': crit['campaignOnly'], 'unionFormula': '1979 (W3) + prep3 + W3A evidence', 'pass': bool(ok)}
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('W3A', mode, crit, '| base union', len(base), dig(base)[:12], '| campaign files', len(extra), 'PASS' if ok else 'FAIL')
