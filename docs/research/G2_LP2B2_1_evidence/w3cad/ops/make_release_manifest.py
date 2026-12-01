"""WP3-CAD operational helper (not repository code): write the CAD-only release record and the execution manifest into the ignored campaign
evidence root outputs/g2_lp2b2_1_w3/campaign/release (immutable hashed copies; the execution clone stays at the reviewed head).
usage: python -I make_release_manifest.py <execRepo> <wrapperTemplate.m> <opsDir>"""
import hashlib, json, os, subprocess, sys
R, WT, OPS = sys.argv[1:4]
P = lambda r: os.path.join(R, *r.split('/')); fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
HEAD = subprocess.run(['git', '-C', R, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
clean = subprocess.run(['git', '-C', R, 'status', '--porcelain', '--untracked-files=all'], capture_output=True, text=True).stdout.strip() == ''
assert HEAD == 'b1ba7377019c10049b7b44e5f54d851b97ca43dd' and clean
RR = 'matlab/g2/lp2b2w3/G2_LP2B2_1_W3A_READINESS.json'; assert fsha(P(RR)) == '9d87784336b026cc8f2a9affa014c9504559e27803faeb4c3a060615f4ef4f88'
RD = json.load(open(P(RR), encoding='utf-8')); assert RD['contract']['sha256'] == '20ea62c19adcc21649d2190381bdc13e6527d021aab84fe66278a5e70ab154da' == fsha(P(RD['contract']['path']))
REL = os.path.join(R, 'outputs', 'g2_lp2b2_1_w3', 'campaign', 'release'); AUTH = 'outputs/g2_lp2b2_1_w3/campaign/release/AUTHORIZATION_CAD.md'
rel = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ARelease.v1', 'released': True, 'kind': 'CAD', 'readinessSHA256': fsha(P(RR)), 'contractSHA256': RD['contract']['sha256'], 'reviewedHead': HEAD,
       'authorizedOrder': ['H', 'stiff13', 'soft2', 'soft1'], 'meshBudget': {'consumedBefore': 5, 'cap': 9},
       'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6129726761', 'reviewedCommit': HEAD},
       'investigatorAuthorization': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#issuecomment-7309245713', 'textPath': AUTH, 'textSHA256': fsha(P(AUTH))},
       'protection': {'unionFiles': 2474, 'unionManifestSHA256': '1ed92cf5dacf1c6d1ad084c984bc07d8c477999067a159a033e1891d2d1f7097'},
       'scope': 'CAD ONLY: four actual S12 CAD constructions H, stiff13, soft2, soft1; zero mesh generations authorized (cumulative consumed 5, prospective cap 9); no FEM, SIF, G, GO, STATE, S13, WP4, merge'}
RJ = os.path.join(REL, 'W3A_RELEASE_CAD.json'); assert not os.path.exists(RJ); json.dump(rel, open(RJ, 'x', encoding='utf-8', newline='\n'), indent=1)
pins = {RR: fsha(P(RR)), RD['contract']['path']: RD['contract']['sha256'], RD['campaign']['driverTemplate']['path']: RD['campaign']['driverTemplate']['sha256'],
        RD['acceptanceMatrix']['path']: RD['acceptanceMatrix']['sha256'], RD['acceptanceMatrixAddendum']['path']: RD['acceptanceMatrixAddendum']['sha256']}
pins.update({v['path']: v['sha256'] for v in RD['verifiers'].values()}); pins.update(RD['sourcePins'])
pins.update({'docs/research/G2_LP2B2_1_evidence/w3a/final/W3A_ARCHIVE_RECORD.json': fsha(P('docs/research/G2_LP2B2_1_evidence/w3a/final/W3A_ARCHIVE_RECORD.json')),
             'docs/research/G2_LP2B2_1_evidence/w3a/final/W3A_ARCHIVES_FINAL.json': fsha(P('docs/research/G2_LP2B2_1_evidence/w3a/final/W3A_ARCHIVES_FINAL.json')),
             'docs/research/G2_LP2B2_1_evidence/w3a/final/W3A_PROTECTED_FINAL.json': fsha(P('docs/research/G2_LP2B2_1_evidence/w3a/final/W3A_PROTECTED_FINAL.json'))})
bad = sorted(k for k, v in pins.items() if fsha(P(k)) != v); assert not bad, bad
ops = {n: fsha(os.path.join(OPS, n)) for n in sorted(os.listdir(OPS)) if os.path.isfile(os.path.join(OPS, n))}
man = {'schema': 'NewMetacomp.G2.LP2B2_1.W3ACadManifest.v1', 'frozenBeforeFirstCad': True, 'executionHead': HEAD, 'executionCloneClean': clean,
       'release': {'path': 'outputs/g2_lp2b2_1_w3/campaign/release/W3A_RELEASE_CAD.json', 'sha256': fsha(RJ)},
       'authorizationText': {'path': AUTH, 'sha256': fsha(P(AUTH)), 'source': rel['investigatorAuthorization']['url']},
       'reviewText': {'path': 'outputs/g2_lp2b2_1_w3/campaign/release/REVIEW_6129726761.md', 'sha256': fsha(P('outputs/g2_lp2b2_1_w3/campaign/release/REVIEW_6129726761.md'))},
       'readiness': {'path': RR, 'sha256': fsha(P(RR))}, 'pins': dict(sorted(pins.items())), 'pinsRehashed': len(pins), 'pinsChanged': bad,
       'driverTemplate': {'path': 'matlab/g2/lp2b2w3/s_lp2b2w3a_template.m', 'sha256': fsha(P('matlab/g2/lp2b2w3/s_lp2b2w3a_template.m')),
                          'instantiation': 'exactly the 8 placeholders __HEAD__, __RSHA__, __RELPATH__, __RELSHA__, __GATEPATH__, __GATESHA__, __ARMKIND__=CAD, __CASE__'},
       'wrapperTemplate': {'path': 'outputs/g2_lp2b2_1_w3/campaign/release/s_wrap_cad_template.m', 'sha256': fsha(WT),
                           'role': 'runs the instantiated driver with run(), then reads the profiler table of the same session to report createpde rows and parents separately (no CAD / mesh call of its own)'},
       'operationalHelpers': ops,
       'perArmProcedure': ['pre-start check (>= 8.2 GiB free, no MATLAB process, removable D:)', 'lp2b2w3_archives.py: 30 archives on both devices against pins',
                           'pins check: every manifest pin re-hashed', 'lp2b2w3a_protected.py guard (evidence commit 309dcd4, W3A archive record): base digest 1ed92cf5... in full, campaignOnly',
                           'lp2b2w3a_gates.py launch CAD <case> -> gates/CAD_<case>.json', 'instantiate driver + wrapper; ONE MATLAB session: g2_lp2b2w3a_launch (preflight, attempt, single CAD construction)',
                           'lp2b2w3a_cad_verify.py -> verdicts/CAD_VERIFY_<case>.json', 'lp2b2w3a_accept.py --cad -> verdicts/CAD_<case>.json; stop on the first non-PASS'],
       'after4': 'lp2b2w3a_gates.py cad-acceptance -> cad/CAD_ACCEPTANCE.json (W3A_CAD_ALL_PASS); figures from exported arrays only; final guard; two-device archive',
       'expectedAccountingPerArm': {'decsg': 1, 'geometryFromEdges': 1, 'generateMesh': 0, 'solver': 0, 'createpde': 'reported separately (expected 2: one empty toolbox probe in g2_pde_toolbox_preflight + one CAD geometry model)'},
       'meshBudget': {'consumed': 5, 'prospectiveCap': 9, 'newGenerationsAuthorized': 0}}
MJ = os.path.join(REL, 'W3A_CAD_MANIFEST.json'); assert not os.path.exists(MJ); json.dump(man, open(MJ, 'x', encoding='utf-8', newline='\n'), indent=1)
print('RELEASE', fsha(RJ)); print('MANIFEST', fsha(MJ), len(pins), 'pins')
