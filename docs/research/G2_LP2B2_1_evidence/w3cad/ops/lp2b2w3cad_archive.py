"""LP2-B2.1-WP3-CAD: two-device archive NewMetacomp_G2_LP2B2_1_WP3CAD_20261201.zip (deterministic ZIP) with every file under
outputs/g2_lp2b2_1_w3/campaign (release, checks incl. the preserved H prestart refusal, gates, drivers, logs, cad arm/driver folders,
verdicts, CAD_ACCEPTANCE.json, figures, final guard) and the raw (unsanitized) WP3-CAD session records under raw/w3cad/..., plus
MANIFEST.sha256; copied to the local backup and the removable drive, both copies re-read member by member, record written.
Derived from scripts/g2/lp2b2w3/lp2b2w3a_archive.py (unchanged; only the member set, the name and the temp location differ); written after
the four CAD arms (reporting helper, not part of the execution manifest); never overwrites an existing archive.
usage: python -I lp2b2w3cad_archive.py <execRepo> <rawDir> <localBackupDir> <offDeviceDir> <tmpDir> <record.json>"""
import hashlib, json, os, shutil, sys, zipfile
R, RAW, BK, OFF, TMP, OUT = sys.argv[1:7]; ZN = 'NewMetacomp_G2_LP2B2_1_WP3CAD_20261201.zip'
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
assert not os.path.exists(OUT), OUT
mem = {}
for d, _, fs in os.walk(os.path.join(R, 'outputs', 'g2_lp2b2_1_w3', 'campaign')):
    for n in fs:
        p = os.path.join(d, n); mem[os.path.relpath(p, R).replace('\\', '/')] = p
for n in sorted(os.listdir(RAW)):
    p = os.path.join(RAW, n)
    if os.path.isfile(p):
        mem[f'raw/w3cad/{n}'] = p
sha = {k: fsha(p) for k, p in mem.items()}; man = ''.join(f'{v}  {k}\n' for k, v in sorted(sha.items())).encode()
tmp = os.path.join(TMP, ZN); assert not os.path.exists(tmp)
with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as Z:
    for k in sorted(mem):
        zi = zipfile.ZipInfo(k, (2026, 12, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; Z.writestr(zi, open(mem[k], 'rb').read())
    zi = zipfile.ZipInfo('MANIFEST.sha256', (2026, 12, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; Z.writestr(zi, man)
zs = fsha(tmp); cp = {}
for t_, d in (('local', BK), ('offDevice', OFF)):
    dst = os.path.join(d, ZN); assert not os.path.exists(dst), dst
    shutil.copyfile(tmp, dst)
    with zipfile.ZipFile(dst) as Z:
        ok = all(hashlib.sha256(Z.read(k)).hexdigest() == v for k, v in sha.items()) and hashlib.sha256(Z.read('MANIFEST.sha256')).hexdigest() == hashlib.sha256(man).hexdigest()
    cp[t_] = {'sha256': fsha(dst), 'membersVerified': ok}
os.remove(tmp)
rec = {'schema': 'NewMetacomp.G2.LP2B1EQ.ArchiveRecord.v1', 'archive': ZN, 'sha256': zs, 'bytes': os.path.getsize(os.path.join(BK, ZN)), 'members': len(mem) + 1,
       'outputFiles': sum(k.startswith('outputs/') for k in mem), 'rawFiles': sum(k.startswith('raw/') for k in mem), 'manifestSHA256': hashlib.sha256(man).hexdigest(),
       'memberSHA256': dict(sorted(sha.items())), 'copies': cp, 'localCopyVerified': cp['local']['sha256'] == zs and cp['local']['membersVerified'],
       'offDeviceCopyVerified': cp['offDevice']['sha256'] == zs and cp['offDevice']['membersVerified']}
rec['pass'] = rec['localCopyVerified'] and rec['offDeviceCopyVerified']
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(rec, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1); print('ARCHIVE', ZN, zs, rec['members'], 'PASS' if rec['pass'] else 'FAIL')
