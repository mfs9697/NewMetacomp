"""Read-only protected-record check for LP2-B2.1-WP2-R5B (E4CAD, E4). Pass the output with the Windows long-path prefix.
guard mode (preflight, after E4CAD, after E4):
 1 the R5A v2 checker scripts/g2/lp2b2v2d/lp2b2v2d_r5a_protected_v2.py runs UNCHANGED in-process (R5A evidence commit d832ece); every criterion
   must be true EXCEPT noE4Folder and onlyR5AOutputsNew, which may be false only because of the R5B folders admitted in 3
 2 the 1762-file union is rebuilt from that run (1693 + the two pre-existing recovery_v2b files + the R5A output + the R5A evidence) and must
   equal the FULL digest 662f82bc48341735fff7b5d2d3807b50e2cdd5751cb70ae562401e5a363f9fc8; the two pre-existing files must be EXACTLY the two paths
   and hashes of the ORIGINAL v2b recovery archive record at d22b0ec (archive 6e016fa8...), no other exemption; every one of the 1762 files is
   re-hashed directly on disk and must be unchanged
 3 the only files under outputs/g2_lp2b2_1_v2 outside the 1762 union are in experiment_v2d_e4 (subfolders a subset of E4CAD, E4CAD_driver, E4,
   E4_driver) and v2d_r5b_preflight; the historical attempt folders are present (experiment_v2c E0-E2 + drivers, experiment_v2c_e3 E3 + driver,
   pilot_v2b, pilot_v1, recovery_v2b)
final mode (closure): guard + the R5B outputs equal the R5B archive record and both copies; the committed R5B evidence
 (docs/research/G2_LP2B2_1_evidence/r5b/**, docs/research/G2_LP2B2_1_E4_MEMO_UA.md, new files under scripts/g2/lp2b2v2d) equals its blobs at the
 evidence commit; union = 1762 + R5B outputs + new R5B evidence (no overlap)
usage: python -I lp2b2v2d_r5b_protected.py guard <execRepo> <out.json> <localBackupDir> <offDeviceDir>
       python -I lp2b2v2d_r5b_protected.py final <execRepo> <out.json> <localBackupDir> <offDeviceDir> <r5bEvidenceCommit>"""
import hashlib, json, os, subprocess, sys, zipfile
mode, R, out, BK, OFF = sys.argv[1:6]; EC = sys.argv[6] if mode == 'final' else None
R5AEC = 'd832ece23fe9df40ad4a96637605caa92d52c393'; V2BC = 'd22b0ec7eced1fb9fdd6697de8c50baafa268694'
U1762 = '662f82bc48341735fff7b5d2d3807b50e2cdd5751cb70ae562401e5a363f9fc8'; ZN = 'NewMetacomp_G2_LP2B2_1_E4_20261129.zip'
PRE = {'outputs/g2_lp2b2_1_v2/recovery_v2b/readiness_replay/analysis/V2_ANALYSIS.json', 'outputs/g2_lp2b2_1_v2/recovery_v2b/readiness_replay/controls/LP2B2V2_TESTS.json'}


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
v2 = os.path.join(R, 'scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_r5a_protected_v2.py')
ns = {'__name__': 'r5b'}; argv0 = sys.argv; sys.argv = ['x', R, out + '.h', BK, OFF, R5AEC]
try:
    exec(compile(open(v2, encoding='utf-8').read(), 'lp2b2v2d_r5a_protected_v2_inprocess', 'exec'), ns)
finally:
    sys.argv = argv0
os.remove(out + '.h'); C5 = ns['crit']
crit = {k: bool(v) for k, v in C5.items() if k not in ('noE4Folder', 'onlyR5AOutputsNew')}
u1762 = dict(sorted({**ns['u'], **ns['pre'], **ns['r5aOut'], **ns['ev']}.items())); crit['union1762RebuiltFullDigest'] = len(u1762) == 1762 and dig(u1762) == U1762
V2B = json.loads(subprocess.run(['git', '-C', R, 'show', f'{V2BC}:docs/research/G2_LP2B2_1_evidence/v2b/V2B_ARCHIVE_RECORD.json'], capture_output=True, text=True, encoding='utf-8').stdout)
crit['preExistingExactlyTwoOriginal'] = set(ns['pre']) == PRE and all(V2B['memberSHA256'].get(k) == v for k, v in ns['pre'].items()) and V2B['sha256'].startswith('6e016fa8')
bad = sorted(k for k, v in u1762.items() if not os.path.isfile(os.path.join(R, *k.split('/'))) or fsha(os.path.join(R, *k.split('/'))) != v)
crit['all1762FilesUnchangedOnDisk'] = not bad
o2 = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2'); allOut = tree('outputs/g2_lp2b2_1_v2'); newOut = {k: v for k, v in allOut.items() if k not in u1762}
newTop = sorted({k.split('/')[2] for k in newOut}); e4d = os.path.join(o2, 'experiment_v2d_e4'); e4 = sorted(os.listdir(e4d)) if os.path.isdir(e4d) else []
crit['onlyR5BOutputsNew'] = set(newTop) <= {'experiment_v2d_e4', 'v2d_r5b_preflight'} and set(e4) <= {'E4CAD', 'E4CAD_driver', 'E4', 'E4_driver'}
ls_ = lambda d: sorted(os.listdir(os.path.join(o2, d))) if os.path.isdir(os.path.join(o2, d)) else None
crit['historicalAttemptsPresent'] = (ls_('experiment_v2c') == ['E0', 'E0_driver', 'E1', 'E1_driver', 'E2', 'E2_driver'] and ls_('experiment_v2c_e3') == ['E3', 'E3_driver']
                                     and all(ls_(d) for d in ('pilot_v2b', 'pilot_v1', 'recovery_v2b')))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r5b', 'mode': mode, 'criteria': crit, 'r5aV2Criteria': {k: bool(v) for k, v in C5.items()}, 'changedOrMissing1762': bad[:50],
       'r5bNewOutputFolders': newTop, 'experimentV2dE4Folders': e4, 'r5bOutputs': len(newOut), 'unionFiles': 1762, 'unionManifestSHA256': dig(u1762)}
ok = all(crit.values())
if mode == 'final':
    AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r5b', 'post', 'R5B_ARCHIVE_RECORD.json'), encoding='utf-8'))
    recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}; eqOut = newOut == recOut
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
    roots = ['docs/research/G2_LP2B2_1_evidence/r5b', 'docs/research/G2_LP2B2_1_E4_MEMO_UA.md', 'scripts/g2/lp2b2v2d']
    lsf = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + roots, capture_output=True, text=True).stdout.split()
    ev = {}; evOK = bool(lsf); already = 0
    for f in lsf:
        if f in u1762:
            already += 1; continue
        b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
        p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
    overlap = sorted(set(newOut) & set(ev)); union = dict(sorted({**u1762, **newOut, **ev}.items()))
    res.update({'r5bOutputsEqualArchiveRecord': eqOut, 'archiveCopiesR5B': zc, 'r5bEvidenceCommit': EC, 'r5bEvidenceFiles': len(ev), 'evidenceRootFilesAlreadyProtected': already,
                'r5bEvidenceEqualCommit': evOK, 'outputOverlap': overlap, 'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'unionFormula': '1762 (R5A) + R5B outputs + new R5B evidence'})
    ok = ok and eqOut and all(e['pass'] for e in zc.values()) and evOK and not overlap
res['pass'] = bool(ok)
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('R5B', mode, crit, '| E4 folders', e4, '| union', res['unionFiles'], res['unionManifestSHA256'][:12], 'PASS' if ok else 'FAIL')
