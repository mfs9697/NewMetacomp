"""Write matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json: readiness record v2b of LP2-B2.1-WP2-R1. The historical v2 readiness, prereg v2/v2a
and every earlier record stay unchanged. v2b = the v2 readiness content (design records, 64 checks, controls, predictions, frozen pins)
+ the corrected entry point g2_lp2b2v2b_pilot and its verified initialization + the recovery evidence + a NEW execution directory linked
to the historical H exception + the unchanged four-generation budget (0 consumed). It releases nothing (pilot.released = false).
usage: python -I lp2b2v2b_make_readiness.py <execRepo> <scratchV2bDir> <out.json>"""
import copy, hashlib, json, os, sys
R, SD, OUT = sys.argv[1:4]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
P = lambda r: os.path.join(R, *r.split('/'))
pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
v2 = json.load(open(P('matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json'), encoding='utf-8'))
RC = 'outputs/g2_lp2b2_1_v2/recovery_v2b'
ctl = {m: json.load(open(P(f'{RC}/{d}/{m}.json'), encoding='utf-8')) for m, d in (('C1_missingPath', 'C1_missingPath'), ('C2_corrected', 'C2_corrected'),
                                                                                ('C3_competing', 'C3_competing'), ('C4_block', 'C4_block_run2'))}
rep = json.load(open(P(f'{RC}/readiness_replay/READINESS_REPLAY.json'), encoding='utf-8'))
pro = json.load(open(os.path.join(SD, 'V2B_PROTECTED_PRE.json'), encoding='utf-8')); arc = json.load(open(os.path.join(SD, 'V2B_ARCHIVES_PRE.json'), encoding='utf-8'))
assert all(c['pass'] for c in ctl.values()) and rep['pass'] and pro['pass'] and arc['pass']
assert not os.path.exists(P('outputs/g2_lp2b2_1_v2/pilot_v2b')), 'execution directory must be fresh'
assert os.path.isdir(P('outputs/g2_lp2b2_1_v2/pilot_v1/H')) and not os.listdir(P('outputs/g2_lp2b2_1_v2/pilot_v1/H'))
r = copy.deepcopy(v2)
r['schema'] = 'NewMetacomp.G2.LP2B2_1.V2BReadiness.v1'; r['status'] = 'V2B_RECOVERY_READY_PILOT_NOT_RELEASED'
r['supersedesForExecution'] = {'readiness': pin('matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json'),
                              'note': 'v2 readiness stays the historical record of the released WP2 attempt; v2b is the readiness for a prospective retry'}
r['recovery'] = {
 'authority': 'investigator assignment LP2-B2.1-WP2-R1 (pasted verbatim, RECOVERY_ASSIGNMENT.md)',
 'hold': {'status': 'HOLD_LP2B2_1_V2_PILOT_H_EXCEPTION', 'record': pin('docs/research/G2_LP2B2_1_evidence/v2pilot/PILOT_HOLD_RECORD.json'),
          'calls': pin('docs/research/G2_LP2B2_1_evidence/v2pilot/H_PILOT_CALLS.json'), 'archive': {'name': 'NewMetacomp_G2_LP2B2_1_V2Pilot_HOLD_20261129.zip', 'sha256': '6dc2383300c30881f1d169479337bbe5126fc1437a647bbac62742be7f0cb6ca'},
          'attemptGuardFolder': 'outputs/g2_lp2b2_1_v2/pilot_v1/H (present, empty; never deleted or reset)'},
 'defect': 'g2_lp2b2v2_pilot (inherited from v1) omits the vendor-path line of every accepted driver; g2_kinked_regular_block refused (G2KB:Vendor) before any CAD',
 'correction': {'entryPoint': pin('matlab/g2/lp2b2v2b/g2_lp2b2v2b_pilot.m'), 'derivation': pin('scripts/g2/lp2b2v2b/lp2b2v2b_derive_sources.py'),
                'initialization': pin('matlab/g2/lp2b2v2b/g2_lp2b2v2b_init.m'), 'line': "addpath(fullfile(C.here,'vendor_p010_a14d8872'),'-begin')",
                'vendorFile': {'path': 'matlab/g2/vendor_p010_a14d8872/main_m1i_increment_ring_geometry_only.m', 'sha256': '03e45ca26bfabf2a9c5ab7b83d693d7abf4eeb655f84a32db03a24cffcafe4aa'},
                'vendorDigest': 'f4e82482ba8d1c2d1bb78786ecfd4ea13920377c30a804321896c713fa955fb6',
                'sourceDifferences': ['function name and header', 'Ini = g2_lp2b2v2b_init(C); assert(Ini.pass, HOLD_INIT) at entry, before any folder', "attempt record: schema 'PilotAttempt.v2b' and field initialization"],
                'unchanged': 'envelope, seeding, protected-block builder, join, mesh controls, phase contract, acceptance criteria (same callees)'},
 'controls': {m: {'pass': c['pass'], 'calls': c['calls']} for m, c in ctl.items()},
 'controlsRecords': {m: pin(f'{RC}/{d}/{m}.json') for m, d in (('C1_missingPath', 'C1_missingPath'), ('C2_corrected', 'C2_corrected'), ('C3_competing', 'C3_competing'), ('C4_block', 'C4_block_run2'))},
 'controlProgram': pin('matlab/g2/lp2b2v2b/g2_lp2b2v2b_control.m'),
 'c4Block': {k: ctl['C4_block']['block'][k] for k in ('gatesPassed', 'gatesTotal', 'kernelT3', 'collarT3', 'blockT3', 'blockNodes', 'topologyEqualsAcceptedS11', 'coordsBitwiseEqualAcceptedS11', 'coordsMaxDiff_mm', 'localFrameMaxDiff_mm', 'qActiveEqualsAcceptedS11', 'tipNodeEqual')},
 'failedAttemptsPreserved': ['C4 run 1: harness operator-precedence defect after the block was built, before writing (empty recovery_v2b/C4_block)', 'PRESTART_00: refused, D: unplugged'],
 'replay': {'record': pin(f'{RC}/readiness_replay/READINESS_REPLAY.json'), 'designGates': f"{rep['analysis']['designGatesPassed']}/76", 'seedChecks': f"{rep['analysis']['seedChecksPassed']}/36",
            'controls': f"{rep['controls']['passed']}/{rep['controls']['total']}", 'equalToCommitted': rep['analysis']['equalToCommitted'], 'frozenPolylinesUnchanged': rep['frozenPolylinesUnchanged'],
            'checkNames': rep['checkNames'], 'callGraphSolverReachable': rep['callGraph']['solverReachable'], 'callGraphIncludesInit': rep['callGraph']['includesInit']},
 'protected': {'unionFiles': pro['unionFiles'], 'unionManifestSHA256': pro['unionManifestSHA256'], 'v2CheckerPassUnion1053': pro['v2CheckerPassUnion1053'],
               'holdOutputs': pro['holdOutputs'], 'wp2EvidenceFiles': pro['wp2EvidenceFiles'], 'hAttemptGuardFolderPresentAndEmpty': pro['hAttemptGuardFolderPresentAndEmpty']},
 'archives': {'count': len(arc['relevant']) + len(arc['inherited']), 'pass': arc['pass'], 'offDeviceRemovable': arc['offDeviceDriveType'] == 2},
 'physicalSolves': 0, 'meshesGenerated': 0, 's12GeometryBuilt': False}
r['v2Authority'] = r['authority']
r['authority'] = {'assignment': 'LP2-B2.1-WP2-R1 Pilot Initialization Recovery and v2b Readiness (investigator, pasted verbatim)', 'startHead': '2ae95984a31f34ffada66b17ec535d538aee8eff',
                  'pr': 'https://github.com/mfs9697/NewMetacomp/pull/86', 'holdStatus': 'HOLD_LP2B2_1_V2_PILOT_H_EXCEPTION'}
r['scope'] = ('technical correction and non-meshing qualification only: no S12 CAD, no mesh generation, no FEM, no GO, no admission/STATE, no S13, '
              'no crack extension, no merge; a retry of the geometry pilot needs independent review of the exact v2b commit and a fresh explicit investigator release')
r['pilot']['invocation'] = ('g2_lp2b2v2b_pilot(caseId, C, pr, outRoot) with outRoot = outputs/g2_lp2b2_1_v2/pilot_v2b and pr = this v2b readiness record '
                            '(pr.wp1.designRecords unchanged from v2), after independent review and release')
r['pilot']['entryPoint'] = 'g2_lp2b2v2b_pilot'
r['pilot']['executionDirectory'] = 'outputs/g2_lp2b2_1_v2/pilot_v2b'
r['pilot']['linkedHistoricalAttempt'] = {'directory': 'outputs/g2_lp2b2_1_v2/pilot_v1', 'H': 'exception before CAD (0 generateMesh); guard folder kept'}
r['pilot']['meshGenerationBudget'] = {'cumulativeMaximum': 4, 'consumed': 0}
r['pilot']['oneAttemptGuard'] = 'unchanged: the pilot refuses an existing candidate folder in its execution directory; pilot_v1/H is never reused or deleted'
r['pilot']['released'] = False
r['pilot']['releaseRequires'] = 'independent review of the exact v2b readiness commit and a fresh explicit investigator release'
r['pilot']['retryDriverTemplate'] = {**pin('docs/research/G2_LP2B2_1_evidence/v2b/s_pilot_v2b_template.m'), 'sourceSHA256': fsha(os.path.join(SD, 's_pilot_v2b_template.m')),
                                     'note': 'prospective; NOT run; published copy with <repo> for the local clone path; HEAD and RSHA placeholders are filled only at a release'}
r['recovery']['evidence'] = {'folder': 'docs/research/G2_LP2B2_1_evidence/v2b', 'assignment': pin('docs/research/G2_LP2B2_1_evidence/v2b/RECOVERY_ASSIGNMENT.md'),
                             'sanitization': pin('docs/research/G2_LP2B2_1_evidence/v2b/SANITIZATION.json'),
                             'c4Run1Log': pin('docs/research/G2_LP2B2_1_evidence/v2b/s_C4_block_run1_harness_precedence.log'),
                             'prestartRefused': pin('docs/research/G2_LP2B2_1_evidence/v2b/logs/PRESTART_00_C1_REFUSED_D_absent.json')}
r['recovery']['builder'] = pin('scripts/g2/lp2b2v2b/lp2b2v2b_make_readiness.py')
r['sourcePins']['lp2b2v2bFiles'] = {n: pin('matlab/g2/lp2b2v2b/' + n) for n in sorted(os.listdir(P('matlab/g2/lp2b2v2b'))) if n.endswith('.m')}
r['sourcePins']['lp2b2v2bProtectedChecker'] = pin('scripts/g2/lp2b2v2b/lp2b2v2b_protected.py')
r['basedOn']['v2Readiness'] = pin('matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json')
assert not os.path.exists(OUT), OUT
json.dump(r, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('readiness v2b', r['status'], 'checks', r['pilot']['checksTotal'], 'budget', r['pilot']['meshGenerationBudget'])
