"""LP2-B2.1-WP3 amendment W3A: set up the SYNTHETIC scenarios of the non-meshing MATLAB launch-path controls (session prep3). Writes only
under outputs/g2_lp2b2_1_w3/prep3/setup (never a 'campaign' folder). CONTROL release records (reviewedHead = the actual clean execution head,
CONTROL review / authorization links, a CONTROL authorization text written here), a CONTROL protection record, synthetic campaign roots
(arm / driver folders, independent verdicts with inputsSHA256, a synthetic CAD acceptance) and the launch gates produced by the REAL
lp2b2w3a_gates.py launch on those roots. Nothing here is a release. usage: python -I lp2b2w3a_prep3_setup.py <execRepo>"""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from lp2b2w3a_common import fsha, head, rel
R = os.path.abspath(sys.argv[1]); S = os.path.join(R, 'outputs', 'g2_lp2b2_1_w3', 'prep3', 'setup'); assert not os.path.exists(S), S; os.makedirs(S)
W = lambda p, d: (os.makedirs(os.path.dirname(p), exist_ok=True), json.dump(d, open(p, 'w', encoding='utf-8', newline='\n'), indent=1))
RJ = os.path.join(R, 'matlab', 'g2', 'lp2b2w3', 'G2_LP2B2_1_W3A_READINESS.json'); RD = json.load(open(RJ, encoding='utf-8')); RSHA = fsha(RJ)
CSHA = RD['contract']['sha256']; ORDER = RD['campaign']['order']; HEAD, CLEAN = head(R); assert CLEAN
AUTH = os.path.join(S, 'CONTROL_AUTHORIZATION.txt'); open(AUTH, 'w', encoding='utf-8', newline='\n').write('CONTROL authorization text for the W3A non-meshing launch-path controls. NOT A RELEASE.\n')
DIG = 'c' * 64; W(os.path.join(S, 'protection_control.json'), {'pass': True, 'campaignOnly': True, 'baseUnionManifestSHA256': DIG, 'control': True})
def release(kind, **kw):
    r = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ARelease.v1', 'released': True, 'kind': kind, 'readinessSHA256': RSHA, 'contractSHA256': CSHA, 'reviewedHead': HEAD, 'authorizedOrder': ORDER,
         'meshBudget': {'consumedBefore': 5, 'cap': 9}, 'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-CONTROL', 'reviewedCommit': HEAD},
         'investigatorAuthorization': {'url': 'https://github.com/mfs9697/NewMetacomp/issues/CONTROL', 'textPath': rel(R, AUTH), 'textSHA256': fsha(AUTH)},
         'protection': {'unionFiles': 1, 'unionManifestSHA256': DIG}, 'control': True}
    for k, v in kw.items():
        if isinstance(v, dict) and isinstance(r.get(k), dict):
            r[k] = {**r[k], **v}
        else:
            r[k] = v
    return r
def put(name, d):
    p = os.path.join(S, 'releases', name + '.json'); W(p, d); return p
relCAD = put('CAD', release('CAD')); relCADs = fsha(relCAD)
put('CAD_kindMESH', release('MESH', cadAcceptanceSHA256='a' * 64, cadReleaseSHA256=relCADs)); put('CAD_badHead', release('CAD', reviewedHead='0' * 40, independentReview={'reviewedCommit': '0' * 40}))
put('CAD_badAuth', release('CAD', investigatorAuthorization={'textSHA256': '1' * 64})); put('CAD_badContract', release('CAD', contractSHA256='2' * 64))
def arm(root, kind, cs, verdict='PASS'):
    a = os.path.join(root, kind.lower(), cs, 'ARM.json'); W(a, {'armKind': kind, 'caseId': cs, 'pass': True, 'synthetic': True, 'readinessSHA256': RSHA, 'releaseSHA256': relCADs})
    k = os.path.join(root, kind.lower(), cs + '_driver', 'ARM_CALLS.json'); W(k, {'arm': f'{kind}:{cs}', 'synthetic': True})
    W(os.path.join(root, 'verdicts', f'{kind}_{cs}.json'), {'verdict': f'W3A_{kind}_{verdict}', 'case': cs, 'readinessSHA256': RSHA, 'contractSHA256': CSHA, 'releaseSHA256': relCADs,
                                                           'stateSHA256': RD['campaign']['parentPins'][cs]['state'], 'inputsSHA256': {rel(R, a): fsha(a), rel(R, k): fsha(k)}, 'synthetic': True})
def gate(root, relp, kind, cs, name):
    o = os.path.join(S, 'gates', name + '.json'); os.makedirs(os.path.dirname(o), exist_ok=True)
    r = subprocess.run([sys.executable, '-I', os.path.join(H, 'lp2b2w3a_gates.py'), 'launch', R, RJ, relp, kind, cs, root, os.path.join(S, 'protection_control.json'), o], capture_output=True, text=True)
    g = json.load(open(o, encoding='utf-8')); assert g['pass'], (name, g['failed'], r.stdout, r.stderr); return o
sc = {}
SH = os.path.join(S, 'roots', 'S_H'); os.makedirs(SH); sc['G_CAD_H'] = gate(SH, relCAD, 'CAD', 'H', 'G_CAD_H')
SST = os.path.join(S, 'roots', 'S_ST'); arm(SST, 'CAD', 'H'); sc['G_CAD_ST'] = gate(SST, relCAD, 'CAD', 'stiff13', 'G_CAD_ST')
SSO = os.path.join(S, 'roots', 'S_SO'); arm(SSO, 'CAD', 'H'); arm(SSO, 'CAD', 'stiff13'); sc['G_CAD_SO'] = gate(SSO, relCAD, 'CAD', 'soft2', 'G_CAD_SO')
SM = os.path.join(S, 'roots', 'S_M')
for cs in ORDER:
    arm(SM, 'CAD', cs)
ins = {}
for cs in ORDER:
    v = os.path.join(SM, 'verdicts', f'CAD_{cs}.json'); ins[rel(R, v)] = fsha(v); ins.update(json.load(open(v, encoding='utf-8'))['inputsSHA256'])
acc = os.path.join(SM, 'cad', 'CAD_ACCEPTANCE.json')
W(acc, {'schema': 'NewMetacomp.G2.LP2B2_1.W3ACadAcceptance.v1', 'verdict': 'W3A_CAD_ALL_PASS', 'cases': ORDER, 'readinessSHA256': RSHA, 'contractSHA256': CSHA, 'cadReleaseSHA256': relCADs,
        'inputsSHA256': ins, 'synthetic': True})
relMESH = put('MESH', release('MESH', cadAcceptanceSHA256=fsha(acc), cadReleaseSHA256=relCADs)); sc['G_MESH_H'] = gate(SM, relMESH, 'MESH', 'H', 'G_MESH_H')
man = {'schema': 'NewMetacomp.G2.LP2B2_1.W3APrep3Setup.v1', 'head': HEAD, 'readinessSHA256': RSHA, 'control': True,
       'releases': {n[:-5]: rel(R, os.path.join(S, 'releases', n)) for n in sorted(os.listdir(os.path.join(S, 'releases')))},
       'roots': {'S_H': rel(R, SH), 'S_ST': rel(R, SST), 'S_SO': rel(R, SSO), 'S_M': rel(R, SM)}, 'gates': {k: rel(R, v) for k, v in sc.items()},
       'files': {rel(R, os.path.join(d, n)): fsha(os.path.join(d, n)) for d, _, fs in os.walk(S) for n in fs}}
W(os.path.join(S, 'SETUP_MANIFEST.json'), man); print('PREP3 SETUP', HEAD, len(man['files']), 'files; gates', list(sc))
