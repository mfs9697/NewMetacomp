"""LP2-B2.1-WP3-PREP: write (1) the frozen input contract matlab/g2/lp2b2w3/W3_INPUT_CONTRACT.json, (2) the per-candidate S12 acceptance matrix
docs/research/G2_LP2B2_1_evidence/w3/S12_ACCEPTANCE_MATRIX.json and (3) the readiness record matlab/g2/lp2b2w3/G2_LP2B2_1_W3_READINESS.json
(status W3_PREPARED_NOT_RELEASED; budget consumed 5 / cap 5; proposed cap 9 NOT authorized). Every value is copied from an accepted record or
from the preparation results (prep1 analysis, independent checks) and cross-checked; nothing is searched or tuned.
usage: python -P lp2b2w3_make_readiness.py <execRepo> <independentDir> <outRepo>"""
import hashlib, json, math, os, re, sys
R, IND, O = sys.argv[1:4]
P = lambda *a: os.path.join(R, *a); J = lambda p: json.load(open(p, encoding='utf-8')); fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
pin = lambda rel: {'path': rel, 'sha256': fsha(P(*rel.split('/')))}
SPEC = 'matlab/g2/lp2b2w3/G2_LP2B2_1_W3_PREP_SPEC.json'; V2 = 'matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json'; V2B = 'matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json'
E4R = 'matlab/g2/lp2b2v2d/G2_LP2B2_1_V2D_E4_READINESS.json'; AN = 'outputs/g2_lp2b2_1_w3/prep1/analysis/W3_ANALYSIS.json'; CG = 'outputs/g2_lp2b2_1_w3/prep1/W3_PREP1_CALLGRAPH.json'
S, pv2, pv2b, pe4, A = J(P(*SPEC.split('/'))), J(P(*V2.split('/'))), J(P(*V2B.split('/'))), J(P(*E4R.split('/'))), J(P(*AN.split('/')))
IR = {n: J(os.path.join(IND, n)) for n in ('W3_REPRODUCE_INDEPENDENT.json', 'W3_DESIGN_INDEPENDENT.json', 'W3_CANDIDATES_CLEARANCE.json')}
assert A['pass'] and A['outcome'] == 'W3_ANALYTIC_READY' and all(IR[n]['pass'] for n in IR)
order = S['order']; E4 = J(P('outputs', 'g2_lp2b2_1_v2', 'experiment_v2d_e4', 'E4', 'ARM.json')); E4C = J(P('outputs', 'g2_lp2b2_1_v2', 'experiment_v2d_e4', 'E4CAD', 'ARM.json'))
# ---- (1) input contract
ext = open(P('matlab', 'g2', 'lp2b2v2d', 'g2_lp2b2v2d_exterior_mesh.m'), encoding='utf-8').read().splitlines()
ret = next(i for i, l in enumerate(ext) if l.startswith('if o.CADOnly'))
asg = lambda L: set(re.findall(r"R\.summary\.([A-Za-z0-9_]+)\s*=", '\n'.join(L))) | set(re.findall(r"R\.summary=struct\('([A-Za-z0-9_]+)'", '\n'.join(L)))
meshOnly = sorted(asg(ext[ret + 1:]) - asg(ext[:ret])); assert meshOnly == sorted(k for k in E4['exterior']['summary'] if k not in E4C['v2d']['summary'])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import lp2b2w3_binding as B
op = S['controls']; c4 = E4['exterior']['summary']['controls']
planned = {'Hmin_mm': op['Hmin_mm'], 'Hmax_mm': op['Hmax_mm'], 'Hgrad': op['Hgrad'], 'lipHedge_mm': op['Hedge_mm'], 'guideHface_mm': op['GuideHface_mm'], 'rimHedge_mm': c4['rimHedge_mm'],
           'tipGuideRadius_mm': [], 'tipGuideHface_mm': op['TipGuideHface_mm'], 'envelopeHface_mm': op['EnvelopeHface_mm'], 'envelopeBuffer_mm': [0, 1], 'envelopeRadii_mm': [15, 20.05]}
assert planned == c4 and abs(c4['rimHedge_mm'] - 2 * 3.3 * math.sin(math.pi / 64)) <= 1e-15
X = 'outputs/g2_lp2b2_1_w3/prep1/analysis/export'; cases = {}
for c in order:
    env = A['cases'][c]['design']['envelope']; assert env['T'] == A['cases'][c]['reproduction']['tip_mm'] and env['r1'] == 15 and env['r2'] == 20.05 and env['b'] == [0, 1]
    cases[c] = {'stateSHA256': S['parentPins'][c]['state'], 'terminalSHA256': S['parentPins'][c]['terminal'],
                'envelope': {'tip_mm': env['T'], 'centre_mm': env['c'], 'r1_mm': env['r1'], 'r2_mm': env['r2'], 'buffers_mm': env['b']},
                'parentPolygons': {f'{k}{i}': pin(f'{X}/{c}_{k}{i}.f64') for k in ('ring', 'hole') for i in (1, 2, 3)}, 's12Polyline': pin(f'{X}/{c}_S12_poly.f64')}
SOLVER = ['g2_m4b_sif_partial', 'g2_t6_elasticity', 'g2_t6_elasticity_phase', 'g2_sif_interaction', 'g2_sif_cod', 'g2_sif_cod_banks', 'g2_lp1_admit_state', 'g2_material_sif_on_mesh', 'g2_trajectory_sif_on_mesh']
contract = {'schema': 'NewMetacomp.G2.LP2B2_1.W3InputContract.v1', 'status': 'FROZEN_PROSPECTIVE',
            'purpose': 'the actual mesher options and CAD of every W3 arm are bound to THIS separately frozen contract, never to a field undefined in the CAD-only record',
            'cadSummaryFields': B.CAD13, 'subdivisionFields': B.SUB7, 'meshOnlySummaryFields': meshOnly, 'cadRecordFields': sorted(E4C['v2d']['cad']),
            'controlFields': sorted(planned, key=list(c4).index), 'plannedControls': planned,
            'plannedSummary': {'ringHedge_mm': op['RingHedge_mm'], 'holeHedge_mm': op['HoleHedge_mm'], 'seedSpacing_mm': op['SeedSpacing_mm'], 'hface': {'rings': 1.5, 'envelope': 1.5},
                               'cadFaces': 5, 'hedgeEdges.rings': [76, 76, 76], 'hedgeEdges.holes': [152, 152, 152], 'hedgeEdges.rim': 64},
            'plannedMeshSummary': {'channelHalfWidth_mm': op['ChannelHalfWidth_mm'], 'rimRadius_mm': 3.3, 'rimChord_mm': c4['rimHedge_mm']},
            'plannedSubdivision': {'ring': {'subArcs': [76, 76, 76]}, 'hole': {'subArcs': [152, 152, 152]}, 'breakpointMismatchMax_mm': 1e-12},
            'protectedGeometry': {'coreRadius_mm': 3.0, 'collarRadius_mm': 3.3, 'blockElements': 2916, 'qAnnuli_mm': J(P('outputs', 'g2_lp2b2_1_v1', 'wp0_freeze_v1', 'S12_CANDIDATES.json'))['geometry']['qAnnuli_mm'],
                                  'qActiveParents': 2443, 'tipSideBuffer_mm': 0, 'ringSideBuffer_mm': 1},
            'expectedAccounting': {'cad': {'generateMeshMethodCalls': 0, 'generateMeshRegexTotal': 0, 'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0},
                                   'mesh': {'generateMeshMethodCalls': 1, 'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0}},
            'solverFunctions': SOLVER, 'cases': cases, 'sources': {'spec': pin(SPEC), 'analysis': pin(AN), 'e4ArmControls': pin('outputs/g2_lp2b2_1_v2/experiment_v2d_e4/E4/ARM.json')}}
CJ = os.path.join(O, 'matlab', 'g2', 'lp2b2w3', 'W3_INPUT_CONTRACT.json'); json.dump(contract, open(CJ, 'x', encoding='utf-8', newline='\n'), indent=1)
# ---- (2) acceptance matrix
pred = pv2b['pilot']['predictions']; CL = IR['W3_CANDIDATES_CLEARANCE.json']['cases']; frozen = J(P('outputs', 'g2_lp2b2_1_v1', 'wp0_freeze_v1', 'S12_CANDIDATES.json'))['cases']
def row(cat, gate, stage, src, expected, note=''):
    return {'category': cat, 'gate': gate, 'stage': stage, 'verifier': src, 'expected': expected, 'note': note}
ALL = {c: 'true' for c in order}
rows = []
for g in sorted(A['cases']['H']['design']['gates']):
    rows.append(row('Analytical envelope feasibility', g, 'PREP (done)', 'MATLAB g2_lp2b2v2_design + Python lp2b2v2_design_check', {c: f"true (prep1: {A['cases'][c]['design']['gates'][g]})" for c in order}))
for g in ('inheritedSeedingPassed', 'minSpacingBothBanksAtLeastHmin', 'forcedMismatchAtMost2w', 'oneEnvelopeCrossingPair', 'noGuideCrossing', 'forcedAreExactCrossings', 'forcedNotAtVertex', 'stationsStrictlyOrdered', 'pairedSegments'):
    rows.append(row('Paired crack-bank stations (pre-CAD)', g, 'PREP (done)', 'MATLAB g2_lp2b2v2_seedcheck (v2) = v2d SeedOnly; Python re-implementation', {c: f"true (prep1: {A['cases'][c]['seed']['checks'][g]})" for c in order}))
CADB = ['stageReady', 'ringSubdivision', 'holeSubdivision', 'ringParentsExact', 'holeParentsExact', 'cadExact', 'fiveFaces', 'ringEdges76', 'holeEdges152', 'oneEnvelopeCrossingPair', 'seedSpacing040',
        'seedRecordEqualsReadiness', 'ringHedge175', 'holeHedge031', 'holeHedgeAboveLongestSubArc', 'ringHedgeAboveLongestSubArc']
catCad = {'cadExact': 'Exact CAD partition and face identification', 'fiveFaces': 'Exact CAD partition and face identification', 'stageReady': 'Exact CAD partition and face identification',
          'oneEnvelopeCrossingPair': 'Paired crack-bank stations', 'seedSpacing040': 'Paired crack-bank stations', 'seedRecordEqualsReadiness': 'Paired crack-bank stations'}
for g in CADB:
    rows.append(row(catCad.get(g, 'Ring and hole boundary preservation'), 'CAD.' + g, 'CAD arm', 'MATLAB g2_lp2b2w3_pilot (CAD)', ALL))
VER = {'v01_parents': 'Ring and hole boundary preservation', 'v02_holeArcs': 'Ring and hole boundary preservation', 'v03_holeChain': 'Parent-coordinate tolerance 1e-12 mm',
       'v04_ringArcs': 'Ring and hole boundary preservation', 'v05_ringChain': 'Parent-coordinate tolerance 1e-12 mm', 'v06_envelope': 'Exact CAD partition and face identification',
       'v07_faceAreas': 'Phase ownership and areas', 'v08_physical': 'Unique support and load nodes', 'v09_edgeIDs': 'Exact CAD partition and face identification', 'v10_subdivision': 'Parent-coordinate tolerance 1e-12 mm'}
for g, cat in VER.items():
    rows.append(row(cat, 'CADVERIFY.' + g, 'CAD arm', 'Python lp2b2w3_cad_verify (independent dl)', ALL))
for g in ('b01_schemaCad', 'b07_plannedSummaryCad', 'b05_subdivisionCad', 'b08_parentsCad', 'b09_envelopeCad', 'b10_identityCad', 'b11_accountingCad'):
    rows.append(row('Corrected CAD-binding safeguard (CAD-only domain)', 'BIND.' + g, 'CAD arm', 'Python lp2b2w3_binding.cad_only', ALL))
for g in ('b01_schemaCad', 'b02_schemaMesh', 'b03_cad13', 'b04_cadRecord', 'b05_subdivision', 'b06_controls', 'b07_plannedSummary', 'b08_parents', 'b09_envelope', 'b10_identity', 'b11_accountingCad', 'b12_accountingMesh'):
    rows.append(row('Corrected CAD-binding safeguard (CAD -> mesh)', 'BIND.' + g, 'MESH arm', 'Python lp2b2w3_binding.bind', ALL))
CATQ = {'Q03_minAngleAtLeast20': 'Minimum triangle angle 20 deg', 'Q04_maxNeighborRatioAtMost1p8': 'Edge-neighbour longest-edge ratio 1.8', 'Q11_T3Budget': 'T3 count <= 40,000',
        'Q05_allAreasPositive': 'Mesh topology and positive areas', 'Q06_noNonmanifoldEdges': 'Mesh topology and positive areas', 'Q07_eulerMinus2': 'Mesh topology and positive areas',
        'Q08_fourBoundaryLoops': 'Mesh topology and positive areas', 'Q09_allQAnnuliInsideCore': 'Integration domains and matrix ownership', 'B_A7_blockT6': 'Straight-sided T6 geometry',
        'A01_pairingP1toP10': 'Paired crack-bank stations', 'S01_actualSeedSpacingBothBanks': 'Paired crack-bank stations', 'B_nearTipStations57': 'Paired crack-bank stations',
        'A06_chords76': 'Ring and hole boundary preservation', 'A12_physicalClearance': 'Physical crack-to-interface clearance', 'C_P3_ringClearance': 'Physical crack-to-interface clearance',
        'C_P4_wholeElements': 'Physical crack-to-interface clearance', 'C_P6_singleRing': 'Physical crack-to-interface clearance', 'C_P7_physical': 'Physical crack-to-interface clearance',
        'C_P1_blockMatrix': 'Integration domains and matrix ownership', 'C_P2_qSupportMatrix': 'Integration domains and matrix ownership', 'E07_qSupportOwnerFree': 'Integration domains and matrix ownership',
        'E02_cadExactPartition': 'Exact CAD partition and face identification', 'E03_fiveFacesIdentified': 'Exact CAD partition and face identification', 'E04_oneEnvelopeCrossingPair': 'Paired crack-bank stations'}
LEG = {'L01_legacyAuditorK9AsPredicted': lambda c: f"true; legacy K9 = {str(pred[c]['K9']).lower()} (expected)", 'L04_legacyClearanceTipGuideAsPredicted': lambda c: f"true; HOLD_TIP_GUIDE = {str(pred[c]['clearanceHoldTipGuide']).lower()} (expected)",
       'L05_legacyClassificationAsFrozen': lambda c: f"true; classification = {frozen[c]['legacy']['classification']} (frozen S12 TERMINAL)",
       'L02_legacyPhase15AsPredicted': lambda c: 'true; legacy 15 mm phase audit ' + ('passes' if pred[c]['legacyPhase15Pass_ifRingPolygonsUnchanged'] else 'fails exactly by ' + ','.join(pred[c]['legacyStage15FailedIfRingPolygonsUnchanged'])) + ' (expected)',
       'E01_designGatesPass': lambda c: 'true; D01-D19 pass for the S12 candidate (prep1)'}
for g in pv2b['pilot']['checkNames']:
    if g in LEG:
        cat = 'S12 semantics of a diagnostic informative on the E4 S11 fixture' if g in ('L01_legacyAuditorK9AsPredicted', 'L04_legacyClearanceTipGuideAsPredicted', 'L05_legacyClassificationAsFrozen', 'E01_designGatesPass') else 'Legacy gate equal to prediction'
        rows.append(row(cat, 'CHECK64.' + g, 'MESH arm', 'MATLAB g2_lp2b2v2d_checks', {c: LEG[g](c) for c in order}, 'STRICT on S12; no fixture exception carried over'))
    else:
        cat = CATQ.get(g, 'Protected near-tip block' if g.startswith('B_') else ('Phase ownership and areas' if g.startswith(('A07', 'A08', 'A09', 'A10', 'A11', 'A05', 'C_P5', 'C_P0', 'A04')) else 'Inherited check'))
        rows.append(row(cat, 'CHECK64.' + g, 'MESH arm', 'MATLAB g2_lp2b2v2d_checks', ALL, 'STRICT'))
for g in ('I1_count76', 'I2_parentCoordinates', 'I3_noUncontrolledNodes', 'I4_ownershipSides', 'I5_equalCountsAllRings'):
    rows.append(row('Material-interface conformity' if g in ('I3_noUncontrolledNodes', 'I4_ownershipSides') else ('Parent-coordinate tolerance 1e-12 mm' if g == 'I2_parentCoordinates' else 'Ring and hole boundary preservation'), 'RING.' + g, 'MESH arm', 'MATLAB interface_check_v2 + Python interface_verify_v2', ALL))
for g in ('H1_count152', 'H2_parentCoordinates', 'H3_noUncontrolledNodes', 'H4_voidSideOwnership', 'H5_equalCountsAllHoles'):
    rows.append(row('Material-interface conformity' if g in ('H3_noUncontrolledNodes', 'H4_voidSideOwnership') else ('Parent-coordinate tolerance 1e-12 mm' if g == 'H2_parentCoordinates' else 'Ring and hole boundary preservation'), 'HOLE.' + g, 'MESH arm', 'MATLAB hole_check + Python hole_verify', ALL))
AUC = {'A_arrays': 'Mesh topology and positive areas', 'A_straightT6PositiveJacobian': 'Straight-sided T6 geometry', 'Q_quality': 'Minimum angle / ratio / T3', 'E_envelopeRealizedConforming': 'Material-interface conformity',
       'R_ringHoleConforming': 'Ring and hole boundary preservation', 'P_phaseOwnersLabelsAreas': 'Phase ownership and areas', 'B_protectedBlock': 'Protected near-tip block',
       'I_integrationDomainsExact': 'Integration domains and matrix ownership', 'C_ringPolygonClearance': 'Physical crack-to-interface clearance'}
for g in pe4['e4']['auditHard']:
    rows.append(row(AUC.get(g, 'Independent audit'), 'AUDIT.' + g, 'MESH arm', 'Python lp2b2v2_pilot_audit (independent arrays)', ALL))
rows.append(row('Unique support and load nodes', 'ACCEPT.bcNodes', 'MESH arm', 'Python lp2b2w3_accept (exports)', ALL, 'exactly one node each at pin (25.4,0), roller (482.6,0), load (254,203.2)'))
rows.append(row('Phase ownership and areas', 'ACCEPT.phaseAreas', 'MESH arm', 'Python lp2b2w3_accept (exports)', ALL, 'owned ring area = parent 76-gon - parent 152-gon (<= 1e-9 mm2)'))
rows.append(row('Physical crack-to-interface clearance', 'PREP.fullPolylineClearance', 'PREP (done)', 'Python lp2b2_candidates_check (actual polygons, segment-segment)',
                {c: f"polyline to ring polygons {', '.join(f'{x:.4f}' for x in CL[c]['polylineToRingPolygon_mm'])} mm; to hole polygons {', '.join(f'{x:.4f}' for x in CL[c]['polylineToHolePolygon_mm'])} mm; collar margin {CL[c]['collarMarginToRingPolygon_mm'][0]:.4f}; q margin {CL[c]['qSupportMarginToRingPolygon_mm'][0]:.4f}; tip inside any polygon: {CL[c]['tipInsideAnyRingOrHole']}" for c in order}))
rows.append(row('Expected legacy mesh-family guard outcome (NOT an admission path)', 'LEGACY.originalGuideGuard1mm', 'PREP (recorded)', 'frozen record g2_lp2a3_guard',
                {c: f"FAIL expected (gap {CL[c]['legacyGuideGap_mm'][0]:+.12f} mm < 1 mm); unchanged legacy guard; no STATE / admission in W3" for c in order}, 'mesh-family applicability restriction, distinct from a physical interface encounter'))
matrix = {'schema': 'NewMetacomp.G2.LP2B2_1.S12AcceptanceMatrix.v1', 'cases': order, 'rows': rows, 'rowCount': len(rows),
          'rule': 'every row must hold for the candidate; anything missing, failed or inconsistent -> HOLD; global stop on the first failure; no retry, fallback, repair or tuning',
          'interfacePolicy': 'the envelope family never authorizes a crack advance across a physical material interface: W3 is geometry-only (no STATE, no admission); physical clearance rows are strict'}
MJ = os.path.join(O, 'docs', 'research', 'G2_LP2B2_1_evidence', 'w3', 'S12_ACCEPTANCE_MATRIX.json'); json.dump(matrix, open(MJ, 'x', encoding='utf-8', newline='\n'), indent=1)
# ---- (3) readiness
src = ['matlab/g2/lp2b2w3/g2_lp2b2w3_pilot.m', 'matlab/g2/lp2b2w3/g2_lp2b2w3_reproduce.m', 'matlab/g2/lp2b2w3/s_lp2b2w3_template.m', 'matlab/g2/lp2b2v2d/g2_lp2b2v2d_exterior_mesh.m',
       'matlab/g2/lp2b2v2d/g2_lp2b2v2d_join.m', 'matlab/g2/lp2b2v2d/g2_lp2b2v2d_checks.m', 'matlab/g2/lp2b2v2d/g2_lp2b2v2d_hole_check.m', 'matlab/g2/lp2b2v2d/g2_lp2b2v2d_circle_subdivide.m',
       'matlab/g2/lp2b2v2c/g2_lp2b2v2c_interface_check_v2.m', 'matlab/g2/lp2b2v2/g2_lp2b2v2_design.m', 'matlab/g2/lp2b2v2/g2_lp2b2v2_envelope.m', 'matlab/g2/lp2b2v2/g2_lp2b2v2_seedcheck.m',
       'matlab/g2/lp2b2v2/g2_lp2b2v2_checks.m', 'matlab/g2/lp2b2v2/g2_lp2b2v2_exterior_mesh.m', 'matlab/g2/lp2b2v2b/g2_lp2b2v2b_init.m', 'matlab/g2/lp2b2/g2_lp2b2_checks.m', 'matlab/g2/g2_pde_toolbox_preflight.m']
ver = {'binding': 'scripts/g2/lp2b2w3/lp2b2w3_binding.py', 'accept': 'scripts/g2/lp2b2w3/lp2b2w3_accept.py', 'cadVerify': 'scripts/g2/lp2b2w3/lp2b2w3_cad_verify.py', 'gates': 'scripts/g2/lp2b2w3/lp2b2w3_gates.py',
       'protected': 'scripts/g2/lp2b2w3/lp2b2w3_protected.py', 'archives': 'scripts/g2/lp2b2w3/lp2b2w3_archives.py', 'interface': 'scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify_v2.py',
       'holes': 'scripts/g2/lp2b2v2d/lp2b2v2d_hole_verify.py', 'audit': 'scripts/g2/lp2b2v2/lp2b2v2_pilot_audit.py', 'reproduceCheck': 'scripts/g2/lp2b2w3/lp2b2w3_reproduce_check.py'}
seed = {c: {k: A['cases'][c]['seed'][k] for k in ('minSpacingUpper_mm', 'minSpacingLower_mm', 'minSpacingUpperAt', 'minSpacingLowerAt', 'seedCount', 'forcedMismatch_mm', 'forcedToVertexSeed_mm')} for c in order}
rd = {'schema': 'NewMetacomp.G2.LP2B2_1.W3Readiness.v1', 'status': 'W3_PREPARED_NOT_RELEASED',
      'authority': {'authorization': 'https://github.com/mfs9697/NewMetacomp/pull/86#issuecomment-7302904926', 'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6126198385',
                    'startHead': 'ab1bba443f4426d38f9eced3f86c3e4df96c8209', 'issues': S['authority']['issues'], 'r6Adjudication': 'docs/research/G2_LP2B2_1_evidence/r6/E4_ADJUDICATION.json'},
      'scope': 'readiness only: NO S12 CAD, NO mesh, NO FEM, NO SIF / G, NO GO, NO admission / STATE, NO S13, NO B2.2-B2.4, NO merge; execution requires an independent review and a separate investigator release (budget 5 -> 9)',
      'wp0': {'freeze': pv2['wp0']['freeze'], 'soft2ParentSHA256': S['parentPins']['soft2']['state'], 'soft2PinDisclosure': S['soft2PinDisclosure']},
      'wp1': {'parameters': pv2['wp1']['parameters'], 'designRecords': pv2['wp1']['designRecords'], 'designRecordsSource': pin(V2)},
      'pilot': {'controls': op, 'checkNames': pv2b['pilot']['checkNames'], 'checksTotal': 64, 'limits': pv2b['pilot']['limits'], 'blockTolerances': pv2b['pilot']['blockTolerances'],
                'phaseAreaRelTol': pv2b['pilot']['phaseAreaRelTol'], 'nearTipStations': pv2b['pilot']['nearTipStations'], 'reference': pv2b['pilot']['reference'], 'predictions': pred,
                'applicable64': pv2b['pilot']['checkNames'], 'informative64': [],
                'applicabilityNote': 'ALL 64 checks are applicable on S12. L01 / L04 / L05 / E01 were informative only on the E4 S11 fixture (they compare with S12 predictions); on the S12 candidates they are strict.'},
      'campaign': {'order': order, 'parentPins': S['parentPins'], 'seed': seed, 'seedSpacing': S['seedSpacing'], 'cadBooleans': CADB, 'auditHard': pe4['e4']['auditHard'],
                   'entryPoint': 'g2_lp2b2w3_pilot(armKind, caseId, C, wr, rsha, rel, relsha, outRoot)', 'driverTemplate': pin('matlab/g2/lp2b2w3/s_lp2b2w3_template.m'),
                   'placeholders': ['__HEAD__', '__RSHA__', '__RELPATH__', '__RELSHA__', '__ARMKIND__', '__CASE__'], 'outputRoot': 'outputs/g2_lp2b2_1_w3/campaign',
                   'sequence': ['CAD H', 'CAD stiff13', 'CAD soft2', 'CAD soft1', 'independent acceptance of the four CAD constructions (CAD_ACCEPTANCE.json, reviewed, pinned in the MESH release)',
                                'MESH H', 'MESH stiff13', 'MESH soft2', 'MESH soft1'],
                   'stopRule': 'global stop on the first failure of any arm, verifier or gate; one attempt per arm; no retry, fallback, repair, tuning or parameter change',
                   'meshBudget': {'consumed': 5, 'cap': 5, 'proposedCap': 9, 'proposedNew': 4, 'authorized': False}},
      'contract': pin('matlab/g2/lp2b2w3/W3_INPUT_CONTRACT.json'.replace('/', '/')) if False else {'path': 'matlab/g2/lp2b2w3/W3_INPUT_CONTRACT.json', 'sha256': fsha(CJ)},
      'acceptanceMatrix': {'path': 'docs/research/G2_LP2B2_1_evidence/w3/S12_ACCEPTANCE_MATRIX.json', 'sha256': fsha(MJ), 'rows': len(rows)},
      'verifiers': {k: pin(v) for k, v in ver.items()}, 'sourcePins': {s: fsha(P(*s.split('/'))) for s in src},
      'prep': {'spec': pin(SPEC), 'analysis': pin(AN), 'callgraph': pin(CG), 'independent': {n: hashlib.sha256(open(os.path.join(IND, n), 'rb').read()).hexdigest() for n in IR}},
      'legacyExpected': {c: {'originalGuideGuardPass': False, 'guideGap_mm': CL[c]['legacyGuideGap_mm'], 'K9': pred[c]['K9'], 'holdTipGuide': pred[c]['clearanceHoldTipGuide'],
                             'legacyClassification': frozen[c]['legacy']['classification'], 'legacyPhase15Pass': pred[c]['legacyPhase15Pass_ifRingPolygonsUnchanged'],
                             'activeRing1': bool(frozen[c]['mask'][0])} for c in order},
      'physicalInterface': 'geometry-only: no crack advance, no STATE, no admission; every physical clearance gate strict; the legacy 1 mm guide guard is unchanged and no legacy admission path is bypassed',
      'procedure': ['independent review of the exact readiness commit; separate investigator release record (schema NewMetacomp.G2.LP2B2_1.W3Release.v1, budget consumedBefore 5 / cap 9, armKinds)',
                    'manifest committed before the first MATLAB session; exec clone exactly at the reviewed commit and clean',
                    'pre-start check (>= 8.2 GiB free, no MATLAB process, removable D:) before EACH MATLAB session; one session at a time',
                    'per CAD arm: driver -> lp2b2w3_cad_verify -> lp2b2w3_protected guard -> lp2b2w3_accept --cad; stop on the first HOLD',
                    'after the four CAD arms: lp2b2w3_gates cad-acceptance -> independent review -> MESH release pinning CAD_ACCEPTANCE.json',
                    'per MESH arm: lp2b2w3_gates mesh-gate -> driver -> interface verify --attempt -> hole verify --attempt -> audit (lp2b2v2_pilot_audit.py <export> <ARM.json> <freeze> <case>) -> protected guard -> lp2b2w3_accept --mesh',
                    'archive outputs/g2_lp2b2_1_w3/campaign on both devices; extend the protection ledger with a new versioned checker'],
      'releaseRequires': 'independent scientific review of this readiness and an explicit investigator release including the budget extension 5 -> 9',
      'meshesGenerated': 0, 'cadBuilds': 0, 'physicalSolves': 0}
RJ = os.path.join(O, 'matlab', 'g2', 'lp2b2w3', 'G2_LP2B2_1_W3_READINESS.json'); json.dump(rd, open(RJ, 'x', encoding='utf-8', newline='\n'), indent=1)
print('CONTRACT', fsha(CJ)); print('MATRIX', fsha(MJ), len(rows)); print('READINESS', fsha(RJ))
