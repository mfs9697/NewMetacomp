"""Generate matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json (prospective LP2-B1-S11 policy; NOT authorized; no GO).
Every pin is copied from committed evidence (WP1 preregistration, accepted LP2-B1-S10 policy, LP2-B1-S10 campaign archive record) or from
the WP1 records AND re-hashed from the actual files of the execution clone; any difference aborts. The campaign source digest is passed in
(it cannot be computed from this JSON).
usage: python -I lp2b1s11_make_policy.py <execRepo> <outJson> <campaignSourceSHA256>"""
import hashlib, json, os, sys
R, out, camsrc = sys.argv[1:4]
rd = lambda p: json.load(open(os.path.join(R, *p.split('/')), encoding='utf-8'))


def sha(p):
    h = hashlib.sha256()
    with open(os.path.join(R, *p.split('/')), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def pin(p, ref):
    h = sha(p); assert h == ref.lower(), (p, h, ref); return {'path': p, 'sha256': h}


PRF = 'matlab/g2/lp2b1s11/G2_LP2B1S11_PREREG_v1.json'; PR = rd(PRF)
S10F = 'matlab/g2/lp2b1s10/G2_LP2B1S10_POLICY_v1.json'; S10 = rd(S10F)
ARF = 'docs/research/G2_LP2B1S10_evidence/campaign/post/LP2B1S10_CAMPAIGN_ARCHIVE_RECORD.json'; AR = rd(ARF)
AUD = 'docs/research/G2_LP2B1S10_evidence/campaign/verify/LP2B1S10_AUDIT_v2.json'
assert sha(S10F) == 'f57433eccc5641ba253da52b723a0de6b1ad299793aa227235d309e57f120171'
assert AR['sha256'] == '78a17e5bce134ac14ea5babb1facb3c08ee424da3221bb78c1b081472ceae966' == PR['parent']['s10CampaignArchive']['sha256']
assert PR['status'] == 'PREREGISTERED_GEOMETRY_ONLY_NOT_AUTHORIZING' and PR['wp1']['candidates_mm'] == [0.4]
WP = PR['wp1']['outputRoot']; NM = PR['wp1']['attemptName']
J = rd(f'{WP}/{NM}/ATTEMPT.json'); Jr = rd(f'{WP}/{NM}_REPEAT/ATTEMPT.json')
W0 = rd(f'{WP}/LP2B1S11_WP0_TARGET.json'); W1 = rd(f'{WP}/LP2B1S11_WP1_TARGET.json'); W2 = rd(f'{WP}/LP2B1S11_WP1_REPEAT.json')
assert W0['pass'] and W1['outcome'] == 'QUALIFIED' and W2['outcome'] == 'DETERMINISTIC' and W1['preregSHA256'] == W2['preregSHA256'] == sha(PRF)
assert J['pass'] and J['checksPassed'] == 40 == J['checksTotal'] and Jr['pass'] and Jr['canonicalSHA256'] == J['canonicalSHA256'] and Jr['metadataSHA256'] == J['metadataSHA256']
assert J['seedSpacing_mm'] == 0.4 and J['T3'] == 30561 and W2['determinism']['canonicalEqual'] and W2['determinism']['attemptRecordEqualExceptTiming']
ind = J['independent']
s10out = {p: pin(p, h) for p, h in sorted(AR['memberSHA256'].items()) if p.startswith('outputs/')}
assert len(s10out) == 16
hist = sorted(d for d in os.listdir(os.path.join(R, 'outputs')) if os.path.isdir(os.path.join(R, 'outputs', d))
              and not d.startswith('g2_lp2b1s11_readiness') and d not in ('g2_lp2b1_s11_v1', 'g2_lp2b1_s11_receipts'))
assert 'g2_lp2b1_s10_v1' in hist and 'g2_lp2b1_s10_receipts' in hist and WP.split('/')[1] in hist
au10 = S10['authorization']
P = {
 'schema': 'NewMetacomp.G2.LP2B1S11.Policy.v1',
 'status': 'PROPOSED_NOT_AUTHORIZED',
 'assignment': 'G2-LP2-B1-S11 - Completion of the Fourth Crack Trajectory, https://github.com/mfs9697/NewMetacomp/issues/83; start head a1c04b1db4d176c024f479de8668915ba26a27b3 (PR #82)',
 'scope': 'Readiness of exactly ONE future physical admission and solve: soft1 S11 (mask 100, ratio 0.5, 4 mm increment, s = 69.4 mm) at 0.40 mm, continuing the accepted '
          'soft1 S10 STATE of G2-LP2B1-S10-001. One attempt; no retry, resumption or fallback; S12 forecast for information only; no S12 mesh, admission or solve; no LP2-B2.',
 'authority': PR['authority'],
 'campaignId': 'G2-LP2B1-S11-001',
 'target': {'caseId': 'soft1', 'stateIndex': 11, 'state': 'S11', 'mask': [1, 0, 0], 'ratio': 0.5, 'increment_mm': 4, 'arc_mm': 69.4,
            'admissions': 1, 'physicalSolves': 1, 'attempts': 1, 'retry': False, 'resumption': False, 'fallback': False, 'adaptiveStep': False,
            **{k: PR['target'][k] for k in ('parentMTS_deg', 'parentHeading_deg', 'expectedHeading_deg_approx', 'expectedTip_mm', 'expectedVertices', 'guideRingGap_mm',
                                            'nominalRing1Distance_mm', 'actualArchivedRing1PolygonDistance_mm', 'expectedClassification', 'contact')}},
 'parent': PR['parent'],
 'qualification': {'attempt': NM, 'prereg': pin(PRF, sha(PRF)),
                   'arrays': pin(f'{WP}/{NM}/ATTEMPT_ARRAYS.mat', J['arraysFileSHA256']), 'attemptJson': pin(f'{WP}/{NM}/ATTEMPT.json', sha(f'{WP}/{NM}/ATTEMPT.json')),
                   'repeatArrays': pin(f'{WP}/{NM}_REPEAT/ATTEMPT_ARRAYS.mat', Jr['arraysFileSHA256']), 'repeatJson': pin(f'{WP}/{NM}_REPEAT/ATTEMPT.json', sha(f'{WP}/{NM}_REPEAT/ATTEMPT.json')),
                   'wp0Target': pin(f'{WP}/LP2B1S11_WP0_TARGET.json', sha(f'{WP}/LP2B1S11_WP0_TARGET.json')),
                   'wp1Target': pin(f'{WP}/LP2B1S11_WP1_TARGET.json', sha(f'{WP}/LP2B1S11_WP1_TARGET.json')),
                   'wp1Repeat': pin(f'{WP}/LP2B1S11_WP1_REPEAT.json', sha(f'{WP}/LP2B1S11_WP1_REPEAT.json')),
                   'canonicalSHA256': J['canonicalSHA256'], 'metadataSHA256': J['metadataSHA256'], 'T3': J['T3'], 'seedSpacing_mm': 0.4,
                   'minAngle_deg': ind['minAngle_deg'], 'maxNeighborRatio': ind['maxNeighborRatio'], 'checks': '40/40 (preregistered; no same-geometry baseline)'},
 's10Evidence': {'archiveSHA256': AR['sha256'], 'archiveName': AR['archive'], 'archiveMembers': AR['members'], 'archiveRecord': pin(ARF, sha(ARF)),
                 'policy': pin(S10F, sha(S10F)), 'independentAudit': pin(AUD, sha(AUD)), 'outputs': list(s10out.values()),
                 'acceptance': 'https://github.com/mfs9697/NewMetacomp/pull/82#pullrequestreview-6098065652 (SCIENTIFIC_ACCEPT at a1c04b1)'},
 'policyPins': {**S10['policyPins'], 'lp2b1s10': pin(S10F, sha(S10F)), 'lp2b1s11Prereg': pin(PRF, sha(PRF))},
 'sourcePins': {**{k: S10['sourcePins'][k] for k in ('g2SourceSHA256', 'lp2SourceSHA256', 'lp2a2SourceSHA256', 'lp2a3SourceSHA256', 'lp2b1SourceSHA256',
                                                    'lp2b1eqSourceSHA256', 'closureSourceSHA256', 'lp2b1s10SourceSHA256')},
                'lp2b1s11SourceSHA256': PR['sourcePins']['lp2b1s11SourceSHA256'], 'lp2b1s11CampaignSourceSHA256': camsrc,
                'definition': S10['sourcePins']['definition'] + '; lp2b1s11 (WP1, preregistered) and lp2b1s11/campaign: same folder rule'},
 'meshFamily': {'function': 'g2_lp2b1s11_admit: the preregistered WP1 attempt g2_lp2b1s11_geometry (40/40) + identical g2_lp2a2_join(P,13,t,[xo,{SeedSpacing_mm,0.40}],40000) + '
                            'g2_lp2a2_pairing_audit + g2_lp1_audit + g2_m4b_ring_activation; regenerated canonical/metadata digests and all 14 arrays must equal the WP1 '
                            'qualification; NO same-geometry baseline, NO ladder, NO other spacing',
                'seedSpacing_mm': 0.4, 'ExteriorOptions': S10['meshFamily']['ExteriorOptions'],
                'expected': {'T3': J['T3'], 'minAngle_deg': ind['minAngle_deg'], 'maxNeighborRatio': ind['maxNeighborRatio'], 'chordsPerCircle': [76, 76, 76], 'qActiveT6Parents': 2443,
                             'nearTipStations': PR['wp1']['expectedNearTipStations'], 'coreRadius_mm': 3.0, 'collarRadius_mm': 3.3,
                             'limits': {'minAngle_deg': 20, 'maxNeighborRatio': 1.8, 'maxT3': 40000}},
                'canonicalDigest': S10['meshFamily']['canonicalDigest'], 'metadataNotInDigest': S10['meshFamily']['metadataNotInDigest'],
                'protectedBlock': 'g2_lp2b1s11_block (preregistered, 16 checks: direct analytic collar/inner ring/kernel/T6/nodal q/q support/banks + local-frame '
                                  'invariants versus the accepted S10 MESH) and g2_lp2b1s11_phase on the solve mesh'},
 'bvp': S10['bvp'], 'qAnnuli_mm': S10['qAnnuli_mm'], 'geometry': S10['geometry'], 'ringProximityGuard': S10['ringProximityGuard'], 'resources': S10['resources'],
 'tolerances': {'nodeMatch_mm': 1e-9, 'mtsStationarity_rel': PR['tolerances']['mtsStationarity_rel'],
                'note': 'no equivalence criterion on the target; no same-geometry baseline exists (WP1 preregistration)'},
 'physics': S10['physics'],
 'acceptance': ['target qualification (accepted S10 parent pins/links/identity, independent signed MTS, forecast tip bitwise = pin = S10 TERMINAL candidate, '
                'guide gaps and ring distances bitwise = pins, nominal clearance and 1 mm guard MATRIX_ADVANCE)',
                'pre-admission 7 GiB memory gate, then g2_lp1_admit_state (5 GiB guard, no partial-state retry) with the campaign ledger ADMIT (exactly one, key soft1_S11)',
                'g2_lp2b1s11_admit PASS (WP1 attempt 40/40, canonical and metadata = WP1 pins, 14 arrays = WP1 qualification, pairing 10/10, audit 34/34, four-mask phase '
                'audit, 76 chords, protected block 16/16, phase areas, 57 near-tip stations) and expected T3/min angle/max ratio exactly',
                'actual-polygon clearance on the 0.40 mm clearance geometry and the 1 mm guide-to-every-ring guard: MATRIX_ADVANCE (as LP2-A3 computeState)',
                '7 GiB and 5 GiB memory gates before the solve', 'all 16 g2_m4b_sif_partial gates (K.pass)',
                'KI > 0 and admissible tensile MTS root (status OK, stationarity <= 1e-12)',
                'kink admissibility recorded (as LP2-A3)', 'STATE written only after all of the above; TERMINAL with the S12 forecast for information only'],
 'protected': {'previousUnionFiles': 918, 'previousUnionManifestSHA256': 'e1ed9be06011cb3e430386ce193b36ea2e779afb8d89e8eee610c60ad94b2d39', 's10CampaignOutputs': 16},
 'historicalRoots': ['outputs/' + d for d in hist],
 'authorization': {'goPath': 'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json', 'goPresent': False, 'decision': 'GO_LP2B1_S11', 'campaignId': 'G2-LP2B1-S11-001',
                   'campaignScope': 'LP2B1_S11_SOFT1_SINGLE_STATE_0p40', 'runName': 'run_lp2b1_s11_v1', 'runRoot': 'outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1',
                   'receiptRoot': 'outputs/g2_lp2b1_s11_receipts/G2-LP2B1-S11-001', 'summaryPath': 'outputs/LP2B1S11_CAMPAIGN.json',
                   'forbiddenRunNames': au10['forbiddenRunNames'] + [au10['runName']], 'forbiddenCampaignIds': au10['forbiddenCampaignIds'] + [au10['campaignId']],
                   'contractEvidenceDir': 'docs/research/G2_LP2B1S11_evidence/',
                   'activation': 'GO file only, committed directly on the reviewed head (validator: ancestor + HEAD~1 == approvedHead + sole changed file, via g2_lp2a2_git); '
                                 'single external entry g2_lp2b1s11_external_run writes the ledger RECEIPT; the driver refuses a physical call without it',
                   'resumption': 'none'},
 'records': {'run': ['soft1/S11/GEOMETRY_h040/ATTEMPT.json', 'soft1/S11/GEOMETRY_h040/ATTEMPT_ARRAYS.mat', 'soft1/S11/MESH.mat', 'soft1/S11/PHASE.mat', 'soft1/S11/PHASE.mat.manifest.json',
                     'soft1/S11/SOLUTION.mat', 'soft1/S11/SOLUTION.mat.manifest.json', 'soft1/S11/STATE.mat', 'soft1/S11/STATE.mat.manifest.json', 'soft1/TERMINAL.mat', 'soft1/TERMINAL.mat.manifest.json'],
             'ledger': ['RECEIPT.mat', 'RECEIPT.mat.manifest.json', 'ADMIT_soft1_S11.mat', 'ADMIT_soft1_S11.mat.manifest.json'],
             'onFailure': 'HOLD.json in soft1/S11 (never overwritten); partial records preserved; no TERMINAL, no STATE'},
 'excluded': ['physical FEM during readiness', 'live GO during readiness', 'new STATE during readiness', 'S12 mesh, admission or solve', 'other seed spacings',
              'a same-geometry baseline or reference-equivalence experiment', 'LP2-B2', 'retries, resumption or fallback', 'alteration of any historical record', 'merges']}
open(out, 'w', encoding='utf-8', newline='\n').write(json.dumps(P, indent=1) + '\n')
print('policy written', out, hashlib.sha256(open(out, 'rb').read()).hexdigest(), 'historicalRoots', len(hist))
