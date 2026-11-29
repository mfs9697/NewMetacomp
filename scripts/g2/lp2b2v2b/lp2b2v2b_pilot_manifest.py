"""Write the LP2-B2.1-WP2-R2 renewed-pilot EXECUTION MANIFEST before the first S12 geometry (docs/research/G2_LP2B2_1_evidence/r2/PILOT_MANIFEST.json).
Binds: the investigator release (verbatim assignment, SHA-256), the independent review (URL, commit), the exact source commit, the v2b readiness
hash, the pinned retry-driver template, the four instantiated drivers and profiler-detail wrappers, the execution directory, the preflight
records (main + the four v2b initialization controls), the protected 1127 union, the 20 archives, the audit software control, the tools
(independent audit, acceptance checker), the order, the budget, the call accounting and the acceptance / HOLD rules.
usage: python -I lp2b2v2b_pilot_manifest.py <execRepo> <scratchR2Dir> <worktree> <out.json>"""
import hashlib, json, os, sys
R, SP, WT, OUT = sys.argv[1:5]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
P = lambda r: os.path.join(R, *r.split('/')); pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
J = lambda p: json.load(open(p, encoding='utf-8'))
HEAD = 'd22b0ec7eced1fb9fdd6697de8c50baafa268694'; RSHA = '8187614a69a35eab6dcdcc4ebd9d982ca5addf82720e5da517ae40525d079ef1'
RD = J(P('matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json')); assert fsha(P('matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json')) == RSHA
PFd = 'outputs/g2_lp2b2_1_v2/pilot_v2b_preflight'; PF = J(P(PFd + '/main/PILOT_PREFLIGHT.json'))
CT = {m: J(P(f'{PFd}/init_{m}/{m}.json')) for m in ('C1_missingPath', 'C2_corrected', 'C3_competing', 'C4_block')}
PRO = J(os.path.join(SP, 'PILOT_PROTECTED_PRE.json')); ARC = J(os.path.join(SP, 'PILOT_ARCHIVES_PRE.json')); AUD = J(os.path.join(SP, 'AUDIT_CONTROL_S11.json'))
DRV = J(os.path.join(SP, 'DRIVERS.json')); order = ['H', 'stiff13', 'soft2', 'soft1']
assert DRV['template'] == RD['pilot']['retryDriverTemplate']['sourceSHA256'] and DRV['head'] == HEAD and DRV['readiness'] == RSHA
for c in order:
    assert fsha(os.path.join(SP, f's_pilot_{c}.m')) == DRV['files'][c]['driver'] and fsha(os.path.join(SP, f's_run_pilot_{c}.m')) == DRV['files'][c]['wrapper']
assert not os.path.exists(P('outputs/g2_lp2b2_1_v2/pilot_v2b')), 'execution directory must not exist before the manifest'
hc = J(P('outputs/g2_lp2b2_1_v2/pilot_v1/H_driver/PILOT_CALLS.json'))
m = {'schema': 'NewMetacomp.G2.LP2B2_1.PilotManifest.v2b',
     'release': {'title': 'LP2-B2.1-WP2-R2 Renewed Asymmetric-Envelope Geometry Pilot', 'source': 'investigator release in the research conversation (pasted verbatim, r2/RELEASE_ASSIGNMENT.md)',
                 'sha256': fsha(os.path.join(SP, 'RELEASE_ASSIGNMENT.md')),
                 'scope': 'geometry pilot only, pilot_v2b, H -> stiff13 -> soft2 -> soft1, max one generation per candidate, max four cumulatively; zero FEM, SIF, G; no GO, admission/STATE, S13, crack extension, historical change, criteria change or merge'},
     'independentReview': {'url': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6102445629', 'commit': HEAD, 'state': 'COMMENTED (PASS for v2b recovery readiness)'},
     'authorizedHead': HEAD, 'readiness': {'path': 'matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json', 'sha256': RSHA, 'status': RD['status'], 'pilotReleasedField': RD['pilot']['released'],
                                           'note': 'byte-identical; the release is the investigator assignment bound by this manifest'},
     'entryPoint': 'g2_lp2b2v2b_pilot', 'executionDirectory': 'outputs/g2_lp2b2_1_v2/pilot_v2b',
     'retryDriverTemplate': RD['pilot']['retryDriverTemplate'],
     'drivers': {c: {'driverSHA256': DRV['files'][c]['driver'], 'wrapperSHA256': DRV['files'][c]['wrapper']} for c in order},
     'driverDerivation': 'driver = pinned template with __HEAD__, __RSHA__, __CASE__ substituted (nothing else); wrapper = run(driver) unchanged, then the profiler table of the same session is written to <case>_driver/PROFILE_DETAIL.json (rows, generateMesh method calls, MATLAB peak working set)',
     'sources': {'lp2b2v2bFiles': RD['sourcePins']['lp2b2v2bFiles'], 'lp2b2v2Digest': RD['sourcePins']['lp2b2v2Digest'], 'lp2b2v1Digest': RD['sourcePins']['lp2b2v1Digest']},
     'frozen': RD['wp0']['freeze'], 'reference': RD['pilot']['reference'], 'checkNames': RD['pilot']['checkNames'], 'checksTotal': RD['pilot']['checksTotal'],
     'preflight': {'main': {'record': pin(PFd + '/main/PILOT_PREFLIGHT.json'), 'pass': PF['pass'], 'readinessOK': PF['readinessOK'], 'lp2b2v2bPins': PF['lp2b2v2bPins'], 'budget': PF['budget'],
                            'analysisReplay': PF['analysisReplay'], 'frozenCandidatesUnchanged': PF['frozenCandidatesUnchanged'], 'controlsReplay': PF['controlsReplay'],
                            'callGraph': {k: PF['callGraph'][k] for k in ('files', 'solverFunctionsReachable', 'includesInit', 'noSolver')},
                            'dryRun': {k: PF['dryRun'][k] for k in ('ran', 'checks', 'namesEqualReadiness', 'falseChecks', 'auditError', 'contractError')}},
                   'initializationControls': {k: {'record': pin(f'{PFd}/init_{k}/{k}.json'), 'pass': v['pass'], 'calls': v['calls']} for k, v in CT.items()},
                   'protected': {'pass': PRO['pass'], 'unionFiles': PRO['unionFiles'], 'unionManifestSHA256': PRO['unionManifestSHA256'], 'v2bPinnedUnchanged': PRO['v2bPinnedUnchanged'],
                                 'hAttemptGuardFolderPresentAndEmpty': PRO['hAttemptGuardFolderPresentAndEmpty'], 'unchangedSinceRecoveryHead': PRO.get('unchangedSincePrevious')},
                   'archives': {'pass': ARC['pass'], 'count': len(ARC['relevant']) + len(ARC['inherited']), 'offDeviceRemovable': ARC['offDeviceDriveType'] == 2, 'offDeviceFreeBytes': ARC['offDeviceFreeBytes']},
                   'auditControl': {'case': 'accepted soft1 S11 mesh export', 'failed': AUD['failed'], 'pass': AUD['failed'] == ['E_envelopeRealizedConforming']}},
     'budget': {'cumulativeMaximum': 4, 'consumedBefore': 0, 'historicalHgenerateMesh': hc['calls']['generateMesh'], 'perCandidateMaximum': 1},
     'tools': {'independentAudit': {'path': 'scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py', 'sha256': fsha(os.path.join(WT, 'scripts', 'g2', 'lp2b2v2', 'lp2b2v2_pilot_audit.py'))},
               'acceptance': {'path': 'scripts/g2/lp2b2v2b/lp2b2v2b_pilot_accept.py', 'sha256': fsha(os.path.join(WT, 'scripts', 'g2', 'lp2b2v2b', 'lp2b2v2b_pilot_accept.py'))},
               'protectedChecker': pin('scripts/g2/lp2b2v2b/lp2b2v2b_protected.py'), 'archivesChecker': pin('scripts/g2/lp2b1s11/lp2b1s11_archives.py'),
               'preflightScripts': {f: fsha(os.path.join(SP, f)) for f in sorted(os.listdir(SP)) if f.startswith(('s_preflight', 's_pf_'))}},
     'execution': {'order': order, 'sequential': True,
                   'perLaunch': 'pre-start check (>= 8.2 GiB, no MATLAB, removable D:), one R2023a/PDE process running s_run_pilot_<case>.m, exec clone exactly at the authorized head and clean',
                   'callAccounting': ('one mesh generation = one call of the generateMesh method (+pde/@EquationModel/generateMesh.m, non-nested/non-sub profiler row; PROFILE_DETAIL.generateMeshMethodCalls). '
                                      'Its only call site is g2_lp2b2v2_exterior_mesh (line 194), called once per g2_lp2b2v2_join. The template aggregate PILOT_CALLS.calls.generateMesh (regex "generateMesh") '
                                      'also counts the nested getValidLocalSizes (3 per call) and generateMeshFacettedAnalytic with its local functions; it is reconciled with the profiler rows, not read as the generation count'),
                   'acceptance': 'scripts/g2/lp2b2v2b/lp2b2v2b_pilot_accept.py: initialization, geometry, exactly one generation, MATLAB 64/64, independent audit pass (JSON), complete records, zero solver, protected 1127 unchanged; JSON verdicts only',
                   'hold': 'exception, incomplete record, unexpected call count, missing export, failed audit or failed gate = global HOLD; no repair, retry, parameter change or continuation; the next candidate starts only after the acceptance record of its predecessor is PASS',
                   'afterEachCandidate': 'independent audit -> protected check (union 1127 unchanged) -> acceptance record -> only then the next pre-start check',
                   'physicalSolves': 0}}
m['pass'] = bool(PF['pass'] and all(v['pass'] for v in CT.values()) and PRO['pass'] and PRO['unionFiles'] == 1127 and ARC['pass'] and m['preflight']['archives']['count'] == 20
                 and m['preflight']['auditControl']['pass'] and PF['budget']['ok'])
assert not os.path.exists(OUT), OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(m, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('manifest', 'PASS' if m['pass'] else 'FAIL')
