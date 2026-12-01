"""LP2-B2.1-WP2-R6 / WP3-PREP: two-device archive verification against RECORDED pins (read-only).
Every archive of the R5B final archive record (6 relevant + 22 inherited = 28) must be present on the local backup AND on the removable drive,
both copies with SHA-256 equal to the value recorded in R5B_ARCHIVES_FINAL.json (not merely equal to each other). Optional extra pins
(name=sha256, e.g. a new WP3 archive) are checked the same way. The removable drive must be Windows drive type 2; its free bytes are reported.
usage: python -I lp2b2w3_archives.py <execRepo> <localBackupDir> <offDeviceDir> <out.json> [name=sha256 ...]"""
import ctypes, hashlib, json, os, sys
R, BK, OFF, OUT = sys.argv[1:5]; EXTRA = dict(a.split('=', 1) for a in sys.argv[5:])


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


REC = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r5b', 'final', 'R5B_ARCHIVES_FINAL.json'), encoding='utf-8'))
pins = {k: v['local']['sha256'] for k, v in REC['relevant'].items()}; pins.update({k: v['local'] for k, v in REC['inherited'].items()})
assert all(REC['relevant'][k]['offDevice']['sha256'] == pins[k] for k in REC['relevant']) and all(REC['inherited'][k]['offDevice'] == pins[k] for k in REC['inherited'])
nRecorded = len(pins); pins.update(EXTRA)
res = {}
for n, h in sorted(pins.items()):
    e = {'pin': h}
    for tag, d in (('local', BK), ('offDevice', OFF)):
        p = os.path.join(d, n); e[tag] = fsha(p) if os.path.isfile(p) else None
    e['pass'] = e['local'] == h and e['offDevice'] == h; res[n] = e
drv = os.path.splitdrive(os.path.abspath(OFF))[0] + '\\'
dt = ctypes.windll.kernel32.GetDriveTypeW(drv); fb = ctypes.c_ulonglong(0)
ctypes.windll.kernel32.GetDiskFreeSpaceExW(drv, None, None, ctypes.byref(fb))
ok = all(e['pass'] for e in res.values()) and nRecorded == 28 and dt == 2
out = {'schema': 'NewMetacomp.G2.LP2B2_1.ArchivePins.w3', 'recordedArchives': nRecorded, 'extraArchives': sorted(EXTRA), 'archives': res,
       'failed': sorted(n for n, e in res.items() if not e['pass']), 'offDeviceDriveType': dt, 'offDeviceFreeBytes': fb.value, 'pass': ok}
assert not os.path.exists(OUT), OUT
json.dump(out, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print('ARCHIVES', len(res), 'PASS' if ok else 'FAIL', out['failed'], 'drive type', dt, 'free', fb.value)
