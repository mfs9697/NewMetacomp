"""LP2-B2.1-WP2-R6: read-only availability record of the E4 mesh and its provenance for the FUTURE fixed-geometry physical-equivalence study
(WP4, not authorized). No solve, no MATLAB, no mesh generation; array integrity only (indices, counts, signed areas).
 1 E4 arm files: ARM.json, ARM_ARRAYS.mat (= arraysFileSHA256 of the arm record), the 21 raw exports of RAW_INDEX.json with their shapes,
   PARENT_PINS.json; every one equal to the member hash of the R5B archive record (63b48243...)
 2 the same members read from BOTH archive copies (local backup and removable drive) are byte-identical to the exec files
 3 array integrity: T3 / T6 indices in range, every T3 signed area > 0, straight-sided T6 (mid-side nodes at edge midpoints <= 1e-9 mm),
   nodalQ length = T6 nodes, bank rows inside T6, owner in {0,1,2,3}, counts equal to the arm record (T3 29182, T6 nodes 59486)
 4 geometry identity with the accepted parent: E4 crackPolyline = refPolyline (the parent S11 soft1 polyline) bitwise; parent ring and hole
   exports byte-identical to the protected R3A exports S11_soft1/stateRing1..3, stateHole1..3; the parent STATE / MESH / PHASE / SOLUTION /
   TERMINAL files present with the pins of the frozen record (S12_CANDIDATES.json, soft1)
usage: python -P lp2b2w3_r6_e4_availability.py <execRepo> <localBackupDir> <offDeviceDir> <out.json>"""
import hashlib, json, os, sys, zipfile
import numpy as np
R, BK, OFF, OUT = sys.argv[1:5]
P = lambda *a: os.path.join(R, *a)
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None
J = lambda p: json.load(open(p, encoding='utf-8'))
AR = J(P('docs', 'research', 'G2_LP2B2_1_evidence', 'r5b', 'post', 'R5B_ARCHIVE_RECORD.json')); ZN = AR['archive']
base = 'outputs/g2_lp2b2_1_v2/experiment_v2d_e4/E4/'; AD = P(*base.split('/'))
A = J(os.path.join(AD, 'ARM.json')); IX = J(os.path.join(AD, 'export', 'RAW_INDEX.json'))
files = [base + 'ARM.json', base + 'ARM_ARRAYS.mat', base + 'export/RAW_INDEX.json', base + 'export/PARENT_PINS.json'] + [base + 'export/' + x['file'] for x in IX]
c = {}; sha = {f: fsha(P(*f.split('/'))) for f in files}
c['armFilesPresent'] = all(sha.values()) and len(IX) == 21
c['arraysMatEqualsArmRecord'] = sha[base + 'ARM_ARRAYS.mat'] == A.get('arraysFileSHA256')
c['armFilesEqualArchiveRecord'] = all(AR['memberSHA256'].get(f) == h for f, h in sha.items())
zc = {}
for tag, d in (('local', BK), ('offDevice', OFF)):
    z = os.path.join(d, ZN); e = {'present': os.path.isfile(z)}
    if e['present']:
        e['sha256'] = fsha(z)
        with zipfile.ZipFile(z) as Z:
            names = set(Z.namelist()); e['membersEqualExec'] = all(f in names and hashlib.sha256(Z.read(f)).hexdigest() == sha[f] for f in files)
        e['pass'] = e['sha256'] == AR['sha256'] and e['membersEqualExec']
    else:
        e['pass'] = False
    zc[tag] = e
c['bothArchiveCopiesHoldIdenticalMembers'] = all(e['pass'] for e in zc.values())
I = {x['file'][:-4]: x for x in IX}
rd = lambda n: np.fromfile(os.path.join(AD, 'export', n + '.f64'), dtype='<f8').reshape([int(s) for s in I[n]['shape']], order='F')
X3 = rd('X3'); T3 = rd('T3').astype(np.int64) - 1; X6 = rd('X6'); T6 = rd('T6').astype(np.int64) - 1; own = rd('owner').ravel(); q = rd('nodalQ').ravel()
ub = rd('upperBankT6').ravel().astype(np.int64) - 1; lb = rd('lowerBankT6').ravel().astype(np.int64) - 1
Pt = X3[T3]; ar = 0.5 * ((Pt[:, 1, 0] - Pt[:, 0, 0]) * (Pt[:, 2, 1] - Pt[:, 0, 1]) - (Pt[:, 2, 0] - Pt[:, 0, 0]) * (Pt[:, 1, 1] - Pt[:, 0, 1]))
Q6 = X6[T6]; mid = max(float(np.abs(Q6[:, 3 + k] - 0.5 * (Q6[:, k] + Q6[:, (k + 1) % 3])).max()) for k in range(3))
integ = {'T3': int(T3.shape[0]), 'X3': int(X3.shape[0]), 'T6nodes': int(X6.shape[0]), 'minSignedArea_mm2': float(ar.min()), 'meshArea_mm2': float(ar.sum()),
         'maxMidsideOffset_mm': mid, 'owners': sorted(int(v) for v in np.unique(own)), 'bankNodes': [int(ub.size), int(lb.size)],
         'cornerNodesOfT6EqualT3': bool(np.array_equal(X6[T6[:, :3]], X3[T3]))}
c['arrayIntegrity'] = (T3.min() >= 0 and T3.max() < X3.shape[0] and T6.min() >= 0 and T6.max() < X6.shape[0] and ar.min() > 0 and mid <= 1e-9 and q.size == X6.shape[0]
                       and set(integ['owners']) <= {0, 1, 2, 3} and ub.max() < X6.shape[0] and lb.max() < X6.shape[0] and integ['T3'] == A['T3'] == 29182 and integ['T6nodes'] == A['T6nodes'] == 59486
                       and integ['cornerNodesOfT6EqualT3'])
xr = lambda n: open(os.path.join(AD, 'export', n + '.f64'), 'rb').read()
c['crackPolylineEqualsParentBitwise'] = xr('crackPolyline') == xr('refPolyline') and I['crackPolyline']['shape'] == I['refPolyline']['shape'] == [13, 2]
REF = P('outputs', 'g2_lp2b2_1_v2', 'interface_audit_v2c', 'S11_soft1')
c['parentPolygonsEqualProtectedExports'] = all(xr(f'parentRing{k}') == open(os.path.join(REF, f'stateRing{k}.f64'), 'rb').read() and xr(f'parentHole{k}') == open(os.path.join(REF, f'stateHole{k}.f64'), 'rb').read() for k in (1, 2, 3))
F = J(P('outputs', 'g2_lp2b2_1_v1', 'wp0_freeze_v1', 'S12_CANDIDATES.json'))['cases']['soft1']; d = os.path.dirname(F['stateFile'])
par = {'STATE': (F['stateFile'], F['stateSHA256']), 'TERMINAL': (F['terminalFile'], F['terminalSHA256'])}
for k, h in F['linkedSHA256'].items():
    par[k] = (d + '/' + k + '.mat', h)
parent = {k: {'path': p, 'pin': h, 'sha256': fsha(P(*p.split('/')))} for k, (p, h) in par.items()}
c['parentFilesPresentWithPins'] = all(v['sha256'] == v['pin'].lower() for v in parent.values()) and A.get('stateSHA256', '').lower() == F['stateSHA256']
ok = all(c.values())
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E4MeshAvailability.r6', 'pass': ok, 'checks': c, 'failed': [k for k, v in c.items() if not v],
       'e4': {'files': sha, 'canonicalSHA256': A.get('canonicalSHA256'), 'metadataSHA256': A.get('metadataSHA256'), 'arraysFileSHA256': A.get('arraysFileSHA256'),
              'archive': {'name': ZN, 'sha256': AR['sha256'], 'copies': zc}, 'integrity': integ},
       'parentS11soft1': parent, 'purpose': 'future WP4 fixed-geometry equivalence (E4 mesh vs accepted soft1 S11 mesh); NOT authorized here; no solve performed',
       'noComputation': {'matlab': 0, 'meshes': 0, 'solves': 0}}
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print('R6 E4 AVAILABILITY', 'PASS' if ok else 'FAIL', res['failed'], integ)
