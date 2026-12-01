"""LP2-B2.1-WP2-R3B CORRECTED copy (review 6102753972 item 1; derived by lp2b2v2c_derive_sources_r3b.py; the original is preserved) of the
LP2-B2.1-WP2-R3A interface-discretization audit (Python + numpy; read-only on the R3A export of EXISTING records; no mesh, no CAD).
For the four accepted S11 parents and the failed pilot_v2b/H S12 mesh, per ring: cyclically ordered interface vertices (T3 vertices on the circle,
from the material phase map), chord lengths, angular intervals, polygon / annulus areas, vertex-centroid offset, ownership of both sides of every
chord, equality with the parent STATE clearance polygon; then cross-configuration identity of the parents (coordinates relative to the ring centre,
cyclic alignment), H versus each parent (matched / moved / new vertices), the segment count per decsg arc of ring 1 (from the H dl), the distance
of every ring-1 vertex to the analytic envelope boundary, and the attribution of each failed check to a count or a geometry dependency.
usage: python -P lp2b2v2c_interface_audit.py <exportDir> <freezeDir> <out.json>"""
import json, math, os, sys
import numpy as np
XD, FD, OUT = sys.argv[1:4]
IDX = json.load(open(os.path.join(XD, 'INTERFACE_EXPORT_INDEX.json'), encoding='utf-8'))
F = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8')); g = F['geometry']; Cn = np.array(g['centres_mm']); RR = g['ringR_mm']; RH = g['holeR_mm']
TAGS = ['S11_H', 'S11_stiff13', 'S11_soft2', 'S11_soft1', 'S12_H_pilot']; PARENTS = TAGS[:4]


def rd(tag, n):
    fs = {x['file'][:-4]: x for x in (IDX[tag]['files'] if isinstance(IDX[tag]['files'], list) else [IDX[tag]['files']])}
    if n not in fs:
        return None
    x = fs[n]; return np.fromfile(os.path.join(XD, tag, x['file']), dtype='<f8').reshape([int(s) for s in x['shape']], order='F')


shoe = lambda Q: 0.5 * float(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]))
ang = lambda Q, c: np.mod(np.degrees(np.arctan2(Q[:, 1] - c[1], Q[:, 0] - c[0])), 360.0)
M = {}
for t in TAGS:
    X3 = rd(t, 'X3'); X6 = rd(t, 'X6'); own = rd(t, 'annulusOf').ravel().astype(int); P = rd(t, 'crackPolyline'); tip = P[-1]
    rings = []
    for h in range(3):
        vn = rd(t, f'ring{h + 1}_vertexNodes').ravel().astype(int) - 1; Q = X6[vn]; a = ang(Q, Cn[h]); o = np.argsort(a); Q = Q[o]; a = a[o]
        rel = Q - Cn[h]; ch = np.linalg.norm(np.roll(Q, -1, axis=0) - Q, axis=1); da = np.mod(np.diff(np.concatenate([a, [a[0] + 360]])), 360)
        hv = None; st = rd(t, f'stateRing{h + 1}'); stEq = None
        if st is not None:
            sa = ang(st, Cn[h]); so = np.argsort(sa); stS = st[so]
            stEq = {'count': int(len(st)), 'sameCount': len(st) == len(Q), 'maxCoordDiff_mm': float(np.max(np.linalg.norm(stS - Q, axis=1))) if len(st) == len(Q) else None,
                    'bitwise': bool(len(st) == len(Q) and np.array_equal(stS, Q))}
        io = rd(t, f'ring{h + 1}_innerOwner').ravel().astype(int) - 1; oo = rd(t, f'ring{h + 1}_outerOwner').ravel().astype(int) - 1
        hole = X3[np.abs(np.linalg.norm(X3 - Cn[h], axis=1) - RH) <= 1e-9]; hole = hole[np.argsort(ang(hole, Cn[h]))]
        rings.append({'count': int(len(Q)), 'rel': rel, 'angles': a, 'chords': ch, 'dang': da, 'polyArea': shoe(Q), 'annulusArea': shoe(Q) - shoe(hole),
                      'centroidOffset_mm': float(np.linalg.norm(Q.mean(axis=0) - Cn[h])), 'maxRadialDev_mm': float(np.max(np.abs(np.linalg.norm(rel, axis=1) - RR))),
                      'ownersInnerAllRing': bool(np.all(own[io] == h + 1)), 'ownersOuterAllMatrix': bool(np.all(own[oo] == 0)), 'state': stEq})
    M[t] = {'rings': rings, 'tip': tip}
res = {'schema': 'NewMetacomp.G2.LP2B2_1.InterfaceAudit.v2c.r1', 'head': IDX['head'], 'meshesGenerated': 0, 'cadBuilt': False, 'perMesh': {}}
for t in TAGS:
    res['perMesh'][t] = [{'ring': h + 1, 'count': r['count'], 'chord_mm': [float(r['chords'].min()), float(r['chords'].max())], 'angularStep_deg': [float(r['dang'].min()), float(r['dang'].max())],
                          'polygonArea_mm2': r['polyArea'], 'annulusArea_mm2': r['annulusArea'], 'vertexCentroidOffset_mm': r['centroidOffset_mm'], 'maxRadialDeviation_mm': r['maxRadialDev_mm'],
                          'innerOwnerRing': r['ownersInnerAllRing'], 'outerOwnerMatrix': r['ownersOuterAllMatrix'], 'equalsParentState': r['state']} for h, r in enumerate(M[t]['rings'])]
# ---- cross-configuration identity of the parent interfaces (relative to the ring centre)
ref = M['S11_H']['rings'][0]['rel']; cross = {}
for t in PARENTS:
    for h in range(3):
        r = M[t]['rings'][h]['rel']
        cross[f'{t}/ring{h + 1}'] = {'count': len(r), 'maxDiffToS11HRing1_mm': float(np.max(np.linalg.norm(r - ref, axis=1))) if len(r) == len(ref) else None,
                                      'bitwiseEqualRelative': bool(len(r) == len(ref) and np.array_equal(r, ref))}
res['parentCrossConfiguration'] = cross
res['parentsIdentical'] = {'allCount76': all(v['count'] == 76 for v in cross.values()), 'maxDiff_mm': max(v['maxDiffToS11HRing1_mm'] for v in cross.values() if v['maxDiffToS11HRing1_mm'] is not None)}
A0 = M['S11_H']['rings'][0]['angles']; res['canonicalParent'] = {'anglesDeg': A0.tolist(), 'angularSteps_deg': M['S11_H']['rings'][0]['dang'].tolist(), 'chords_mm': M['S11_H']['rings'][0]['chords'].tolist(),
                                                                 'quadrantBreakpointsPresent': [bool(np.min(np.abs((A0 - b + 180) % 360 - 180)) <= 1e-9) for b in (0, 90, 180, 270)],
                                                                 'diagonalAnglesPresent_45_135_225_315': [bool(np.min(np.abs((A0 - b + 180) % 360 - 180)) <= 1e-9) for b in (45, 135, 225, 315)]}
# ---- decsg arcs of ring 1 in the H CAD (dl rows: 1 type, 2-3 x0 x1, 4-5 y0 y1, 6-7 labels, 8-9 centre, 10 radius)
dl = rd('S12_H_pilot', 'dl'); arcs = []
if dl is not None:
    for k in range(dl.shape[1]):
        col = dl[:, k]
        if int(col[0]) == 1 and abs(col[9] - RR) <= 1e-9 and np.linalg.norm(col[7:9] - Cn[0]) <= 1e-9:
            a0 = math.degrees(math.atan2(col[3] - Cn[0][1], col[1] - Cn[0][0])) % 360; a1 = math.degrees(math.atan2(col[4] - Cn[0][1], col[2] - Cn[0][0])) % 360
            arcs.append((a0, a1, int(col[5]), int(col[6])))
def segs(angles, a0, a1):
    span = (a1 - a0) % 360; rel = (angles - a0) % 360
    inside = np.sum((rel > 1e-9) & (rel < span - 1e-9)); return int(inside + 1)
res['ring1DecsgArcs'] = [{'from_deg': a0, 'to_deg': a1, 'labels': [l, r], 'segmentsH': segs(M['S12_H_pilot']['rings'][0]['angles'], a0, a1),
                          'segmentsParentS11H': segs(A0, a0, a1)} for a0, a1, l, r in sorted(arcs)]
# ---- H versus each parent, ring 1 (and rings 2, 3)
tipH = M['S12_H_pilot']['tip']; c1 = Cn[0]; d = np.linalg.norm(c1 - tipH); u = (c1 - tipH) / d; phi = math.degrees(math.atan2(u[1], u[0])); thE = 90 + math.degrees(math.asin((20.05 - 15) / d))
def envdist(p):   # distance of ring-1 points to the analytic envelope boundary: on the c1 arc sector it is 20.05 - |p - c1|; otherwise a lower bound via the tangent lines / tip arc
    v = p - c1; aa = (np.degrees(np.arctan2(v[:, 1], v[:, 0])) - (phi - thE)) % 360; onArc = aa <= 2 * thE
    out = np.where(onArc, 20.05 - np.linalg.norm(v, axis=1), np.nan); return out, onArc
cmp = {}
for t in PARENTS:
    rows = []
    for h in range(3):
        Ah = M['S12_H_pilot']['rings'][h]['rel']; Ap = M[t]['rings'][h]['rel']
        dmin = np.array([np.min(np.linalg.norm(Ap - x, axis=1)) for x in Ah]); same = dmin <= 1e-9
        dpar = np.array([np.min(np.linalg.norm(Ah - x, axis=1)) for x in Ap]); kept = dpar <= 1e-9
        rows.append({'ring': h + 1, 'H': len(Ah), 'parent': len(Ap), 'HverticesEqualParent': int(same.sum()), 'HverticesMovedOrNew': int((~same).sum()), 'parentVerticesAbsentInH': int((~kept).sum())})
    cmp[t] = rows
res['H_vs_parents'] = cmp
aH = M['S12_H_pilot']['rings'][0]['angles']; QH = c1 + M['S12_H_pilot']['rings'][0]['rel']
dH = np.array([np.min(np.linalg.norm(M['S11_H']['rings'][0]['rel'] - x, axis=1)) for x in M['S12_H_pilot']['rings'][0]['rel']]); sameH = dH <= 1e-9
ed, onArc = envdist(QH)
tipDir = math.degrees(math.atan2(tipH[1] - c1[1], tipH[0] - c1[0])) % 360
res['ring1Arcs'] = {'envelopeArcSector_deg': [(phi - thE) % 360, (phi + thE) % 360], 'tipDirectionFromC1_deg': tipDir,
                    'envelopeFacing': {'vertices': int(onArc.sum()), 'equalParent': int((onArc & sameH).sum()), 'movedOrNew': int((onArc & ~sameH).sum()), 'gapToEnvelope_mm': [float(np.nanmin(ed)), float(np.nanmax(ed))]},
                    'tipFacing': {'vertices': int((~onArc).sum()), 'equalParent': int((~onArc & sameH).sum()), 'movedOrNew': int((~onArc & ~sameH).sum())},
                    'movedAngleRange_deg': [float(aH[~sameH].min()), float(aH[~sameH].max())] if (~sameH).any() else None,
                    'movedAnglesWrapped': sorted(float(x) for x in aH[~sameH]),
                    'H_steps_deg': [float(M['S12_H_pilot']['rings'][0]['dang'].min()), float(M['S12_H_pilot']['rings'][0]['dang'].max())]}
# ---- attribution of the failed checks to the interface properties
hr1 = M['S12_H_pilot']['rings'][0]; p1 = M['S11_H']['rings'][0]
res['dependencies'] = {
 'countDependent': {'A06_chords76': 'chords per interface == [76 76 76]', 'activationVerify.chordsConforming': 'size(chords,1) == expectedChords (76) when expectedChords is set (g2_lp2b2_phase_audit, g2_lp0_phase_audit pass 76)',
                    'g2_lp0_clearance.validpoly': 'ring polygon row count == policy geometry.expectedChords (76); otherwise HOLD_OWNER_MASK with no reasons', 'audit.R_ringHoleConforming': 'ring nodes == 76 per circle',
                    'activationVerify.jumpEdgeCount': 'jump edges == (total chords / 3) * active rings: implicitly EQUAL chord counts on all rings', 'lp2b1s11 run expectedChords': 'chordsPerCircle equals the policy record'},
 'geometryDependent': {'activationVerify.interfaceIdsOneToOne': 'vertex centroid within 1e-6 mm of the ring centre, inner/outer owners', 'ringAreaIdentity': 'annulus area from the same polygon (self-consistent)',
                       'phaseOwners': 'element centroid inside the actual polygon (audit P, phase map)', 'clearance distances': 'tip / segments to the actual polygons (g2_lp0_clearance, audit C)',
                       'guard': 'analytic circles ||tip - c|| - 19.05 - 15 (g2_lp2a3_guard): independent of the discretization'},
 'informative': {'ringPolygonsIdenticalToParent': 'reported only'},
 'evidenceH': {'ring1Count': hr1['count'], 'ring1CentroidOffset_mm': hr1['centroidOffset_mm'], 'parentCentroidOffset_mm': p1['centroidOffset_mm'], 'centroidTolerance_mm': 1e-6,
               'jumpEdgeFormula': '230 chords / 3 = 76.67 per ring (non-integer) for the active-ring masks', 'failedCountChecks': ['A06_chords76', 'chordsConforming', 'validpoly (L04/L05)', 'audit R'],
               'failedGeometryChecks': ['interfaceIdsOneToOne' if hr1['centroidOffset_mm'] > 1e-6 else None]}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=float)
print(json.dumps({k: res[k] for k in ('parentsIdentical', 'ring1DecsgArcs', 'H_vs_parents', 'ring1Arcs')}, indent=1, default=float)[:6000])
print('centroid H ring1', hr1['centroidOffset_mm'], 'parent', p1['centroidOffset_mm'], 'quadrant breakpoints 0/90/180/270', res['canonicalParent']['quadrantBreakpointsPresent'], '45-degree diagonals', res['canonicalParent']['diagonalAnglesPresent_45_135_225_315'])
for t in TAGS:
    print(t, [(r['count'], round(r['vertexCentroidOffset_mm'], 12), r['innerOwnerRing'], r['outerOwnerMatrix'], r['equalsParentState'] and r['equalsParentState']['bitwise']) for r in res['perMesh'][t]])
