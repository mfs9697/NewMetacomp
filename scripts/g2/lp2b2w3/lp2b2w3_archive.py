"""LP2-B2.1-WP2-R6 / WP3-PREP: build the two-device archive NewMetacomp_G2_LP2B2_1_WP3Prep_20261201.zip (deterministic ZIP: sorted members, fixed
timestamps, deflate) with every file under outputs/g2_lp2b2_1_w3 (exec clone) and the raw (unsanitized) R6 / W3 session records from the
scratch folders under raw/<r6|w3>/..., plus MANIFEST.sha256; copy it to the local backup and the removable drive, re-read both copies member by
member and write the archive record. Existing archives are never overwritten.
usage: python -I lp2b2w3_archive.py <execRepo> <rawR6Dir> <rawW3Dir> <localBackupDir> <offDeviceDir> <record.json>"""
import hashlib, json, os, shutil, sys, zipfile
R, RR6, RW3, BK, OFF, OUT = sys.argv[1:7]; ZN = 'NewMetacomp_G2_LP2B2_1_WP3Prep_20261201.zip'
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
mem = {}
for d, _, fs in os.walk(os.path.join(R, 'outputs', 'g2_lp2b2_1_w3')):
    for n in fs:
        p = os.path.join(d, n); mem[os.path.relpath(p, R).replace('\\', '/')] = p
for tag, root in (('r6', RR6), ('w3', RW3)):
    for n in sorted(os.listdir(root)):
        p = os.path.join(root, n)
        if os.path.isfile(p):
            mem[f'raw/{tag}/{n}'] = p
sha = {k: fsha(p) for k, p in mem.items()}; man = ''.join(f'{v}  {k}\n' for k, v in sorted(sha.items())).encode()
tmp = os.path.join(os.path.dirname(os.path.abspath(OUT)), ZN); assert not os.path.exists(tmp)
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
json.dump(rec, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1); print('ARCHIVE', ZN, zs, rec['members'], 'PASS' if rec['pass'] else 'FAIL')
