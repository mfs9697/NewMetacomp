"""LP2-B2.1-WP3-PREP: ZERO-MESH self-test of the prospective corrected CAD-binding safeguard lp2b2w3_binding.py. No MATLAB, no CAD, no mesh, no
solver: every case is a read-only, in-memory copy of the actual committed-run E4CAD / E4 raw records (soft1 S11 fixture) and a FIXTURE input
contract written from the E4 readiness values. The fixture records are augmented in memory with the three identity fields the W3 arm records
will carry (caseId, armKind, envelope = the fixture envelope g2_lp2b2v2_envelope(T11, 15, 0, c1, 19.05, 1)); nothing on disk is modified.
Positive control: the actual E4CAD / E4 pair binds (PASS). This is INFORMATIVE for the prospective guard only and does NOT change the frozen R5B
supplement verdict (E4_HOLD), which stays the recorded result.
Negative controls (each must give HOLD with exactly the expected check among the failed ones): missing / altered CAD keys (both records),
mesh-only fields in the CAD record, missing / altered cad record and sub-arcs, missing / wrong / extra controls, wrong contract values,
altered geometry (envelope tip, parent polygon coordinates, mesh export bytes), changed parent hashes, incomplete or illegal profiler records.
usage: python -P lp2b2w3_binding_selftest.py <execRepo> <out.json>"""
import copy, hashlib, json, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lp2b2w3_binding as B
R, OUT = sys.argv[1:3]
P = lambda *a: os.path.join(R, *a); J = lambda p: json.load(open(p, encoding='utf-8'))
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
E = P('outputs', 'g2_lp2b2_1_v2', 'experiment_v2d_e4')
CA = J(os.path.join(E, 'E4CAD', 'ARM.json')); CK = J(os.path.join(E, 'E4CAD_driver', 'ARM_CALLS.json'))
MA = J(os.path.join(E, 'E4', 'ARM.json')); MK = J(os.path.join(E, 'E4_driver', 'ARM_CALLS.json')); MX = os.path.join(E, 'E4', 'export')
REF = 'outputs/g2_lp2b2_1_v2/interface_audit_v2c/S11_soft1'
tip = np.fromfile(os.path.join(MX, 'refPolyline.f64'), dtype='<f8').reshape((-1, 2), order='F')[-1].tolist()
env = {'tip_mm': tip, 'centre_mm': [152.4, 69.85], 'r1_mm': 15, 'r2_mm': 20.05, 'buffers_mm': [0, 1]}
MO = ['PDEToolboxVersion', 'channelHalfWidth_mm', 'controls', 'lipCADEdges', 'lipInteriorNodesPerSegment', 'lipMaxStationGap_mm', 'lipNodesPerBank', 'lipOffsetMaxDistance_mm',
      'lipPairs', 'lipStationMismatch_mm', 'nativeMeshingSeconds', 'nativeNodes', 'nativeT3', 'pairCollapseResidual_mm', 'pairStationResidual_mm', 'rimChord_mm', 'rimNodeCount',
      'rimRadius_mm', 'rimVertexMaxDeviation_mm', 'seedMaxDeviation_mm']
CF = ['Hmin_mm', 'Hmax_mm', 'Hgrad', 'lipHedge_mm', 'guideHface_mm', 'rimHedge_mm', 'tipGuideRadius_mm', 'tipGuideHface_mm', 'envelopeHface_mm', 'envelopeBuffer_mm', 'envelopeRadii_mm']
SOLVER = ['g2_m4b_sif_partial', 'g2_t6_elasticity', 'g2_t6_elasticity_phase', 'g2_sif_interaction', 'g2_sif_cod', 'g2_sif_cod_banks', 'g2_lp1_admit_state', 'g2_material_sif_on_mesh',
          'g2_trajectory_sif_on_mesh']
K0 = {'schema': 'NewMetacomp.G2.LP2B2_1.W3InputContract.fixture', 'cadSummaryFields': B.CAD13, 'subdivisionFields': B.SUB7, 'meshOnlySummaryFields': MO,
      'cadRecordFields': sorted(CA['v2d']['cad']), 'controlFields': CF,
      'plannedControls': {'Hmin_mm': 0.12, 'Hmax_mm': 6, 'Hgrad': 1.1, 'lipHedge_mm': 0.45, 'guideHface_mm': 1.5, 'rimHedge_mm': 0.3238466505609589, 'tipGuideRadius_mm': [],
                          'tipGuideHface_mm': 1.5, 'envelopeHface_mm': 1.5, 'envelopeBuffer_mm': [0, 1], 'envelopeRadii_mm': [15, 20.05]},
      'plannedSummary': {'ringHedge_mm': 1.75, 'holeHedge_mm': 0.31, 'seedSpacing_mm': 0.4, 'hface': {'rings': 1.5, 'envelope': 1.5}, 'cadFaces': 5,
                         'hedgeEdges.rings': [76, 76, 76], 'hedgeEdges.holes': [152, 152, 152]},
      'plannedMeshSummary': {'channelHalfWidth_mm': 0.02, 'rimRadius_mm': 3.3, 'rimChord_mm': 0.3238466505609589},
      'plannedSubdivision': {'ring': {'subArcs': [76, 76, 76]}, 'hole': {'subArcs': [152, 152, 152]}, 'breakpointMismatchMax_mm': 1e-12},
      'expectedAccounting': {'cad': {'generateMeshMethodCalls': 0, 'generateMeshRegexTotal': 0, 'decsg': 2, 'geometryFromEdges': 2, 'solverFunctions': 0, 'physicalSolves': 0},
                             'mesh': {'generateMeshMethodCalls': 1, 'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0}},
      'solverFunctions': SOLVER,
      'cases': {'S11soft1fixture': {'stateSHA256': '71deed2b8e742b2c20e3ef0bcd04f867636e325f00602fae480c50bf2419b5f0', 'envelope': env,
                                    'parentPolygons': {f'{k}{i}': {'path': f'{REF}/state{k.capitalize()}{i}.f64', 'sha256': fsha(P(*f'{REF}/state{k.capitalize()}{i}.f64'.split('/')))}
                                                       for k in ('ring', 'hole') for i in (1, 2, 3)}}}}
CASE = 'S11soft1fixture'
def aug(r, kind):
    r = copy.deepcopy(r); r.update({'caseId': CASE, 'armKind': kind, 'envelope': copy.deepcopy(env)}); return r
CA0, MA0 = aug(CA, 'CAD'), aug(MA, 'MESH')
tests = []
def run(name, expect, mutate=None, export=MX):
    K, ca, ck, ma, mk = copy.deepcopy(K0), copy.deepcopy(CA0), copy.deepcopy(CK), copy.deepcopy(MA0), copy.deepcopy(MK); ex = export
    if mutate:
        r = mutate(K, ca, ck, ma, mk)
        if isinstance(r, str):
            ex = r
    res = B.bind(K, CASE, ca, ck, ma, mk, ex, R)
    ok = (res['pass'] if expect is None else (not res['pass'] and expect in res['failed']))
    tests.append({'name': name, 'expected': 'PASS' if expect is None else f'HOLD:{expect}', 'failed': res['failed'], 'ok': bool(ok)})
cad = lambda r: r['v2d']; msh = lambda r: r['exterior']
run('P00_actualE4CADandE4bind', None)
run('P01_noExportFolder', None, export=None)
for k in B.CAD13:
    run(f'N_cadMissing_{k}', 'b01_schemaCad', lambda K, ca, ck, ma, mk, k=k: cad(ca)['summary'].pop(k))
    run(f'N_meshMissing_{k}', 'b02_schemaMesh', lambda K, ca, ck, ma, mk, k=k: msh(ma)['summary'].pop(k))
    run(f'N_meshAltered_{k}', 'b03_cad13', lambda K, ca, ck, ma, mk, k=k: msh(ma)['summary'].__setitem__(k, {'altered': True}))
for k in ('controls', 'channelHalfWidth_mm', 'rimRadius_mm', 'nativeT3'):
    run(f'N_cadHasMeshOnlyField_{k}', 'b01_schemaCad', lambda K, ca, ck, ma, mk, k=k: cad(ca)['summary'].__setitem__(k, msh(ma)['summary'][k]))
for k in ('channelHalfWidth_mm', 'rimChord_mm', 'lipPairs'):
    run(f'N_meshMissingMeshOnly_{k}', 'b02_schemaMesh', lambda K, ca, ck, ma, mk, k=k: msh(ma)['summary'].pop(k))
run('N_cadRecordMissing', 'b01_schemaCad', lambda K, ca, ck, ma, mk: cad(ca).pop('cad'))
run('N_cadRecordFieldMissing', 'b02_schemaMesh', lambda K, ca, ck, ma, mk: msh(ma)['cad'].pop('pieces'))
run('N_cadRecordAlteredFaceArea', 'b04_cadRecord', lambda K, ca, ck, ma, mk: msh(ma)['cad']['faceArea_mm2'].__setitem__(0, msh(ma)['cad']['faceArea_mm2'][0] + 1e-9))
run('N_cadRecordAlteredMinEdge', 'b04_cadRecord', lambda K, ca, ck, ma, mk: cad(ca)['cad'].__setitem__('minNewEdge_mm', 1.0))
for n in ('ringSubdivision', 'holeSubdivision'):
    run(f'N_{n}Missing', 'b01_schemaCad', lambda K, ca, ck, ma, mk, n=n: cad(ca).pop(n))
    for k in B.SUB7:
        run(f'N_{n}FieldMissing_{k}', 'b02_schemaMesh', lambda K, ca, ck, ma, mk, n=n, k=k: msh(ma)[n].pop(k))
    run(f'N_{n}SubArcsAltered', 'b05_subdivision', lambda K, ca, ck, ma, mk, n=n: (cad(ca)[n].__setitem__('subArcs', [76, 76, 77] if n[0] == 'r' else [152, 152, 151]),
                                                                                   msh(ma)[n].__setitem__('subArcs', [76, 76, 77] if n[0] == 'r' else [152, 152, 151])))
    run(f'N_{n}MatchesAltered', 'b05_subdivision', lambda K, ca, ck, ma, mk, n=n: msh(ma)[n]['matches'][0][0].__setitem__(0, -1))
    run(f'N_{n}ParentCoordinateAltered1e-9', 'b05_subdivision', lambda K, ca, ck, ma, mk, n=n: msh(ma)[n]['parentOrdered'][0][3].__setitem__(0, msh(ma)[n]['parentOrdered'][0][3][0] + 1e-9))
    run(f'N_{n}ParentAlteredBothRecords', 'b08_parents', lambda K, ca, ck, ma, mk, n=n: [x[n]['parentOrdered'][1][5].__setitem__(1, x[n]['parentOrdered'][1][5][1] + 1e-9) for x in (cad(ca), msh(ma))])
    run(f'N_{n}MismatchAboveBound', 'b05_subdivision', lambda K, ca, ck, ma, mk, n=n: [x[n].__setitem__('breakpointMismatch_mm', [2e-12, 0, 0]) for x in (cad(ca), msh(ma))])
run('N_meshControlsMissing', 'b02_schemaMesh', lambda K, ca, ck, ma, mk: msh(ma)['summary'].pop('controls'))
for k in CF:
    run(f'N_controlMissing_{k}', 'b06_controls', lambda K, ca, ck, ma, mk, k=k: msh(ma)['summary']['controls'].pop(k))
    run(f'N_controlAltered_{k}', 'b06_controls', lambda K, ca, ck, ma, mk, k=k: msh(ma)['summary']['controls'].__setitem__(k, 'altered'))
run('N_controlExtra', 'b06_controls', lambda K, ca, ck, ma, mk: msh(ma)['summary']['controls'].__setitem__('Hgrad2', 1.1))
run('N_contractHgrad1p12', 'b06_controls', lambda K, ca, ck, ma, mk: K['plannedControls'].__setitem__('Hgrad', 1.12))
run('N_contractRingHedge1p5745', 'b07_plannedSummary', lambda K, ca, ck, ma, mk: K['plannedSummary'].__setitem__('ringHedge_mm', 1.5745))
run('N_contractSeedSpacing0p45', 'b07_plannedSummary', lambda K, ca, ck, ma, mk: K['plannedSummary'].__setitem__('seedSpacing_mm', 0.45))
run('N_contractChannel0p03', 'b07_plannedSummary', lambda K, ca, ck, ma, mk: K['plannedMeshSummary'].__setitem__('channelHalfWidth_mm', 0.03))
run('N_bothHoleHedgeAltered', 'b07_plannedSummary', lambda K, ca, ck, ma, mk: [x['summary'].__setitem__('holeHedge_mm', 0.2327) for x in (cad(ca), msh(ma))])
run('N_contractFieldListAltered', 'contract', lambda K, ca, ck, ma, mk: K['cadSummaryFields'].pop())
run('N_contractUnknownCase', 'contract', lambda K, ca, ck, ma, mk: K['cases'].pop(CASE))
run('N_parentHashChanged', 'b08_parents', lambda K, ca, ck, ma, mk: K['cases'][CASE]['parentPolygons']['hole2'].__setitem__('sha256', '0' * 64))
run('N_parentPathMissing', 'b08_parents', lambda K, ca, ck, ma, mk: K['cases'][CASE]['parentPolygons']['ring3'].__setitem__('path', REF + '/absent.f64'))
run('N_parentSwappedRing1Ring2', 'b08_parents', lambda K, ca, ck, ma, mk: K['cases'][CASE]['parentPolygons'].update(
    {'ring1': K['cases'][CASE]['parentPolygons']['ring2'], 'ring2': K['cases'][CASE]['parentPolygons']['ring1']}))
tmp = tempfile.mkdtemp(prefix='w3b_')
for n in os.listdir(MX):
    open(os.path.join(tmp, n), 'wb').write(open(os.path.join(MX, n), 'rb').read())
b = bytearray(open(os.path.join(tmp, 'parentHole3.f64'), 'rb').read()); b[0] ^= 1; open(os.path.join(tmp, 'parentHole3.f64'), 'wb').write(bytes(b))
run('N_meshExportParentBytesAltered', 'b08_parents', lambda K, ca, ck, ma, mk: tmp)
run('N_envelopeTipAltered', 'b09_envelope', lambda K, ca, ck, ma, mk: ma['envelope']['tip_mm'].__setitem__(0, ma['envelope']['tip_mm'][0] + 1e-12))
run('N_envelopeMissingCad', 'b09_envelope', lambda K, ca, ck, ma, mk: ca.pop('envelope'))
run('N_envelopeR2Altered', 'b09_envelope', lambda K, ca, ck, ma, mk: K['cases'][CASE]['envelope'].__setitem__('r2_mm', 21.05))
run('N_identityWrongCase', 'b10_identity', lambda K, ca, ck, ma, mk: ma.__setitem__('caseId', 'soft2'))
run('N_identityWrongState', 'b10_identity', lambda K, ca, ck, ma, mk: ca.__setitem__('stateSHA256', '77f0916d' + '0' * 56))
run('N_identityArmKindsSwapped', 'b10_identity', lambda K, ca, ck, ma, mk: (ca.__setitem__('armKind', 'MESH'), ma.__setitem__('armKind', 'CAD')))
for k in B.ACC_KEYS:
    run(f'N_cadAccountingMissing_{k}', 'b11_accountingCad', lambda K, ca, ck, ma, mk, k=k: ck.pop(k))
    run(f'N_meshAccountingMissing_{k}', 'b12_accountingMesh', lambda K, ca, ck, ma, mk, k=k: mk.pop(k))
run('N_cadRowsEmpty', 'b11_accountingCad', lambda K, ca, ck, ma, mk: ck.__setitem__('rows', []))
run('N_cadIllegalGenerateMesh', 'b11_accountingCad', lambda K, ca, ck, ma, mk: (ck.__setitem__('generateMeshMethodCalls', 1), ck['rows'].append(
    {'FunctionName': 'EquationModel.generateMesh', 'FileName': 'x/+pde/@EquationModel/generateMesh.m', 'Type': 'M-function', 'NumCalls': 1})))
run('N_cadHiddenGenerateMeshRow', 'b11_accountingCad', lambda K, ca, ck, ma, mk: ck['rows'].append({'FunctionName': 'getValidLocalSizes', 'FileName': 'generateMesh.m>getValidLocalSizes', 'Type': 'subfunction', 'NumCalls': 1}))
run('N_cadSolverCall', 'b11_accountingCad', lambda K, ca, ck, ma, mk: (ck.__setitem__('solverFunctions', 1), ck['rows'].append({'FunctionName': 'g2_t6_elasticity', 'FileName': 'x', 'Type': 'M-function', 'NumCalls': 1})))
run('N_cadSolverRowOnly', 'b11_accountingCad', lambda K, ca, ck, ma, mk: ck['rows'].append({'FunctionName': 'g2_sif_interaction', 'FileName': 'x', 'Type': 'M-function', 'NumCalls': 1}))
run('N_cadDecsgCountWrong', 'b11_accountingCad', lambda K, ca, ck, ma, mk: ck.__setitem__('decsg', 3))
run('N_cadException', 'b11_accountingCad', lambda K, ca, ck, ma, mk: ck.__setitem__('exception', 'G2KB:Vendor: x'))
run('N_meshTwoGenerations', 'b12_accountingMesh', lambda K, ca, ck, ma, mk: mk.__setitem__('generateMeshMethodCalls', 2))
run('N_meshMethodRowCalls2', 'b12_accountingMesh', lambda K, ca, ck, ma, mk: [r.__setitem__('NumCalls', 2) for r in mk['rows'] if r['FunctionName'] == 'EquationModel.generateMesh'])
run('N_meshRegexNotReconciled', 'b12_accountingMesh', lambda K, ca, ck, ma, mk: mk.__setitem__('generateMeshRegexTotal', mk['generateMeshRegexTotal'] + 1))
run('N_meshSolverCall', 'b12_accountingMesh', lambda K, ca, ck, ma, mk: (mk.__setitem__('physicalSolves', 1), mk.__setitem__('solverFunctions', 1)))
run('N_meshRowMissingField', 'b12_accountingMesh', lambda K, ca, ck, ma, mk: mk['rows'][0].pop('NumCalls'))
ok = all(t['ok'] for t in tests)
res = {'schema': 'NewMetacomp.G2.LP2B2_1.W3CadBindingSelftest.v1', 'zeroMesh': True, 'matlab': 0, 'tests': len(tests), 'passed': sum(t['ok'] for t in tests),
       'positive': [t for t in tests if t['expected'] == 'PASS'], 'failedTests': [t for t in tests if not t['ok']], 'results': tests,
       'inputsSHA256': {'E4CAD/ARM.json': fsha(os.path.join(E, 'E4CAD', 'ARM.json')), 'E4/ARM.json': fsha(os.path.join(E, 'E4', 'ARM.json')),
                        'E4CAD_driver/ARM_CALLS.json': fsha(os.path.join(E, 'E4CAD_driver', 'ARM_CALLS.json')), 'E4_driver/ARM_CALLS.json': fsha(os.path.join(E, 'E4_driver', 'ARM_CALLS.json'))},
       'bindingSHA256': fsha(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lp2b2w3_binding.py')),
       'note': 'positive control on the actual E4 pair is informative for the prospective guard; the frozen R5B supplement verdict E4_HOLD is unchanged', 'pass': ok}
for n in os.listdir(tmp):
    os.remove(os.path.join(tmp, n))
os.rmdir(tmp)
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('W3 BINDING SELFTEST', f"{res['passed']}/{res['tests']}", 'PASS' if ok else 'FAIL', [t['name'] for t in res['failedTests']])
