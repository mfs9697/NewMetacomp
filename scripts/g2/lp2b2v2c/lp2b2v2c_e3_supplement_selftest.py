"""Zero-mesh controls of lp2b2v2c_e3_supplement.py (temporary folder; no MATLAB, no CAD, no mesh; read-only on the repository). The synthetic E3
record uses the REAL historical E2 exterior summary with Hgrad 1.10 and a real verifier record of the accepted S11 soft1 arrays. Positive: E3_PASS.
Negatives: pinned verdict HOLD; an extra / a missing check name; checkNamesEqualReadiness false; one applicable false; MATLAB overall interface false with
true booleans; Python overall false; phase map false; interface error 2e-12; audit overall false with true booleans; audit failed list non-empty; ratio
1.85; min angle 19.9; T3 40001; block difference 1e-8; one integration domain false; protection digest different; an extra E3 folder; Hmax differs
from E2; Hgrad 1.12; Hface differs; CAD edges differ; two generateMesh method rows; method row of type subfunction; regex total inconsistent; solver 1.
usage: python -P lp2b2v2c_e3_supplement_selftest.py <repo> <supplementScript> <verify.json> <out.json>"""
import copy, json, os, shutil, subprocess, sys, tempfile
REPO, SUP, VJ, OUT = sys.argv[1:5]
tmp = tempfile.mkdtemp(prefix='v2ce3s_'); rr = os.path.join(tmp, 'repo')
for rel in ('matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_E3_READINESS.json', 'outputs/g2_lp2b2_1_v2/experiment_v2c/E2/ARM.json'):
    d = os.path.join(rr, *rel.split('/')); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copyfile(os.path.join(REPO, *rel.split('/')), d)
RD = json.load(open(os.path.join(rr, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_E3_READINESS.json'), encoding='utf-8')); E2 = json.load(open(os.path.join(rr, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2c', 'E2', 'ARM.json'), encoding='utf-8'))
V0 = json.load(open(VJ, encoding='utf-8')); assert V0['pass']
U = '271861c230bcb41f138b0bd2ff211ea1db1869da5c4556033c4d28b083eb9126'
ck = {n: True for n in RD['e2']['applicable64']}; ck.update({n: False for n in RD['e2']['informative64']})
s3 = copy.deepcopy(E2['exterior']['summary']); s3['controls']['Hgrad'] = 1.1
A0 = {'arm': 'E3', 'T3': 33600, 'checks': ck, 'checkNamesEqualReadiness': True, 'independent': {'maxNeighborRatio': 1.72, 'violations': 0, 'minAngle_deg': 22.4},
      'interface': {'checks': V0['checks'], 'failed': [], 'pass': True, 'phaseMapPass': True, 'info': {'maxComponentDiff_mm': [1e-14, 2e-14, 2e-14], 'bitwise': [False, False, False]}},
      'exterior': {'summary': s3}}
K0 = {'generateMeshMethodCalls': 1, 'generateMeshMethodRows': 'EquationModel.generateMesh', 'generateMeshRegexTotal': 6, 'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0,
      'rows': [{'FunctionName': 'EquationModel.generateMesh', 'Type': 'M-function', 'NumCalls': 1}, {'FunctionName': 'EquationModel.generateMesh>getValidLocalSizes', 'Type': 'M-nested-function', 'NumCalls': 3},
               {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic', 'Type': 'M-function', 'NumCalls': 1}, {'FunctionName': 'FESolverUtilities.generateMeshFacettedAnalytic>projectEdgeNodesToCurves', 'Type': 'M-subfunction', 'NumCalls': 1}]}
AU0 = {'pass': True, 'failed': [], 'checks': {n: True for n in RD['e2']['auditHard']}, 'info': {'quality': {'T3': 33600, 'minAngle_deg': 22.4, 'maxNeighborRatio': 1.72},
       'block': {'localMaxDiff_mm': 0.0}, 'integration': {k: {'pass': True} for k in ('1.0', '1.6', '2.4', '2.6')}}}
PR0 = {'pass': True, 'unionFiles': 1617, 'unionManifestSHA256': U, 'experimentE3Folders': ['E3', 'E3_driver']}
res = {}
def run(name, A=None, K=None, V=None, AU=None, PR=None, pinned='E3_PASS', expect='E3_HOLD'):
    d = os.path.join(tmp, name); ad = os.path.join(d, 'a'); dd = os.path.join(d, 'd'); os.makedirs(ad); os.makedirs(dd)
    json.dump(A if A is not None else A0, open(os.path.join(ad, 'ARM.json'), 'w')); json.dump(K if K is not None else K0, open(os.path.join(dd, 'ARM_CALLS.json'), 'w'))
    f = {}
    for k, v in (('p', {'verdict': pinned}), ('v', V if V is not None else V0), ('au', AU if AU is not None else AU0), ('pr', PR if PR is not None else PR0)):
        f[k] = os.path.join(d, k + '.json'); json.dump(v, open(f[k], 'w'))
    out = os.path.join(d, 'o.json'); p = subprocess.run([sys.executable, '-I', SUP, rr, ad, dd, f['p'], f['v'], f['au'], f['pr'], out], capture_output=True, text=True)
    v = json.load(open(out))['verdict'] if os.path.isfile(out) else 'ERROR:' + p.stderr[-300:]
    res[name] = {'verdict': v, 'expected': expect, 'asExpected': v == expect}
def a(**kw):
    x = copy.deepcopy(A0); x.update(kw); return x
def ai(**kw):
    x = copy.deepcopy(A0); x['interface'].update(kw); return x
def au(**kw):
    x = copy.deepcopy(AU0); x.update(kw); return x
def auq(**kw):
    x = copy.deepcopy(AU0); x['info']['quality'].update(kw); return x
def ctl(**kw):
    x = copy.deepcopy(A0); x['exterior']['summary']['controls'].update(kw); return x
def summ(**kw):
    x = copy.deepcopy(A0); x['exterior']['summary'].update(kw); return x
run('positive', expect='E3_PASS')
run('pinned_hold', pinned='E3_HOLD')
run('extra_name', A=a(checks={**ck, 'Z99_extra': True}))
c2 = dict(ck); c2.pop('E07_qSupportOwnerFree'); run('missing_name', A=a(checks=c2))
run('names_flag_false', A=a(checkNamesEqualReadiness=False))
run('applicable_false', A=a(checks={**ck, 'C_P3_ringClearance': False}))
run('matlab_overall_false', A=ai(**{'pass': False}))
V2 = copy.deepcopy(V0); V2['pass'] = False; run('python_overall_false', V=V2)
run('phasemap_false', A=ai(phaseMapPass=False))
run('interface_error_2e12', A=ai(info={'maxComponentDiff_mm': [2e-12, 0, 0], 'bitwise': [False] * 3}))
run('audit_overall_false', AU=au(**{'pass': False}))
run('audit_failed_nonempty', AU=au(failed=['Z']))
run('ratio_1p85', AU=auq(maxNeighborRatio=1.85))
run('minangle_19p9', A=a(independent={'maxNeighborRatio': 1.72, 'violations': 0, 'minAngle_deg': 19.9}))
run('T3_40001', A=a(T3=40001))
x = copy.deepcopy(AU0); x['info']['block']['localMaxDiff_mm'] = 1e-8; run('block_diff', AU=x)
x = copy.deepcopy(AU0); x['info']['integration']['2.4']['pass'] = False; run('integration_false', AU=x)
run('digest_changed', PR={**PR0, 'unionManifestSHA256': '0' * 64})
run('extra_e3_folder', PR={**PR0, 'experimentE3Folders': ['E3', 'E3_driver', 'E3b']})
run('hmax_differs', A=ctl(Hmax_mm=5))
run('hgrad_1p12', A=ctl(Hgrad=1.12))
run('hface_differs', A=summ(hface={'rings': 1.4, 'envelope': 1.5}))
run('cad_edges_differ', A=summ(cadEdges=653))
k = copy.deepcopy(K0); k['rows'].append({'FunctionName': 'EquationModel.generateMesh', 'Type': 'M-function', 'NumCalls': 1}); run('two_method_rows', K=k)
k = copy.deepcopy(K0); k['rows'][0]['Type'] = 'M-subfunction'; run('method_row_subfunction', K=k)
run('regex_inconsistent', K={**K0, 'generateMeshRegexTotal': 5})
run('solver_call', K={**K0, 'solverFunctions': 1})
out = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CE3SupplementSelftest.v1', 'cases': res, 'allAsExpected': all(v['asExpected'] for v in res.values()), 'meshes': 0}
json.dump(out, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
for k_, v in res.items():
    print(k_, v['verdict'], 'expected', v['expected'], v['asExpected'])
print('ALL_AS_EXPECTED', out['allAsExpected'], 'cases', len(res))
