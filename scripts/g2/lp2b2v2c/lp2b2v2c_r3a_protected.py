"""Read-only protected-record check for LP2-B2.1-WP2-R3A. Backup locations are arguments; zero writes under the clone.
1 the R2 checker scripts/g2/lp2b2v2b/lp2b2v2b_r2_protected.py runs UNCHANGED (evidence commit 41f7d1b): PASS with union 1238 (1440a9d9...);
  its file list is rebuilt by executing it in a namespace with the same arguments
2 the R3A outputs (outputs/g2_lp2b2_1_v2/interface_audit_v2c, interface_v2c_software_controls) equal the output members of the R3A archive record
  and both archive copies
3 the committed R3A evidence (docs/research/G2_LP2B2_1_evidence/r3a/**, the memo, matlab/g2/lp2b2v2c/**, scripts/g2/lp2b2v2c/**) equals its blobs at
  the given evidence commit
4 union = 1238 + R3A outputs + R3A evidence; no GO; pilot_v2b still holds only H; removable off-device drive
usage: python -I lp2b2v2c_r3a_protected.py <execRepo> <out.json> <localBackupDir> <offDeviceDir> <evidenceCommit> [--previous prev.json]"""
import hashlib, json, os, subprocess, sys, zipfile
R, out, BK, OFF, EC = sys.argv[1:6]; prev = sys.argv[7] if len(sys.argv) > 7 and sys.argv[6] == '--previous' else None
R2C = '41f7d1bb0c529e29824adf2a584d599605dda3c5'; U1238 = '1440a9d963ac'; ZN = 'NewMetacomp_G2_LP2B2_1_V2C_InterfaceDesign_20261129.zip'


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
# 1 unchanged R2 checker, then its union rebuilt in a namespace
r2 = os.path.join(R, 'scripts', 'g2', 'lp2b2v2b', 'lp2b2v2b_r2_protected.py'); tmp = out + '.r2_part.json'; assert not os.path.exists(tmp)
pr = subprocess.run([sys.executable, '-I', r2, R, tmp, BK, OFF, R2C], capture_output=True, text=True)
E = json.load(open(tmp, encoding='utf-8')); os.remove(tmp)
r2ok = E['pass'] and E['unionFiles'] == 1238 and E['unionManifestSHA256'].startswith(U1238)
ns = {'__name__': 'r3a'}; argv0 = sys.argv; sys.argv = ['x', R, out + '.r2_rebuild.json', BK, OFF, R2C]
try:
    exec(compile(open(r2, encoding='utf-8').read(), 'lp2b2v2b_r2_protected_rebuild', 'exec'), ns)
finally:
    sys.argv = argv0
os.remove(out + '.r2_rebuild.json'); u1238 = ns['union']; rebuilt = len(u1238) == 1238 and dig(u1238).startswith(U1238)
# 2 R3A outputs vs the archive record and both copies
AR = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r3a', 'post', 'R3A_ARCHIVE_RECORD.json'), encoding='utf-8'))
recOut = {k: v for k, v in AR['memberSHA256'].items() if k.startswith('outputs/')}
curOut = {**tree('outputs/g2_lp2b2_1_v2/interface_audit_v2c'), **tree('outputs/g2_lp2b2_1_v2/interface_v2c_software_controls')}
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
# 3 committed R3A evidence vs blobs at the evidence commit
roots = ['docs/research/G2_LP2B2_1_evidence/r3a', 'docs/research/G2_LP2B2_1_V2C_INTERFACE_MEMO_UA.md', 'matlab/g2/lp2b2v2c', 'scripts/g2/lp2b2v2c']
ls = subprocess.run(['git', '-C', R, 'ls-tree', '-r', '--name-only', EC, '--'] + roots, capture_output=True, text=True).stdout.split()
ev = {}; evOK = bool(ls)
for f in ls:
    b = subprocess.run(['git', '-C', R, 'show', f'{EC}:{f}'], capture_output=True).stdout; h = hashlib.sha256(b).hexdigest(); ev[f] = h
    p = os.path.join(R, *f.split('/')); evOK = evOK and os.path.isfile(p) and fsha(p) == h
overlap = sorted(set(curOut) & set(u1238)) + sorted(set(ev) & set(u1238))
union = dict(sorted({**u1238, **curOut, **ev}.items()))
res = {'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r3a', 'r2CheckerStdout': pr.stdout.strip(), 'r2CheckerPassUnion1238': r2ok, 'union1238Rebuilt': rebuilt,
       'r3aOutputs': len(curOut), 'r3aOutputsEqualArchiveRecord': okOut, 'archiveCopies': zc, 'r3aEvidenceCommit': EC, 'r3aEvidenceFiles': len(ev), 'r3aEvidenceEqualCommit': evOK,
       'overlapWithPreviouslyProtected': overlap, 'unionFiles': len(union), 'unionManifestSHA256': dig(union), 'unionFormula': '1238 (R2) + R3A outputs + committed R3A evidence',
       'goFiles': E['goFiles'], 'onlyHAttempted': E['onlyHAttempted'], 'offDeviceRemovable': E['offDeviceRemovable']}
res['pass'] = r2ok and rebuilt and okOut and all(e['pass'] for e in zc.values()) and evOK and not overlap and not E['goFiles'] and E['onlyHAttempted'] and E['offDeviceRemovable']
if prev:
    Pp = json.load(open(prev, encoding='utf-8')); res['previousUnionManifestSHA256'] = Pp['unionManifestSHA256']; res['unchangedSincePrevious'] = Pp['unionManifestSHA256'] == res['unionManifestSHA256']
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print('R2 checker', r2ok, '| 1238 rebuilt', rebuilt, '| R3A outputs', len(curOut), okOut, {k: v['pass'] for k, v in zc.items()}, '| R3A evidence', len(ev), evOK,
      '| overlap', len(overlap), '| union', len(union), res['unionManifestSHA256'][:12], '| GO', E['goFiles'], 'PASS' if res['pass'] else 'FAIL')
