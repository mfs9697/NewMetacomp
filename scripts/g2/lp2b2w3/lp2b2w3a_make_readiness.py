"""LP2-B2.1-WP3 amendment W3A (review 6128611424): write the versioned readiness amendment matlab/g2/lp2b2w3/G2_LP2B2_1_W3A_READINESS.json,
the acceptance-matrix addendum docs/research/G2_LP2B2_1_evidence/w3a/S12_ACCEPTANCE_MATRIX_W3A_ADDENDUM.json and the two release templates.
The original readiness G2_LP2B2_1_W3_READINESS.json (eaaccb59...) is READ (pinned) and preserved unchanged; every scientific field (design
records, controls, contract, 64 check names, predictions, order, seeds, tolerances) is copied verbatim and asserted unchanged; only the launch
path, verifier and release fields are amended.
usage: python -I lp2b2w3a_make_readiness.py <execRepo> <outRepo>"""
import copy, hashlib, json, os, sys
R, O = sys.argv[1:3]; P = lambda r: os.path.join(R, *r.split('/')); fsha = lambda r: hashlib.sha256(open(P(r), 'rb').read()).hexdigest()
OR = 'matlab/g2/lp2b2w3/G2_LP2B2_1_W3_READINESS.json'; assert fsha(OR) == 'eaaccb599674d9a84c3790f9049e185c3aaa320880a61c088445683514fc13e5'
W = json.load(open(P(OR), encoding='utf-8')); A = copy.deepcopy(W); pin = lambda r: {'path': r, 'sha256': fsha(r)}
A['schema'] = 'NewMetacomp.G2.LP2B2_1.W3AReadiness.v1'; A['status'] = 'W3A_PREPARED_NOT_RELEASED'
A['amends'] = {'readiness': {'path': OR, 'sha256': fsha(OR), 'status': W['status'], 'preserved': True},
               'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6128611424', 'reviewedHead': 'd2d32f15c5d663d9a1c7f2195e813cebe1c3a1b1',
               'scope': 'launch / verification integrity corrections only (W3_RELEASE_CHAIN_BINDING); no geometric parameter, mesh control, physical criterion or tolerance changed',
               'corrections': ['1 independent preceding-arm PASS enforced at the actual MATLAB launch path (hash-bound case-specific launch gate, preflight before any attempt folder, conservative attempt count)',
                               '2 end-to-end release / source / evidence hash binding (separate CAD and MESH releases, reviewedHead = execution head, readiness / contract / authorization text / full protection digest, hash-bound verdicts and CAD acceptance, re-hash before every mesh launch, no None == None)',
                               '3 independent tangent-segment and arc-span verification of the envelope; full dl of the MESH arm equal to the reviewed CAD arm']}
for k in ('wp0', 'wp1', 'pilot', 'contract', 'acceptanceMatrix', 'legacyExpected', 'physicalInterface'):
    assert A[k] == W[k]
c = A['campaign']; assert c['order'] == ['H', 'stiff13', 'soft2', 'soft1'] and c['meshBudget'] == {'consumed': 5, 'cap': 5, 'proposedCap': 9, 'proposedNew': 4, 'authorized': False}
c['entryPoint'] = 'g2_lp2b2w3a_launch(armKind, caseId, ex, HEAD, RSHA, RELPATH, RELSHA, GATEPATH, GATESHA, root) -> g2_lp2b2w3a_pilot (preflight, attempt, full run)'
c['driverTemplate'] = pin('matlab/g2/lp2b2w3/s_lp2b2w3a_template.m')
c['placeholders'] = ['__HEAD__', '__RSHA__', '__RELPATH__', '__RELSHA__', '__GATEPATH__', '__GATESHA__', '__ARMKIND__', '__CASE__']
c['layout'] = {'arm': '<root>/<cad|mesh>/<case>', 'attempt': '<root>/<cad|mesh>/<case>_driver (ATTEMPT_STARTED.json, ARM_CALLS.json)', 'verdicts': '<root>/verdicts/{CAD,CAD_VERIFY,MESH}_<case>.json',
               'gates': '<root>/gates/<KIND>_<case>.json', 'cadAcceptance': '<root>/cad/CAD_ACCEPTANCE.json'}
c['sequence'] = ['CAD release (separate record, kind CAD) reviewed; manifest committed with release and authorization-text hashes',
                 'per CAD arm in order H, stiff13, soft2, soft1: pre-start check -> lp2b2w3a_protected guard (base digest = release) -> lp2b2w3a_gates launch -> driver (g2_lp2b2w3a_launch: preflight, attempt, run) -> lp2b2w3a_cad_verify -> lp2b2w3a_accept --cad (verdicts/CAD_<case>.json); global stop on the first HOLD',
                 'lp2b2w3a_gates cad-acceptance -> independent review of the four CAD arms -> MESH release (kind MESH) pinning CAD_ACCEPTANCE.json and the CAD release SHA-256',
                 'per MESH arm in order: pre-start -> guard -> lp2b2w3a_gates launch (re-hashes every accepted CAD input and every preceding mesh verdict input) -> driver -> interface verify -> hole verify -> audit -> lp2b2w3a_accept --mesh (verdicts/MESH_<case>.json); global stop on the first HOLD']
c['releaseTemplates'] = {'CAD': 'docs/research/G2_LP2B2_1_evidence/w3a/W3A_RELEASE_CAD_TEMPLATE.json', 'MESH': 'docs/research/G2_LP2B2_1_evidence/w3a/W3A_RELEASE_MESH_TEMPLATE.json'}
c['attemptCounting'] = 'every started attempt (arm OR driver folder) counts; a driver-only folder is a failed attempt and blocks the order; failed attempts are preserved'
A['acceptanceMatrixAddendum'] = {'path': 'docs/research/G2_LP2B2_1_evidence/w3a/S12_ACCEPTANCE_MATRIX_W3A_ADDENDUM.json'}
ver = {'common': 'scripts/g2/lp2b2w3/lp2b2w3a_common.py', 'binding': 'scripts/g2/lp2b2w3/lp2b2w3a_binding.py', 'bindingBase': 'scripts/g2/lp2b2w3/lp2b2w3_binding.py',
       'accept': 'scripts/g2/lp2b2w3/lp2b2w3a_accept.py', 'cadVerify': 'scripts/g2/lp2b2w3/lp2b2w3a_cad_verify.py', 'gates': 'scripts/g2/lp2b2w3/lp2b2w3a_gates.py',
       'protected': 'scripts/g2/lp2b2w3/lp2b2w3a_protected.py', 'archives': 'scripts/g2/lp2b2w3/lp2b2w3_archives.py', 'interface': 'scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py',
       'holes': 'scripts/g2/lp2b2v2d/lp2b2v2d_hole_verify.py', 'audit': 'scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py'}
A['verifiers'] = {k: pin(v) for k, v in ver.items()}; A['verifiersOriginal'] = W['verifiers']
src = dict(W['sourcePins']); src.update({s: fsha(s) for s in ('matlab/g2/lp2b2w3/g2_lp2b2w3a_pilot.m', 'matlab/g2/lp2b2w3/g2_lp2b2w3a_launch.m', 'matlab/g2/lp2b2w3/s_lp2b2w3a_template.m')})
A['sourcePins'] = src
A['protection'] = {'rule': 'the release pins the FULL base-union digest (baseUnionManifestSHA256) reported by lp2b2w3a_protected.py final at the W3A closure (w3a/final/W3A_PROTECTED_FINAL.json); before every launch the guard must reproduce it with campaignOnly true'}
A['gitignore'] = 'the earlier preparation added "__pycache__/" to .gitignore (commit ed474da) after Python bytecode of the self-tests had been committed by mistake (removed in the same commit); no other .gitignore change'
A['releaseRequires'] = 'independent review of this amendment; then an explicit CAD-only release (prospective cumulative cap 9), independent review of the four CAD arms, and a separate MESH release'
A['meshesGenerated'] = 0; A['cadBuilds'] = 0; A['physicalSolves'] = 0
rows = [{'gate': g, 'stage': s, 'verifier': v, 'expected': 'true for every candidate', 'category': cat} for g, s, v, cat in [
    ('LAUNCH.release', 'every launch', 'lp2b2w3a_gates launch + g2_lp2b2w3a_pilot releaseGate', 'Release identity'),
    ('LAUNCH.protection', 'every launch', 'lp2b2w3a_gates launch (W3A guard, full base digest)', 'Protection'),
    ('LAUNCH.cadAcceptance', 'MESH launches', 'lp2b2w3a_gates launch (re-hash of every accepted CAD input)', 'Release identity'),
    ('LAUNCH.previousIndependentPass', 'every launch', 'lp2b2w3a_gates launch + pilot verdict check', 'Global stop'),
    ('LAUNCH.ownAndLaterAbsent', 'every launch', 'lp2b2w3a_gates launch + pilot (arm and driver folders)', 'One attempt'),
    ('LAUNCH.noUnexpectedEntries', 'every launch', 'lp2b2w3a_gates launch', 'One attempt'),
    ('LAUNCH.budget', 'MESH launches', 'lp2b2w3a_gates launch + pilot (started attempts)', 'Budget'),
    ('LAUNCH.gateRehash', 'every launch', 'g2_lp2b2w3a_pilot gateCheck (stale gate -> HOLD_GATE)', 'Global stop'),
    ('LAUNCH.preflightBeforeAttempt', 'every launch', 'g2_lp2b2w3a_launch', 'One attempt'),
    ('CADVERIFY.v06b_tangentSegments', 'CAD arm', 'lp2b2w3a_cad_verify', 'Exact CAD partition and face identification'),
    ('CADVERIFY.v06c_arcSpans', 'CAD arm', 'lp2b2w3a_cad_verify', 'Exact CAD partition and face identification'),
    ('CADVERIFY.v11_dlExport', 'CAD arm', 'lp2b2w3a_cad_verify', 'Exact CAD partition and face identification'),
    ('BIND.c12_dlCad', 'CAD arm', 'lp2b2w3a_binding.cad_only2', 'Corrected CAD-binding safeguard'),
    ('BIND.b13_dlExact', 'MESH arm', 'lp2b2w3a_binding.bind2', 'Corrected CAD-binding safeguard'),
    ('BIND.b14_arraysHash', 'MESH arm', 'lp2b2w3a_binding.bind2', 'Records'),
    ('ACCEPT.verifyNotStale', 'CAD arm', 'lp2b2w3a_accept --cad', 'Release identity'),
    ('ACCEPT.inputsSHA256', 'every arm', 'lp2b2w3a_accept', 'Release identity')]]
ADD = os.path.join(O, 'docs', 'research', 'G2_LP2B2_1_evidence', 'w3a', 'S12_ACCEPTANCE_MATRIX_W3A_ADDENDUM.json'); os.makedirs(os.path.dirname(ADD), exist_ok=True)
json.dump({'schema': 'NewMetacomp.G2.LP2B2_1.S12AcceptanceMatrixAddendum.w3a', 'base': W['acceptanceMatrix'], 'addedRows': rows, 'rowCount': len(rows),
           'replacedRows': {'CADVERIFY.v06_envelope': 'CADVERIFY.v06a_envelopeArcs (same content)'}, 'unchangedScientificRows': W['acceptanceMatrix']['rows']}, open(ADD, 'x', encoding='utf-8', newline='\n'), indent=1)
A['acceptanceMatrixAddendum']['sha256'] = hashlib.sha256(open(ADD, 'rb').read()).hexdigest()
tmpl = lambda kind: {'schema': 'NewMetacomp.G2.LP2B2_1.W3ARelease.v1', 'template': True, 'released': False, 'kind': kind,
                     'readinessSHA256': '<SHA-256 of matlab/g2/lp2b2w3/G2_LP2B2_1_W3A_READINESS.json at the reviewed commit>', 'contractSHA256': W['contract']['sha256'],
                     'reviewedHead': '<40-hex reviewed execution commit>', 'authorizedOrder': ['H', 'stiff13', 'soft2', 'soft1'], 'meshBudget': {'consumedBefore': 5, 'cap': 9},
                     'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-<id>', 'reviewedCommit': '<same as reviewedHead>'},
                     'investigatorAuthorization': {'url': 'https://github.com/mfs9697/NewMetacomp/<issue-or-comment>', 'textPath': 'docs/research/G2_LP2B2_1_evidence/<release folder>/AUTHORIZATION_' + kind + '.md (verbatim, committed)', 'textSHA256': '<SHA-256 of that file>'},
                     'protection': {'unionFiles': '<int>', 'unionManifestSHA256': '<FULL base digest of lp2b2w3a_protected final at the reviewed commit>'},
                     **({'cadAcceptanceSHA256': '<SHA-256 of the reviewed outputs/g2_lp2b2_1_w3/campaign/cad/CAD_ACCEPTANCE.json>', 'cadReleaseSHA256': '<SHA-256 of the CAD release record>'} if kind == 'MESH' else {}),
                     'note': 'TEMPLATE ONLY - authorizes nothing. Separate CAD-only and MESH-only records; the manifest pins the release and authorization-text SHA-256 before the first session.'}
for kind in ('CAD', 'MESH'):
    p = os.path.join(O, 'docs', 'research', 'G2_LP2B2_1_evidence', 'w3a', f'W3A_RELEASE_{kind}_TEMPLATE.json'); json.dump(tmpl(kind), open(p, 'x', encoding='utf-8', newline='\n'), indent=1)
RJ = os.path.join(O, 'matlab', 'g2', 'lp2b2w3', 'G2_LP2B2_1_W3A_READINESS.json'); json.dump(A, open(RJ, 'x', encoding='utf-8', newline='\n'), indent=1)
print('W3A READINESS', hashlib.sha256(open(RJ, 'rb').read()).hexdigest(), 'ADDENDUM', A['acceptanceMatrixAddendum']['sha256'])
