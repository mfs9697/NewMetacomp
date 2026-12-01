"""Write matlab/g2/lp2b2v2c/G2_LP2B2_1_V2C_DESIGN.json: the v2c DESIGN RECORD of LP2-B2.1-WP2-R3A (deterministic material-interface
discretization). It proposes; it releases nothing, executes no experiment and changes no historical record, criterion or threshold.
Contents: preserved HOLD and budget; the interface audit findings (pinned); the classification of inherited assumptions (count / geometry /
informative); the evaluation of approaches A, B, C; the recommendation; preserved requirements, additional interface requirements,
implementation changes and unresolved feasibility questions; the preregistered NON-S12 experimental control (not executed); the executed
software controls of the v2c modules (no mesh); the budget proposal.
usage: python -I lp2b2v2c_make_design.py <execRepo> <scratchR3aDir> <out.json>"""
import hashlib, json, math, os, sys
R, SD, OUT = sys.argv[1:4]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
P = lambda r: os.path.join(R, *r.split('/')); pin = lambda r: {'path': r, 'sha256': fsha(P(r))}; J = lambda p: json.load(open(p, encoding='utf-8'))
AU = J(os.path.join(SD, 'INTERFACE_AUDIT.json')); SC = J(P('outputs/g2_lp2b2_1_v2/interface_v2c_software_controls/V2C_SOFTWARE_CONTROLS.json'))
PV = J(os.path.join(SD, 'V2C_INTERFACE_VERIFY_CONTROLS.json')); RD = J(P('matlab/g2/lp2b2v2b/G2_LP2B2_1_V2B_READINESS.json'))
assert SC['pass'] and PV['allAsExpected'] and AU['parentsIdentical']['allCount76']
Rr, q = 19.05, math.pi / 2 * 19.05
canon = AU['canonicalParent']; chords = canon['chords_mm']
num = {'quadrantArc_mm': q, 'arcPer19_mm': q / 19, 'chord76Uniform_mm': 2 * Rr * math.sin(math.pi / 76), 'quadrantOverChord76': q / (2 * Rr * math.sin(math.pi / 76)),
       'parentChord_mm': [min(chords), max(chords)], 'parentStep_deg': [min(canon['angularSteps_deg']), max(canon['angularSteps_deg'])],
       'parentSubArcMax_mm': Rr * math.radians(max(canon['angularSteps_deg'])), 'parentSubArcMin_mm': Rr * math.radians(min(canon['angularSteps_deg']))}
op = RD['pilot']['controls']
d = {'schema': 'NewMetacomp.G2.LP2B2_1.V2CDesign.v1', 'status': 'V2C_DESIGN_PROPOSED_FOR_REVIEW',
 'authority': {'assignment': 'LP2-B2.1-WP2-R3A Deterministic Material-Interface Discretization (pasted verbatim, r3a/DESIGN_ASSIGNMENT.md)', 'sha256': fsha(os.path.join(SD, 'DESIGN_ASSIGNMENT.md')),
               'startHead': '0b96a51cc36a28367b59945bc2a35e4d7f485a4e', 'scope': 'analytical investigation and design amendment only; zero generateMesh; no S12 CAD, FEM, SIF, G, GO, STATE, S13, crack extension or merge'},
 'preserved': {'hold': 'HOLD_LP2B2_1_V2B_PILOT_H_RING1_INTERFACE', 'holdRecord': pin('docs/research/G2_LP2B2_1_evidence/r2/post/PILOT_HOLD_RECORD.json'),
               'protectedFiles': 1238, 'archives': 21, 'generationAccounting': 'one invocation of EquationModel.generateMesh', 'budget': {'cumulativeConsumed': 1, 'cumulativeMaximumCurrent': 4, 'remaining': 3}},
 'audit': {'record': 'r3a/INTERFACE_AUDIT.json', 'sha256': fsha(os.path.join(SD, 'INTERFACE_AUDIT.json')), 'exportIndex': pin('outputs/g2_lp2b2_1_v2/interface_audit_v2c/INTERFACE_EXPORT_INDEX.json'),
           'proven': [
            'the 12 accepted parent interfaces (S11 H, stiff13, soft2, soft1; rings 1-3) are ONE canonical 76-gon relative to the ring centre (max difference %.2e mm); the parent STATE clearance polygons equal the mesh interfaces bitwise' % AU['parentsIdentical']['maxDiff_mm'],
            'the canonical 76-gon has vertices at 0, 90, 180, 270 deg (the decsg quadrant breakpoints of each exact circle), 19 segments per quadrant arc, mirror-symmetric steps %.4f-%.4f deg, chords %.4f-%.4f mm, vertex centroid at the centre' % (num['parentStep_deg'][0], num['parentStep_deg'][1], num['parentChord_mm'][0], num['parentChord_mm'][1]),
            'in the failed H S12 mesh rings 2 and 3 equal the parent bitwise; ring 1 has 78 vertices: the two decsg quadrant arcs 270-360 and 0-90 deg carry 20 segments instead of 19 (38 vertices moved or new), the arcs 90-180 and 180-270 equal the parent (40 vertices bitwise)',
            'all 35 tip-facing ring-1 vertices equal the parent; 38 of the 43 vertices in the sector where the envelope boundary is the c1 arc 1 mm outside the ring (260.9-98.0 deg) moved; the 5 unchanged ones lie on the two partially covered quadrant arcs',
            'ownership is correct on every H chord (inner = ring, outer = matrix); the H ring-1 vertex centroid is 0.3152 mm from the centre (criterion 1e-6 mm)',
            'attribution of the seven failed H checks: count-dependent (A06, chordsConforming inside A04 / C_P0 / C_P5, g2_lp0_clearance validpoly behind L04 / L05, audit R, jumpEdgeCount through unequal counts) and geometry-dependent (interfaceIdsOneToOne through the centroid criterion)'],
           'hypothesis': ('the narrow 1 mm region between ring 1 and the envelope arc D(c1, 20.05), meshed with Hface 1.5 mm on both sides, made generateMesh re-discretize the two quadrant arcs lying wholly '
                          'in that sector; supported by the exact coincidence of the changed arcs with the fully covered quadrants and by the unchanged arcs elsewhere, but the mesher mechanism itself is not observed and '
                          'is not proven; the preregistered control E1 tests it on a non-S12 fixture'),
           'fixtureGeometry': 'for all four S11 parent tips the quadrant arcs 270-360 and 0-90 deg lie wholly in the narrow-gap sector, as for H S12'},
 'dependencies': AU['dependencies'],
 'numbers': num,
 'approaches': {
  'A_ringHedge': {'description': 'Hedge targets on the four exact quadrant arcs of each ring; no new CAD vertices',
                  'exactly76Guaranteed': False, 'why': 'the mesher chooses the segment count from its size field; with Hedge = 1.5745 mm (uniform 76-gon chord) a quadrant arc of %.4f mm is %.4f targets long, so a ceiling-type rule gives 20 segments (80 nodes); the rounding rule is not documented and the narrow gap already changed the count once' % (q, num['quadrantOverChord76']),
                  'parentCoordinatesPreserved': False, 'whyCoordinates': 'node positions inside each quadrant arc are chosen by the mesher (the parent spacing is non-uniform 4.66-4.80 deg); a different size field gives different positions even at 19 segments, which can move the vertex centroid beyond 1e-6 mm (interfaceIdsOneToOne) and changes every polygon-based quantity',
                  'exactCircleCAD': True, 'phaseAreaLegacy': 'count-based checks pass only if 76 happens; centroid and parent identity not ensured', 'gapQuality': 'unknown', 'blockEnvelope': 'unchanged',
                  'verdict': 'REJECTED as the controlling method (cannot guarantee 76 or the parent polygon); the value 1.5745 mm is a hypothesis that the arithmetic above argues against'},
  'B_prescribedVertices': {'description': 'split each exact ring circle of the decomposed geometry at the 76 canonical parent vertices (exact circular sub-arcs, same centre, radius and face labels); coordinates bitwise from the parent STATE polygon',
                  'exactly76Guaranteed': 'the 76 vertices become CAD vertices, and CAD vertices are always mesh nodes, so at least these 76 nodes exist at fixed positions; EXACTLY 76 additionally requires one mesh segment per sub-arc (no interior node), which is not guaranteed by construction (feasibility question Q1)',
                  'parentCoordinatesPreserved': 'yes if CAD vertex coordinates are reproduced as node coordinates without perturbation (Q2)',
                  'exactCircleCAD': True, 'contractChange': 'the edge partition of the ring contours changes from 4 to 76 arcs per ring (228 instead of 12 ring edges); contour geometry, face areas (exact, unchanged to 1e-12) and face identities are unchanged',
                  'phaseAreaLegacy': 'with the parent polygon every count-based and geometry-based inherited assumption is met by construction (76 chords, centroid at the centre, validpoly, equal counts, legacy clearance on the parent polygon)',
                  'gapQuality': 'sub-arcs 1.55-1.60 mm against a 1 mm gap and EnvelopeHface 1.5 mm: a triangle with a 1.6 mm base and 1.0 mm height has angles of about 51, 51, 77 deg; interior gap nodes could produce smaller angles (Q3)',
                  'blockEnvelope': 'the protected block (collar margin >= 11.6 mm from ring 1) and the envelope arcs are untouched',
                  'verdict': 'RECOMMENDED as the construction, together with C'},
  'C_constrainedProcedure': {'description': 'B plus (i) an explicit Hedge on every ring sub-arc above its length so that one segment is the mesher target, and (ii) the hard interface-preservation checks I1-I5 (MATLAB and independent Python): any extra interface node, any coordinate change, any ownership or centroid defect is a HOLD (no repair, no node removal)',
                  'exactly76Guaranteed': 'detected and enforced as a hard acceptance criterion; prevention depends on Q1, which the experiment E2 tests', 'parentCoordinatesPreserved': 'enforced (<= 1e-12 mm) by I2',
                  'exactCircleCAD': True, 'phaseAreaLegacy': 'as B', 'gapQuality': 'as B; Hedge_ring 1.75 mm (about 1.10 times the longest sub-arc) slightly coarsens the target next to the ring; Hgrad 1.12 unchanged',
                  'blockEnvelope': 'unchanged', 'verdict': 'RECOMMENDED (B + C)',
                  'rejectedVariants': {'polygonalRingCAD': 'NOT adopted: replacing the exact circles by the 76-gon would change the geometry contract (g2_lp2b2_cad ringFaceAreasExact pi(R^2 - r^2) -> polygon areas; exterior header "ring contours stay exact decsg circles"; nodes added by the mesher would lie on chords, off the circle; audit R and the phase map count only on-circle vertices)',
                                       'postMeshNodeRemoval': 'NOT adopted: deleting extra interface nodes after meshing is a mesh repair that changes mesher output and quality outside any preregistered control'}}},
 'recommendation': 'B + C: exact circular-arc subdivision at the canonical parent vertices + Hedge_ring on every sub-arc + hard interface checks I1-I5; feasibility to be shown by the non-S12 control E0-E2 before any amended S12 pilot',
 'requirements': {
  'preserved': ['envelope conv(D(T,15) U D(c1,20.05)): radii, tip buffer 0, ring buffer 1 mm', 'material configuration and masks of the four frozen S12 candidates', 'frozen S12 polylines and parent STATEs',
                'exact decsg ring and hole circles', 'protected near-tip block, collar 3.3 mm, q-support', 'paired seeding, SeedSpacing 0.4, Hmin %.2f, Hmax %g, Hgrad %.2f, lip Hedge %.2f, GuideHface %.2f, EnvelopeHface %.2f, TipGuideHface %.2f' % (op['Hmin_mm'], op['Hmax_mm'], op['Hgrad'], op['Hedge_mm'], op['GuideHface_mm'], op['EnvelopeHface_mm'], op['TipGuideHface_mm']),
                'the 64 preregistered MATLAB checks with unchanged thresholds and predictions', 'the independent Python audit hard checks', 'one generation per candidate, global stop, zero FEM'],
  'additional': {'I1_count76': '76 chords and 76 on-circle nodes per ring', 'I2_parentCoordinates': 'interface vertices = canonical parent polygon, max |dx| <= 1e-12 mm', 'I3_noUncontrolledNodes': 'no other node within 1e-9 mm of a ring circle; every chord conforming with its midpoint midside',
                 'I4_ownershipCentroid': 'inner ring / outer matrix owners; vertex centroid <= 1e-6 mm', 'I5_equalCountsAllRings': 'equal chord counts', 'implementations': ['matlab/g2/lp2b2v2c/g2_lp2b2v2c_interface_check.m', 'scripts/g2/lp2b2v2c/lp2b2v2c_interface_verify.py'],
                 'parentPolygons': 'canonical parent = STATE.clearanceGeometry.ringPolygons of the frozen parent of each candidate (identical for all four; pinned by the STATE SHA-256 of the freeze record)'},
  'implementationChanges': ['new g2_lp2b2v2c_ring_subdivide applied to the decomposed geometry after g2_lp2b2_cad (envelope insertion) and before geometryFromEdges',
                            'ring sub-arc edges identified by their analytic midpoints (nearestEdge) and given Hedge_ring = 1.75 mm in the hedge list; ring faces keep GuideHface 1.5 mm',
                            'derived v2c copies by asserted replacements of g2_lp2b2v2_exterior_mesh, g2_lp2b2v2_join and g2_lp2b2v2b_pilot (entry with the v2b initialization), with the CAD summary extended by the ring-edge record; the v1, v2, v2a and v2b sources stay unchanged',
                            'g2_lp2b2v2c_interface_check after the unchanged 64 checks; acceptance = 64/64 AND I1-I5 AND the independent audit AND the Python I1-I5',
                            'NOT implemented in R3A: the derived exterior / join / pilot (they need the review of this record and a readiness step with CAD-only and software controls)'],
  'unresolvedFeasibility': {'Q1': 'does generateMesh place exactly one segment on every prescribed ring sub-arc (1.55-1.60 mm) with Hedge_ring 1.75 mm inside the 1 mm gap?',
                            'Q2': 'are the CAD vertex coordinates reproduced bitwise (<= 1e-12 mm) as mesh nodes by geometryFromEdges / generateMesh (facetted analytic geometry, projectEdgeNodesToCurves)?',
                            'Q3': 'mesh quality in the 1 mm region: min angle >= 20 deg and neighbour ratio <= 1.8 with fixed 1.55-1.60 mm ring segments?',
                            'Q4': 'does geometryFromEdges accept 76 arcs per ring (228 ring edges) and do the face probes, hole / rim / lip edge identification and the rim collapse remain unchanged?',
                            'Q5': 'are the real decsg quadrant breakpoints within 1e-12 mm of the parent vertices (hand-built analytic breakpoints: 2.8e-14 mm)?',
                            'Q6': 'do the legacy L04 / L05 diagnostics equal their predictions once the mesh polygons are the parent polygons (the predictions were computed with parent polygons)?'}},
 'softwareControls': {'matlab': pin('outputs/g2_lp2b2_1_v2/interface_v2c_software_controls/V2C_SOFTWARE_CONTROLS.json'), 'python': {'record': 'r3a/V2C_INTERFACE_VERIFY_CONTROLS.json', 'sha256': fsha(os.path.join(SD, 'V2C_INTERFACE_VERIFY_CONTROLS.json'))},
                      'summary': 'subdivision on a hand-built decomposed geometry: parent polygon accepted (76 sub-arcs, face areas unchanged, ring face = pi(R^2 - r^2) to 5.6e-16); the 78-vertex H interface, a 75-vertex polygon and a 0.5 deg rotated 76-gon refused. Interface check (MATLAB and independent Python, identical verdicts): 4 parents pass; H S12 fails I1, I2, I4, I5; 76 nodes rotated 0.5 deg and one vertex moved 1e-9 mm fail I2 ONLY while the inherited count (A06) and centroid criteria pass',
                      'calls': SC['calls'], 'meshesGenerated': 0},
 'experiment': {'status': 'PREREGISTERED_NOT_EXECUTED', 'id': 'LP2B2-V2C-E',
  'fixture': {'geometry': 'accepted soft1 S11 (outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/MESH.mat crackPolyline, tipTangent, 13 vertices); no S12 polyline, tip or CAD',
              'envelope': 'g2_lp2b2v2_envelope(T11, 15, 0, c1, 19.05, 1) = conv(D(T11, 15) U D(c1, 20.05)) (same family and radii; T11 is 17.32 mm from ring 1, D(T11,15) does not touch the ring; the narrow-gap sector covers the quadrant arcs 270-360 and 0-90 deg as in H S12)',
              'controls': 'pilot controls of the v2b readiness unchanged (BottomVertices, TopVertices, TipGuideHface, SeedSpacing, EnvelopeHface, MaxArcSpan, Hmin, Hmax, Hgrad, Hedge, GuideHface, MaxT3Elements)',
              'parentPolygons': 'S11 soft1 STATE clearance polygons (canonical 76-gon)'},
  'arms': {'E0_cadOnly': {'generations': 0, 'what': 'v2c CAD with subdivision (decsg + envelope + subdivision + geometryFromEdges, CADOnly): 76 sub-arcs per ring, decsg breakpoint mismatch <= 1e-12 mm, face areas exact, five faces identified, hole / rim / lip edges identified as before', 'stop': 'any failure = design HOLD before any mesh'},
           'E1_negative': {'generations': 1, 'what': 'unchanged v2b engine (g2_lp2b2v2_join) on the fixture', 'prediction': 'ring 1 differs from the parent on the narrow-gap quadrant arcs (count != 76 or moved vertices); rings 2, 3 equal the parent; I1 or I2 fails; tip-facing arcs equal the parent',
                           'decision': 'reproduced -> the hypothesis is supported on a non-S12 fixture and E2 proceeds; not reproduced (76 and parent-equal) -> the fixture does not discriminate: REVIEW STOP before E2 (no further generation)'},
           'E2_positive': {'generations': 1, 'what': 'v2c engine (B + C, Hedge_ring 1.75 mm, single preregistered value) on the fixture',
                           'acceptance': 'MATLAB I1-I5 and Python I1-I5 pass; interface vertices bitwise parent (<= 1e-12 mm); audit A, Q (min angle >= 20 deg, ratio <= 1.8, positive Jacobian), E, R (76 / 152), P, B, I, C, S pass; A04, A05, A06, C_P0-C_P7 pass; 0 solver calls',
                           'informative': 'S12-specific checks on the S11 fixture (L01-L07 predictions and frozen classification, E01 S12 design gates) are reported, not judged',
                           'decision': 'all pass -> v2c feasible: prepare readiness v2c and request the amended pilot release; any failure -> design HOLD (no retry, no Hedge tuning)'}},
  'softwareNegativeControls': 'repeat at readiness, without mesh: H S12 78-node interface rejected; S11 soft1 with 76 nodes rotated 0.5 deg rejected by I2 only; one vertex moved 1e-9 mm rejected by I2 only; the four parents accepted',
  'tolerances': {'onCircle_mm': 1e-9, 'parentCoordinates_mm': 1e-12, 'centroid_mm': 1e-6, 'midside_mm': 1e-9, 'quality': 'existing thresholds (min angle 20 deg, ratio 1.8, T3 <= 40000)'},
  'accounting': 'one EquationModel.generateMesh method call per arm, from the profiler (rows by file and type); regex aggregates reconciled, not used as counts',
  'resources': {'perArm': 'about 20 s wall, MATLAB peak working set about 1.0-1.2 GiB (H S12 measured 1.01 GiB)', 'prestart': '>= 8.2 GiB available, no MATLAB process, removable D:', 'sessions': 'one clean MATLAB session per arm'},
  'stopConditions': ['exception or incomplete record', 'method call count != 1 in E1 or E2, or != 0 in E0', 'E0 failure', 'E1 not reproduced (review stop)', 'any E2 acceptance failure', 'protected records changed'],
  'requires': 'independent review of this design record and an explicit investigator authorization of the experiment and of its budget'},
 'budget': {'consumed': {'historicalWP2': 0, 'renewedPilotH': 1, 'total': 1}, 'currentCumulativeMaximum': 4,
            'proposal': {'experiment': {'E0': 0, 'E1': 1, 'E2': 1, 'total': 2}, 'amendedPilot': {'perCandidate': 1, 'candidates': ['H', 'stiff13', 'soft2', 'soft1'], 'total': 4},
                         'recommendedCumulativeMaximum': 7, 'formula': '1 (failed H, charged) + 2 (E1, E2) + 4 (amended pilot) = 7',
                         'minimalAlternative': {'cumulativeMaximum': 6, 'formula': '1 + 1 (E2 only, no negative reproduction) + 4', 'weakness': 'without E1 the fixture is not shown to reproduce the defect, so a passing E2 does not demonstrate the correction'},
                         'underCurrentCap': 'with 3 remaining, E1 + E2 leave 1 generation: a complete amended four-candidate pilot is impossible without an investigator decision to raise the cap'}},
 'stop': 'REVIEW_STOP_LP2B2_1_INTERFACE_DESIGN_REVIEW', 'meshesGenerated': 0, 's12CAD': False, 'physicalSolves': 0}
d['sourcePins'] = {n: pin('matlab/g2/lp2b2v2c/' + n) for n in sorted(os.listdir(P('matlab/g2/lp2b2v2c'))) if n.endswith('.m')}
d['sourcePins'].update({n: pin('scripts/g2/lp2b2v2c/' + n) for n in sorted(os.listdir(P('scripts/g2/lp2b2v2c'))) if n.endswith('.py') and n != 'lp2b2v2c_make_design.py'})
assert not os.path.exists(OUT), OUT
json.dump(d, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1, default=float)
print(d['status'], 'budget proposal', d['budget']['proposal']['recommendedCumulativeMaximum'])
