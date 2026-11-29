"""Write the LP2-B2.1-WP2 pilot EXECUTION MANIFEST before the first mesh (docs/research/G2_LP2B2_1_evidence/v2pilot/PILOT_MANIFEST.json).
Binds: the investigator release (verbatim assignment, SHA-256), the authorized head, the readiness record and preregistration v2a, the source
digests, the frozen candidate pins, the reference mesh, the preflight results (analysis 76/76 + 36/36, controls 19/19, call graph, dry run),
the protected 1053 union and the 18 archives, the audit software control, the hashes of the driver template, the per-candidate drivers and the
independent audit script, the order, the output root and the hard limits.
usage: python -I lp2b2v2_pilot_manifest.py <execRepo> <scratchPilotDir> <out.json> <worktree>"""
import hashlib, json, os, sys
R, SP, OUT, WT = sys.argv[1:5]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
P = lambda r: os.path.join(R, *r.split('/'))
pin = lambda r: {'path': r, 'sha256': fsha(P(r))}
PF = json.load(open(P('outputs/g2_lp2b2_1_v2/pilot_preflight_v1/PILOT_PREFLIGHT.json'), encoding='utf-8'))
PRO = json.load(open(os.path.join(SP, 'PILOT_PROTECTED_PRE.json'), encoding='utf-8')); ARC = json.load(open(os.path.join(SP, 'PILOT_ARCHIVES_PRE.json'), encoding='utf-8'))
AUD = json.load(open(os.path.join(SP, 'AUDIT_CONTROL_S11.json'), encoding='utf-8')); RD = json.load(open(P('matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json'), encoding='utf-8'))
order = ['H', 'stiff13', 'soft2', 'soft1']
m = {'schema': 'NewMetacomp.G2.LP2B2_1.PilotManifest.v1',
     'release': {'source': 'investigator release in the research conversation (assignment pasted verbatim, RELEASE_ASSIGNMENT.md)', 'sha256': fsha(os.path.join(SP, 'RELEASE_ASSIGNMENT.md')),
                 'scope': 'geometry pilot only; max four pilot mesh generations; zero FEM; no GO, STATE, S13, crack extension, historical change or merge'},
     'authorizedHead': 'db70da238df32287614f6ce8ce64c6f2899bb9ca', 'readiness': pin('matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json'),
     'readinessStatus': RD['status'], 'readinessPilotReleasedField': RD['pilot']['released'],
     'readinessNote': 'the readiness record stays byte-identical (pilot.released = false inside it); the release is this manifest and the investigator assignment',
     'preregistration': pin('matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2a.json'),
     'sourceDigests': {'lp2b2v2': RD['sourcePins']['lp2b2v2Digest'], 'lp2b2v1': RD['sourcePins']['lp2b2v1Digest']},
     'frozen': RD['wp0']['freeze'], 'reference': RD['pilot']['reference'],
     'preflight': {'record': pin('outputs/g2_lp2b2_1_v2/pilot_preflight_v1/PILOT_PREFLIGHT.json'), 'pass': PF['pass'], 'analysisReplay': PF['analysisReplay'],
                   'controlsReplay': PF['controlsReplay'], 'callGraph': {'files': PF['callGraph']['files'], 'solverReachable': PF['callGraph']['solverFunctionsReachable']},
                   'dryRun': {k: PF['dryRun'][k] for k in ('ran', 'checks', 'namesEqualReadiness', 'falseChecks', 'auditError', 'contractError')}},
     'protected': {'pass': PRO['pass'], 'unionFiles': PRO['unionFiles'], 'unionManifestSHA256': PRO['unionManifestSHA256'], 'v1CheckerPassUnion1001Unchanged': PRO['v1CheckerPassUnion1001Unchanged']},
     'archives': {'pass': ARC['pass'], 'count': len(ARC['relevant']) + len(ARC['inherited']), 'offDeviceRemovable': ARC['offDeviceDriveType'] == 2, 'offDeviceFreeBytes': ARC['offDeviceFreeBytes']},
     'v1Unchanged': 'git diff 476a380..db70da2 on v1 code, records and evidence (README excepted): 0 files',
     'auditControl': {'case': 'accepted soft1 S11 mesh export', 'failedAsExpected': AUD['failed'], 'pass': AUD['failed'] == ['E_envelopeRealizedConforming']},
     'tools': {'driverTemplate': fsha(os.path.join(SP, 's_pilot_template.m')), 'drivers': {c: fsha(os.path.join(SP, f's_pilot_{c}.m')) for c in order},
               'independentAudit': {'path': 'scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py', 'sha256': fsha(os.path.join(WT, 'scripts', 'g2', 'lp2b2v2', 'lp2b2v2_pilot_audit.py')), 'note': 'committed on the branch with this manifest; post-processing only (not in the exec-clone head)'},
               'preflightScript': fsha(os.path.join(SP, 's_preflight.m'))},
     'execution': {'order': order, 'outputRoot': 'outputs/g2_lp2b2_1_v2/pilot_v1', 'oneGenerationPerCandidate': True, 'globalStopOnFirstFailure': True,
                   'perLaunch': 'pre-start check (>= 8.2 GiB, no MATLAB, removable D:), one R2023a/PDE 3.10 process, exec clone exactly at the authorized head',
                   'callAccounting': 'MATLAB profiler counts of generateMesh, decsg, geometryFromEdges and solver functions per candidate',
                   'verification': 'the 64 preregistered MATLAB checks (g2_lp2b2v2_checks) + the independent Python audit; a candidate passes only if both pass',
                   'maxPilotMeshGenerations': 4, 'physicalSolves': 0}}
m['pass'] = PF['pass'] and PRO['pass'] and ARC['pass'] and m['auditControl']['pass']
assert not os.path.exists(OUT), OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(m, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('manifest', 'PASS' if m['pass'] else 'FAIL')
