"""LP2-B1-S11 WP0: verify archive copies on the local backup and the removable drive (read-only; backup paths are arguments).
1. The six relevant archives (LP2-A3 records, LP2-B1 geometry, LP2-B1-EQ readiness and campaign, LP2-B1-S10 readiness and campaign):
   both copies present, identical, SHA-256 = pin; where a committed archive record exists, member count and every member SHA-256
   (MANIFEST.sha256 checked against the record's manifestSHA256).
2. Every other NewMetacomp_G2_*.zip found in the local backup (earlier inherited archives): an identical copy on the removable drive.
3. The removable drive is a removable drive (Windows drive type 2) and its free capacity is reported.
usage: python -I lp2b1s11_archives.py <execRepo> <localBackupDir> <offDeviceDir> <out.json>"""
import ctypes, hashlib, json, os, sys, zipfile
R, BK, OFF, out = sys.argv[1:5]


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


REL = {
    'NewMetacomp_G2_LP2A3_Records_20261126.zip': ('e089d749737f6c5259e6ad391c785b6ac222a636ca4716aaefbbde2fd5186dc6', None),
    'NewMetacomp_G2_LP2B1_Geometry_20261126.zip': ('5a5a4179c987d04dcf14cf3d2552b8f9f1d9c370c370b0a6bd6c930748bbbd42', None),
    'NewMetacomp_G2_LP2B1EQ_Readiness_20261126.zip': ('2187ec2cbb36fb7d1e8fb311ef41fa918e9822a6277f3a6d98dbcf97e6867c24', None),
    'NewMetacomp_G2_LP2B1EQ_Campaign_20261127.zip': ('1d739f80fe77597e3749de7e939abf8f572bc48f27bb703c28d02f94634d6e8a',
                                                     'docs/research/G2_LP2B1EQ_evidence/campaign/post/LP2B1EQ_CAMPAIGN_ARCHIVE_RECORD.json'),
    'NewMetacomp_G2_LP2B1S10_Readiness_20261127.zip': ('c21ead0996f6e29d83c1b2b0c14ce530ce1c5dff727d487125a49fad7cb42e37',
                                                       'docs/research/G2_LP2B1S10_evidence/closure/LP2B1S10_ARCHIVE_RECORD.json'),
    'NewMetacomp_G2_LP2B1S10_Campaign_20261128.zip': ('78a17e5bce134ac14ea5babb1facb3c08ee424da3221bb78c1b081472ceae966',
                                                      'docs/research/G2_LP2B1S10_evidence/campaign/post/LP2B1S10_CAMPAIGN_ARCHIVE_RECORD.json'),
}
res = {'schema': 'NewMetacomp.G2.LP2B1S11.ArchiveCopies.v1', 'relevant': {}, 'inherited': {}}
for name, (exp, recp) in REL.items():
    rec = json.load(open(os.path.join(R, *recp.split('/')), encoding='utf-8')) if recp else None
    r = {}
    for tag, d in (('local', BK), ('offDevice', OFF)):
        p = os.path.join(d, name); c = {'present': os.path.isfile(p)}
        if c['present']:
            c['sha256'] = fsha(p); c['bytes'] = os.path.getsize(p)
            if rec and 'memberSHA256' in rec:
                with zipfile.ZipFile(p) as z:
                    ms = {i.filename: hashlib.sha256(z.read(i)).hexdigest() for i in z.infolist() if not i.is_dir()}
                c['members'] = len(ms); man = ms.pop('MANIFEST.sha256', None)
                c['manifestMemberOK'] = man == rec.get('manifestSHA256')
                c['membersEqualRecord'] = ms == rec['memberSHA256'] and c['manifestMemberOK']
        r[tag] = c
    shas = {r[t].get('sha256') for t in ('local', 'offDevice')}
    r['pass'] = all(r[t]['present'] for t in ('local', 'offDevice')) and shas == {exp}
    if rec:
        r['recordSHA256'] = rec['sha256']; r['recordMembers'] = rec['members']
        r['pass'] = r['pass'] and rec['sha256'] == exp and ('memberSHA256' not in rec or all(r[t].get('membersEqualRecord') and r[t]['members'] == rec['members'] for t in ('local', 'offDevice')))
    res['relevant'][name] = r
for name in sorted(os.listdir(BK)):
    if name.startswith('NewMetacomp_G2_') and name.endswith('.zip') and name not in REL:
        a, b = os.path.join(BK, name), os.path.join(OFF, name)
        res['inherited'][name] = {'local': fsha(a), 'offDevice': fsha(b) if os.path.isfile(b) else None}
        res['inherited'][name]['pass'] = res['inherited'][name]['local'] == res['inherited'][name]['offDevice']
drive = os.path.splitdrive(os.path.abspath(OFF))[0] + '\\'
free = ctypes.c_ulonglong(0); ctypes.windll.kernel32.GetDiskFreeSpaceExW(ctypes.c_wchar_p(drive), None, None, ctypes.pointer(free))
res['offDeviceDriveType'] = ctypes.windll.kernel32.GetDriveTypeW(drive); res['offDeviceFreeBytes'] = free.value
res['pass'] = all(v['pass'] for v in res['relevant'].values()) and all(v['pass'] for v in res['inherited'].values()) and res['offDeviceDriveType'] == 2
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
for k, v in res['relevant'].items():
    print('REL', k, v['pass'], v['local'].get('sha256', '')[:12], v.get('recordMembers', ''))
for k, v in res['inherited'].items():
    print('INH', k, v['pass'], v['local'][:12])
print('ARCHIVES', 'PASS' if res['pass'] else 'FAIL', 'removable', res['offDeviceDriveType'] == 2, 'freeBytes', res['offDeviceFreeBytes'])
