"""LP2-B2.1-WP3-PREP: the FIXTURE input contract and the in-memory record augmentation shared by the zero-mesh self-tests (binding, gates).
Fixture = the accepted soft1 S11 geometry of E4 (state 71deed2b...), envelope g2_lp2b2v2_envelope(T11, 15, 0, c1, 19.05, 1), parent polygons =
the protected R3A exports S11_soft1/stateRing1..3, stateHole1..3. Fixture-specific: expected CAD accounting decsg 2 / geometryFromEdges 2 (the
E4CAD arm also built the v2c reference CAD); the W3 contract expects 1 / 1. Nothing here is used by the W3 campaign itself."""
import copy, hashlib, os
import numpy as np
import lp2b2w3_binding as B
CASE = 'S11soft1fixture'
REF = 'outputs/g2_lp2b2_1_v2/interface_audit_v2c/S11_soft1'
MO = ['PDEToolboxVersion', 'channelHalfWidth_mm', 'controls', 'lipCADEdges', 'lipInteriorNodesPerSegment', 'lipMaxStationGap_mm', 'lipNodesPerBank', 'lipOffsetMaxDistance_mm',
      'lipPairs', 'lipStationMismatch_mm', 'nativeMeshingSeconds', 'nativeNodes', 'nativeT3', 'pairCollapseResidual_mm', 'pairStationResidual_mm', 'rimChord_mm', 'rimNodeCount',
      'rimRadius_mm', 'rimVertexMaxDeviation_mm', 'seedMaxDeviation_mm']
CF = ['Hmin_mm', 'Hmax_mm', 'Hgrad', 'lipHedge_mm', 'guideHface_mm', 'rimHedge_mm', 'tipGuideRadius_mm', 'tipGuideHface_mm', 'envelopeHface_mm', 'envelopeBuffer_mm', 'envelopeRadii_mm']
CR = ['checks', 'crossingVertexDeviation_mm', 'droppedLength_mm', 'droppedPieces', 'envelopeFaceArea_mm2', 'envelopeMinusRingDisk_mm2', 'faceArea_mm2', 'failed', 'minNewEdge_mm', 'pass',
      'pieces', 'ringAnalyticArea_mm2', 'ringDisksInsideEnvelope', 'solidArea_mm2']
SOLVER = ['g2_m4b_sif_partial', 'g2_t6_elasticity', 'g2_t6_elasticity_phase', 'g2_sif_interaction', 'g2_sif_cod', 'g2_sif_cod_banks', 'g2_lp1_admit_state', 'g2_material_sif_on_mesh',
          'g2_trajectory_sif_on_mesh']
_env = {}


def envelope(R):
    if R not in _env:
        x = os.path.join(R, 'outputs', 'g2_lp2b2_1_v2', 'experiment_v2d_e4', 'E4', 'export', 'refPolyline.f64')
        tip = np.fromfile(x, dtype='<f8').reshape((-1, 2), order='F')[-1].tolist()
        _env[R] = {'tip_mm': tip, 'centre_mm': [152.4, 69.85], 'r1_mm': 15, 'r2_mm': 20.05, 'buffers_mm': [0, 1]}
    return copy.deepcopy(_env[R])


def contract(R):
    sha = lambda p: hashlib.sha256(open(os.path.join(R, *p.split('/')), 'rb').read()).hexdigest()
    return {'schema': 'NewMetacomp.G2.LP2B2_1.W3InputContract.fixture', 'cadSummaryFields': list(B.CAD13), 'subdivisionFields': list(B.SUB7), 'meshOnlySummaryFields': list(MO),
            'cadRecordFields': list(CR), 'controlFields': list(CF),
            'plannedControls': {'Hmin_mm': 0.12, 'Hmax_mm': 6, 'Hgrad': 1.1, 'lipHedge_mm': 0.45, 'guideHface_mm': 1.5, 'rimHedge_mm': 0.3238466505609589, 'tipGuideRadius_mm': [],
                                'tipGuideHface_mm': 1.5, 'envelopeHface_mm': 1.5, 'envelopeBuffer_mm': [0, 1], 'envelopeRadii_mm': [15, 20.05]},
            'plannedSummary': {'ringHedge_mm': 1.75, 'holeHedge_mm': 0.31, 'seedSpacing_mm': 0.4, 'hface': {'rings': 1.5, 'envelope': 1.5}, 'cadFaces': 5,
                               'hedgeEdges.rings': [76, 76, 76], 'hedgeEdges.holes': [152, 152, 152], 'hedgeEdges.rim': 64},
            'plannedMeshSummary': {'channelHalfWidth_mm': 0.02, 'rimRadius_mm': 3.3, 'rimChord_mm': 0.3238466505609589},
            'plannedSubdivision': {'ring': {'subArcs': [76, 76, 76]}, 'hole': {'subArcs': [152, 152, 152]}, 'breakpointMismatchMax_mm': 1e-12},
            'expectedAccounting': {'cad': {'generateMeshMethodCalls': 0, 'generateMeshRegexTotal': 0, 'decsg': 2, 'geometryFromEdges': 2, 'solverFunctions': 0, 'physicalSolves': 0},
                                   'mesh': {'generateMeshMethodCalls': 1, 'decsg': 1, 'geometryFromEdges': 1, 'solverFunctions': 0, 'physicalSolves': 0}},
            'solverFunctions': list(SOLVER),
            'cases': {CASE: {'stateSHA256': '71deed2b8e742b2c20e3ef0bcd04f867636e325f00602fae480c50bf2419b5f0', 'envelope': envelope(R),
                             'parentPolygons': {f'{k}{i}': {'path': f'{REF}/state{k.capitalize()}{i}.f64', 'sha256': sha(f'{REF}/state{k.capitalize()}{i}.f64')}
                                                for k in ('ring', 'hole') for i in (1, 2, 3)}}}}


def augment(rec, kind, R=None):
    r = copy.deepcopy(rec); r.update({'caseId': CASE, 'armKind': kind, 'envelope': copy.deepcopy(next(iter(_env.values())) if R is None else envelope(R))}); return r
