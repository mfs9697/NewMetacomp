"""Write matlab/g2/lp2b1s11/G2_LP2B1S11_PREREG_v1.json (LP2-B1-S11 WP0/WP1 preregistration, geometry only, not authorizing).
All target values are the assignment values (issue #83); every pinned file is re-hashed in <execRepo> and must equal its pin;
the lp2b1s11 source digest is computed from <sourceRepo> (the same rule as g2_lp2b1s10_context folderDigest).
usage: python -I lp2b1s11_make_prereg.py <execRepo> <sourceRepo>"""
import hashlib, json, os, sys
R, W = sys.argv[1:3]


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def pin(rel, sha):
    got = fsha(os.path.join(R, *rel.split('/')))
    assert got == sha, (rel, got, sha)
    return {'path': rel, 'sha256': sha}


def folder(d):
    names = sorted(n for n in os.listdir(d) if n.endswith('.m'))
    return hashlib.sha256('\n'.join(f'{n} {fsha(os.path.join(d, n))}' for n in names).encode('utf-8')).hexdigest()


RUN = 'outputs/g2_lp2b1_s10_v1/run_lp2b1_s10_v1/soft1'; LED = 'outputs/g2_lp2b1_s10_receipts/G2-LP2B1-S10-001'
summ = json.load(open(os.path.join(R, 'outputs', 'LP2B1S10_CAMPAIGN.json'), encoding='utf-8'))
def tokens(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k == 'token' and isinstance(v, str):
                yield v
            yield from tokens(v)
    elif isinstance(x, list):
        for v in x:
            yield from tokens(v)


ts = set(tokens(summ)); assert len(ts) == 1 and next(iter(ts)).startswith('G2LP2B1S10|'), ts
tok = ts.pop()
rec = lambda base, r, _unused: {'record': pin(f'{base}/{r}', PINS[r]), 'manifest': pin(f'{base}/{r}.manifest.json', PINS[r + '.manifest.json'])}
PINS = {'STATE.mat': '58705b2db430caf5eb98224153445da131a9a2af8a3622373a72b5a9f5cb50f3', 'STATE.mat.manifest.json': '77fcb332f3fa442d97269650ead29468682b9e660f86636d5ce6a1278f480838',
        'PHASE.mat': '7e857c7257541438e35e29aff3606f33d9c1b7842ea511790b92cb9eecfcd30f', 'PHASE.mat.manifest.json': 'bddb347f0f84deb406c5723e4f5c3e98775a003aec77d0a132ba80c41eb70221',
        'SOLUTION.mat': '143f37175121af8633791f736b7b74ea700052800529b925b00899f8fb6091f4', 'SOLUTION.mat.manifest.json': 'ded288fe96134e829609db69753c9c229132a1d22890819ece8ad7ad848fa3ed',
        'TERMINAL.mat': 'c27e75ed6d896a8158b37a40ffcd96936a62a334e3b82d2c87afec113e4eefef', 'TERMINAL.mat.manifest.json': 'd782c0b61511641529942c529763f24b397d17ca388c51e2075840f68523660b',
        'ADMIT_soft1_S10.mat': '477378641d525a59085e3f62769976d3eeb23813c9ac42f2f2a1c6b7b770d14a', 'ADMIT_soft1_S10.mat.manifest.json': '2514b5193cfdcc78e57e51e25851c6815b4d0f1fc73be72e41be6cbaca7d75a7',
        'RECEIPT.mat': '8d3073771c62e498f002c318120305ee6f7f30469ce6b7767edcbb8052d27b47', 'RECEIPT.mat.manifest.json': 'b5bd353e4c199bd00ab1eda9bcc89848997b1576eb54d334b49f58713a2ff40e'}
MESH = pin(f'{RUN}/S10/MESH.mat', '25de8c89aa60f0e6845540abfccf9e5e537accf0c7d7022404d401564264e481')
CHECKS = ['independentAgreesWithJoin', 'join13', 'independentMinAngleAtLeast20', 'independentMaxNeighborRatioAtMost1p8', 'independentAllAreasPositive',
          'independentNoNonmanifoldEdges', 'eulerCharacteristicMinus2', 'fourBoundaryLoops',
          'block_A1_layout', 'block_A2_frame', 'block_A3_collarOuter', 'block_A4_innerRing', 'block_A5_collarTopology', 'block_A6_kernel', 'block_A7_blockT6',
          'block_A8_nodalQ', 'block_A9_qActive', 'block_A10_banks', 'block_X1_blockTopology', 'block_X2_blockLocal', 'block_X3_blockT6Local', 'block_X4_qRows',
          'block_X5_qLocal', 'block_X6_nearTipBanks', 'allQAnnuliInsideCore', 'exactPolylineTangent', 'pairingP1toP10', 'kinkedAudit34', 'phaseAuditFourMasks',
          'ownerReMap', 'chords76', 'T3Budget', 'actualClearanceMatrixAdvance', 'nominalClearanceMatrixAdvance', 'guide1mmEveryRing',
          'phase_positiveAreas', 'phase_ringAnnuliTiled', 'phase_totalArea', 'phase_activeAreaEqualsActiveAnnuli', 'phase_counts']
assert len(CHECKS) == 40 == len(set(CHECKS))
P = {
    'schema': 'NewMetacomp.G2.LP2B1S11.Preregistration.v1',
    'status': 'PREREGISTERED_GEOMETRY_ONLY_NOT_AUTHORIZING',
    'assignment': 'G2-LP2-B1-S11 - Completion of the Fourth Crack Trajectory (WP0 target qualification, WP1 geometry-only qualification)',
    'authority': {'issue': 'https://github.com/mfs9697/NewMetacomp/issues/83', 'acceptedHead': 'a1c04b1db4d176c024f479de8668915ba26a27b3',
                  'scientificAcceptance': 'https://github.com/mfs9697/NewMetacomp/pull/82#pullrequestreview-6098065652'},
    'scope': 'zero FEM; no GO; no STATE; no admission; one 0.40 mm geometry attempt on the fixed S11 forecast polyline and one deterministic repeat',
    'parent': {
        'kind': 'accepted soft1 S10 of G2-LP2B1-S10-001 (sole authoritative parent; NOT the failed original LP2-A3 S10, NOT the LP2-B1-EQ solution)',
        'STATE': rec(f'{RUN}/S10', 'STATE.mat', None), 'PHASE': rec(f'{RUN}/S10', 'PHASE.mat', None), 'SOLUTION': rec(f'{RUN}/S10', 'SOLUTION.mat', None),
        'TERMINAL': rec(RUN, 'TERMINAL.mat', None), 'ADMIT': rec(LED, 'ADMIT_soft1_S10.mat', None), 'RECEIPT': rec(LED, 'RECEIPT.mat', None),
        'MESH': MESH, 'summary': pin('outputs/LP2B1S10_CAMPAIGN.json', '0f26a8feaafe1984e6f66847dd844fa3404d9e62dfabc0cf42d591aefbd1f6b1'),
        's10Token': tok, 'originalS9StateSHA256': '79ebecbc21b4d9425e3a2b82a9bc17270373a85f2a7c26d11cfe1e7c9b45aec6',
        's10CampaignArchive': {'name': 'NewMetacomp_G2_LP2B1S10_Campaign_20261128.zip', 'sha256': '78a17e5bce134ac14ea5babb1facb3c08ee424da3221bb78c1b081472ceae966',
                               'record': pin('docs/research/G2_LP2B1S10_evidence/campaign/post/LP2B1S10_CAMPAIGN_ARCHIVE_RECORD.json',
                                             fsha(os.path.join(R, 'docs', 'research', 'G2_LP2B1S10_evidence', 'campaign', 'post', 'LP2B1S10_CAMPAIGN_ARCHIVE_RECORD.json')))},
        'nominalGeometry': 'clearanceGeometry stored in the accepted S10 STATE (0.40 mm geometry)'},
    'target': {'caseId': 'soft1', 'stateIndex': 11, 'state': 'S11', 'mask': [1, 0, 0], 'ratio': 0.5, 'increment_mm': 4, 'arc_mm': 69.4,
               'parentMTS_deg': -1.8166691157234713, 'parentHeading_deg': 63.88801331915678, 'expectedHeading_deg_approx': 62.07134420343331,
               'expectedTip_mm': [116.16893588019792, 66.71972087185763], 'expectedVertices': 13,
               'guideRingGap_mm': [2.3160371043270764, 30.92049341118289, 76.77022095949738],
               'nominalRing1Distance_mm': 17.316037104327076, 'actualArchivedRing1PolygonDistance_mm': 17.316493911489047,
               'expectedClassification': 'MATRIX_ADVANCE', 'contact': False,
               'forecastRule': 'g2_lp2_forecast(accepted S10 STATE, LP2-A3 policy); polyline must equal the S10 TERMINAL candidate polyline bitwise'},
    'tolerances': {'mtsStationarity_rel': 1e-12},
    'geometry': {'centres_mm': [[152.4, 69.85], [152.4, 120.65], [152.4, 171.45]], 'holeR_mm': 6.35, 'ringR_mm': 19.05, 'plate_mm': [508, 203.2]},
    'crossGeometryReference': {
        'mesh': MESH,
        'role': 'accepted soft1 S10 MESH of a DIFFERENT geometry; used ONLY for rigid-motion invariants of the protected p010 kernel + collar '
                '(integer topology, local-tip-frame coordinates, element-local q, q-active rows, near-tip bank stations); it is NOT a baseline; '
                'global coordinates are never compared (reported informatively only)',
        'positiveControl': 'g2_lp2b1s11_block on the accepted S10 MESH versus the accepted LP2-A3 soft1 S9 MESH (both directions) and a rigidly moved S10: 16/16; '
                           'six tampered copies fail exactly the targeted checks; g2_lp2b1s11_phase on both accepted meshes: pass'},
    'baselineReplacement': {
        'note': 'S11 has NO same-geometry baseline and NO qualified digest. The six baseline-dependent checks of g2_lp2b1_attempt and the baseline parts of '
                'the LP2-B1-EQ admission are NOT reported as inherited passes; they are replaced prospectively as follows',
        'blockT3RowsIdentical': ['block_A1_layout', 'block_A5_collarTopology', 'block_A6_kernel', 'block_X1_blockTopology'],
        'blockNodesIdentical': ['block_A2_frame', 'block_A3_collarOuter', 'block_A4_innerRing', 'block_X2_blockLocal'],
        'coreT6VertexRowsIdentical': ['block_A7_blockT6', 'block_X3_blockT6Local'],
        'coreT6NodeCoordinatesIdentical': ['block_A7_blockT6', 'block_X3_blockT6Local'],
        'qActive2443Identical': ['block_A9_qActive', 'block_X4_qRows'],
        'nodalQOnBlockIdentical': ['block_A8_nodalQ', 'block_X5_qLocal'],
        'b1eqCanonicalEqualsPin_and_qualificationArraysEqual': 'replaced by the deterministic same-geometry repeat (stage repeat) and the pins written after WP1',
        'b1eqProtectedTopologyVsArchivedMesh': ['block_A10_banks', 'block_X3_blockT6Local', 'block_X6_nearTipBanks'],
        'b1eqRingPolygonsEqualArchived': 'chords76 + actual-polygon clearance on the new mesh; identity with the S10 ring polygons reported informatively',
        'b1eqStationCoverage': ['block_A10_banks', 'block_X6_nearTipBanks']},
    'wp1': {
        'candidates_mm': [0.40], 'retry': False, 'fallback': False, 'ladder': False, 'resumption': False,
        'outputRoot': 'outputs/g2_lp2b1s11_geometry_v1', 'attemptName': 'T_soft1_S11_h040',
        'meshCall': 'UNCHANGED g2_lp2a2_join(P, ExpectedVertices 13, ExpectedTangent t, ExteriorOptions [LP2-A3 options, {SeedSpacing_mm, 0.40}], MaxT3Elements 40000) '
                    'with the accepted S10 code (token equality), guide 15 mm, core 3 mm, collar 3.3 mm',
        'limits': {'minAngle_deg': 20, 'maxNeighborRatio': 1.8, 'maxT3': 40000, 'eulerCharacteristic': -2, 'boundaryLoops': 4},
        'blockTolerances': {'rigid_mm': 1e-9, 'analytic_mm': 1e-12, 'innerRing_mm': 1e-8, 'q_abs': 1e-14, 'node_mm': 1e-9, 'nearTip_mm': 3.3},
        'phaseAreaRelTol': 1e-10,
        'checksTotal': 40, 'checkNames': CHECKS,
        'inheritedBaselineFreeChecks': ['independentAgreesWithJoin', 'join13', 'allQAnnuliInsideCore', 'exactPolylineTangent', 'pairingP1toP10', 'kinkedAudit34',
                                        'phaseAuditFourMasks', 'ownerReMap', 'chords76', 'T3Budget', 'actualClearanceMatrixAdvance',
                                        'nominalClearanceMatrixAdvance', 'guide1mmEveryRing'],
        'expectedNearTipStations': 57,
        'repeat': 'one geometry-only repeat (T_soft1_S11_h040_REPEAT) only after a PASS: 13 arrays + summary (nativeMeshingSeconds excluded) isequal, canonical and '
                  'metadata digests equal, check flags equal, full ATTEMPT record equal except name/startedUTC/endedUTC/joinSeconds/nativeMeshingSeconds/arraysFileSHA256',
        'pinsAfterWP1': 'canonical SHA-256, metadata SHA-256, ATTEMPT_ARRAYS.mat and ATTEMPT.json SHA-256 of the attempt and the repeat, stage records',
        'stopRule': 'any WP0 or WP1 failure: HOLD with exact evidence; no second candidate, no tuning, no FEM'},
    'sourcePins': {'lp2b1s11SourceSHA256': folder(os.path.join(W, 'matlab', 'g2', 'lp2b1s11')),
                   'inherited': 'every inherited source folder is verified by g2_lp2b1s10_context; its recomputed token must equal parent.s10Token'},
    'excluded': ['physical FEM', 'admission', 'live GO', 'new STATE', 'other seed spacings (no 0.45 mm mesh)', 'S12 mesh or solve', 'LP2-B2',
                 'retries, resumption or fallback', 'alteration of any historical record', 'merges']}
out = os.path.join(W, 'matlab', 'g2', 'lp2b1s11', 'G2_LP2B1S11_PREREG_v1.json')
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    json.dump(P, f, indent=1); f.write('\n')
print('PREREG', fsha(out), 'lp2b1s11', P['sourcePins']['lp2b1s11SourceSHA256'], 'token', tok[:40])
