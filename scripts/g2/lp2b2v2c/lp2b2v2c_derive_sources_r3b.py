"""LP2-B2.1-WP2-R3B: derive the PROSPECTIVE v2c engine and the corrected interface audit from UNCHANGED protected sources by asserted text
replacements (every pattern must occur exactly once); write a unified source-difference report. Never edits a source; refuses to overwrite a
different existing target.
 matlab/g2/lp2b2v2/g2_lp2b2v2_exterior_mesh.m  -> matlab/g2/lp2b2v2c/g2_lp2b2v2c_exterior_mesh.m
     ring options (RingParents required, RingHedge_mm fixed at 1.75: no alternative value, no fallback); exact ring subdivision
     (g2_lp2b2v2c_ring_subdivide_v2) after the envelope insertion and before geometryFromEdges; ring sub-arc edges identified at the analytic
     sub-arc midpoints (76 per ring, 228 distinct, disjoint from lips, rim and holes) and given Hedge_ring; summary records
 matlab/g2/lp2b2v2/g2_lp2b2v2_join.m           -> matlab/g2/lp2b2v2c/g2_lp2b2v2c_join.m        (exterior call only)
 matlab/g2/lp2b2v2b/g2_lp2b2v2b_pilot.m        -> matlab/g2/lp2b2v2c/g2_lp2b2v2c_pilot.m       (ring options, v2c join, v2c checks; pass
     additionally requires I1-I5; schema PilotAttempt.v2c); the verified v2b initialization, design, block, seeding and 64 checks unchanged
 scripts/g2/lp2b2v2c/lp2b2v2c_interface_audit.py -> scripts/g2/lp2b2v2c/lp2b2v2c_interface_audit_v2.py (review item 1: the quadrant
     breakpoint field tests 0, 90, 180, 270 deg; the former 45-degree test kept under a correctly named field; schema r1)
usage: python -I lp2b2v2c_derive_sources_r3b.py <repo> <reportPath>"""
import difflib, os, sys
R, REP = sys.argv[1:3]
J = lambda *p: os.path.join(R, *p)
X = {
 ('matlab/g2/lp2b2v2/g2_lp2b2v2_exterior_mesh.m', 'matlab/g2/lp2b2v2c/g2_lp2b2v2c_exterior_mesh.m'): [
  ("function R = g2_lp2b2v2_exterior_mesh(P, varargin)\n",
   "function R = g2_lp2b2v2c_exterior_mesh(P, varargin)\n"
   "%G2_LP2B2V2C_EXTERIOR_MESH  LP2-B2.1 v2c copy of g2_lp2b2v2_exterior_mesh (derived by lp2b2v2c_derive_sources_r3b.py); differences:\n"
   "%  - 'RingParents' (required: the three ACTUAL parent ring polygons, 76 vertices each) and 'RingHedge_mm' (fixed 1.75 mm);\n"
   "%  - the exact ring circles of the decomposed geometry are split at the parent vertices (g2_lp2b2v2c_ring_subdivide_v2) after the\n"
   "%    envelope insertion and before geometryFromEdges (HOLD_RING_SUBDIVISION on any failed subdivision check);\n"
   "%  - the 228 ring sub-arc edges are identified at their analytic midpoints and get Hedge_ring (HOLD_RING_CAD unless 76 distinct edges\n"
   "%    per ring, 228 in total, disjoint from the lip, rim and hole edges). PROSPECTIVE (LP2-B2.1-WP2-R3B); no other change.\n"),
  ("addParameter(ip,'SeedOnly',false,@islogical);\n",
   "addParameter(ip,'SeedOnly',false,@islogical);\n"
   "addParameter(ip,'RingParents',{},@iscell);addParameter(ip,'RingHedge_mm',1.75,@(v)isnumeric(v)&&isscalar(v));\n"),
  ("parse(ip,varargin{:});o=ip.Results;\n",
   "parse(ip,varargin{:});o=ip.Results;\n"
   "assert(numel(o.RingParents)==3,'G2KExt:RingParents','v2c requires the three actual parent ring polygons.');\n"
   "assert(isequal(o.RingHedge_mm,1.75),'G2KExt:RingHedge','v2c fixes Hedge_ring = 1.75 mm (no alternative value).');\n"),
  ("if ~CI.pass,R.stage='HOLD_ENVELOPE_CAD';R.message=strjoin(CI.failed,', ');return,end\n",
   "if ~CI.pass,R.stage='HOLD_ENVELOPE_CAD';R.message=strjoin(CI.failed,', ');return,end\n"
   "assert(all(gr==gr(1)),'G2KExt:RingR','Equal ring radii required.');\n"
   "[dl,RS]=g2_lp2b2v2c_ring_subdivide_v2(dl,[hx,hy],gr(1),o.RingParents);R.ringSubdivision=RS;\n"
   "if ~RS.pass,R.stage='HOLD_RING_SUBDIVISION';R.message=strjoin(RS.failed,', ');return,end\n"),
  ("for k=1:3,ps=(0:47)'*2*pi/48;holeCAD{k}=unique(nearestEdge(geom,[hx(k)+hr(k)*cos(ps),hy(k)+hr(k)*sin(ps)]));end\n",
   "for k=1:3,ps=(0:47)'*2*pi/48;holeCAD{k}=unique(nearestEdge(geom,[hx(k)+hr(k)*cos(ps),hy(k)+hr(k)*sin(ps)]));end\n"
   "ringCAD=cell(3,1);\n"
   "for k=1:3\n"
   " Qk=RS.parentOrdered{k};ak=atan2(Qk(:,2)-hy(k),Qk(:,1)-hx(k));dk=mod(ak([2:end,1])-ak,2*pi);am=ak+dk/2;\n"
   " ringCAD{k}=nearestEdge(geom,[hx(k)+gr(k)*cos(am),hy(k)+gr(k)*sin(am)]);\n"
   "end\n"
   "ringAll=cell2mat(cellfun(@(e)e(:),ringCAD,'UniformOutput',false));\n"
   "if any(cellfun(@(e)numel(unique(e))~=76||numel(e)~=76,ringCAD))||numel(unique(ringAll))~=228||~isempty(intersect(ringAll,[lipU(:);lipL(:);rimCAD(:);cell2mat(cellfun(@(e)e(:),holeCAD,'UniformOutput',false))]))\n"
   " R.stage='HOLD_RING_CAD';R.message=sprintf('Ring sub-arc edges %s (need 76 distinct each, 228 total, disjoint).',mat2str(cellfun(@(e)numel(unique(e)),ringCAD).'));return\n"
   "end\n"),
  ("for k=1:3,hedge=[hedge,{holeCAD{k}(:)',.70*2*hr(k)*sin(pi/120)}];end %#ok<AGROW>\n",
   "for k=1:3,hedge=[hedge,{holeCAD{k}(:)',.70*2*hr(k)*sin(pi/120)}];end %#ok<AGROW>\n"
   "for k=1:3,hedge=[hedge,{ringCAD{k}(:)',o.RingHedge_mm}];end %#ok<AGROW>\n"),
  ("'holes',cellfun(@numel,holeCAD).');\n",
   "'holes',cellfun(@numel,holeCAD).','rings',cellfun(@(e)numel(unique(e)),ringCAD).');R.summary.ringHedge_mm=o.RingHedge_mm;R.summary.ringEdgeIDs=ringCAD;\n")],
 ('matlab/g2/lp2b2v2/g2_lp2b2v2_join.m', 'matlab/g2/lp2b2v2c/g2_lp2b2v2c_join.m'): [
  ("function R = g2_lp2b2v2_join(P, varargin)\n",
   "function R = g2_lp2b2v2c_join(P, varargin)\n"
   "%G2_LP2B2V2C_JOIN  LP2-B2.1 v2c copy of g2_lp2b2v2_join (derived by lp2b2v2c_derive_sources_r3b.py): identical except the exterior\n"
   "% g2_lp2b2v2c_exterior_mesh (exact ring subdivision at the parent vertices, Hedge_ring). PROSPECTIVE (LP2-B2.1-WP2-R3B).\n"),
  ("E=g2_lp2b2v2_exterior_mesh(P,", "E=g2_lp2b2v2c_exterior_mesh(P,")],
 ('matlab/g2/lp2b2v2b/g2_lp2b2v2b_pilot.m', 'matlab/g2/lp2b2v2c/g2_lp2b2v2c_pilot.m'): [
  ("function R=g2_lp2b2v2b_pilot(caseId,C,pr,outRoot)\n",
   "function R=g2_lp2b2v2c_pilot(caseId,C,pr,outRoot)\n"
   "%G2_LP2B2V2C_PILOT  LP2-B2.1 v2c copy of g2_lp2b2v2b_pilot (derived by lp2b2v2c_derive_sources_r3b.py): the exterior options carry the\n"
   "% ACTUAL parent ring polygons (parent STATE) and Hedge_ring (pr.v2c.ringHedge_mm), the join is g2_lp2b2v2c_join, the checks are\n"
   "% g2_lp2b2v2c_checks (the unchanged 64 + I1-I5) and the attempt passes only if all 64 AND I1-I5 pass. PROSPECTIVE: requires a v2c pilot\n"
   "% readiness, an independent review and an explicit investigator release (separate from the non-S12 experiment).\n"),
  ("'GuideHface_mm',op.GuideHface_mm};",
   "'GuideHface_mm',op.GuideHface_mm,'RingParents',St.clearanceGeometry.ringPolygons,'RingHedge_mm',pr.v2c.ringHedge_mm};"),
  ("g2_lp2b2v2_join(P,", "g2_lp2b2v2c_join(P,"),
  ("[ck,Rc]=g2_lp2b2v2_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz);",
   "[ck,Rc,Ki]=g2_lp2b2v2c_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,St.clearanceGeometry.ringPolygons);R.interface=Ki;"),
  ("R.pass=D.pass&&all(v)&&R.checkNamesEqualPreregistration;",
   "R.pass=D.pass&&all(v)&&R.checkNamesEqualPreregistration&&Ki.pass;"),
  ("'NewMetacomp.G2.LP2B2_1.PilotAttempt.v2b'", "'NewMetacomp.G2.LP2B2_1.PilotAttempt.v2c'")],
 ('scripts/g2/lp2b2v2c/lp2b2v2c_interface_audit.py', 'scripts/g2/lp2b2v2c/lp2b2v2c_interface_audit_v2.py'): [
  ('"""LP2-B2.1-WP2-R3A interface-discretization audit',
   '"""LP2-B2.1-WP2-R3B CORRECTED copy (review 6102753972 item 1; derived by lp2b2v2c_derive_sources_r3b.py; the original is preserved) of the\nLP2-B2.1-WP2-R3A interface-discretization audit'),
  ("'quadrantBreakpointsPresent': [bool(np.min(np.abs((A0 - b + 180) % 360 - 180)) <= 1e-9) for b in (45, 135, 225, 315)]}",
   "'quadrantBreakpointsPresent': [bool(np.min(np.abs((A0 - b + 180) % 360 - 180)) <= 1e-9) for b in (0, 90, 180, 270)],\n"
   "                                                                 'diagonalAnglesPresent_45_135_225_315': [bool(np.min(np.abs((A0 - b + 180) % 360 - 180)) <= 1e-9) for b in (45, 135, 225, 315)]}"),
  ("'schema': 'NewMetacomp.G2.LP2B2_1.InterfaceAudit.v2c'", "'schema': 'NewMetacomp.G2.LP2B2_1.InterfaceAudit.v2c.r1'"),
  ("print('centroid H ring1', hr1['centroidOffset_mm'], 'parent', p1['centroidOffset_mm'], 'quadrant breakpoints', res['canonicalParent']['quadrantBreakpointsPresent'])",
   "print('centroid H ring1', hr1['centroidOffset_mm'], 'parent', p1['centroidOffset_mm'], 'quadrant breakpoints 0/90/180/270', res['canonicalParent']['quadrantBreakpointsPresent'], '45-degree diagonals', res['canonicalParent']['diagonalAnglesPresent_45_135_225_315'])")]}
rep = ['# LP2-B2.1-WP2-R3B source-difference report (generated by scripts/g2/lp2b2v2c/lp2b2v2c_derive_sources_r3b.py)', '']
for (src, dst), reps in X.items():
    t = open(J(*src.split('/')), 'rb').read().decode('utf-8').replace('\r\n', '\n'); t0 = t
    for a, b in reps:
        n = t.count(a); assert n == 1, (src, n, a[:90]); t = t.replace(a, b)
    out = J(*dst.split('/')); os.makedirs(os.path.dirname(out), exist_ok=True)
    assert not os.path.exists(out) or open(out, encoding='utf-8').read() == t, out
    open(out, 'w', encoding='utf-8', newline='\n').write(t)
    d = list(difflib.unified_diff(t0.split('\n'), t.split('\n'), fromfile=src, tofile=dst, lineterm='', n=1))
    rep += [f'## {dst}', '', f'source `{src}`, {len(reps)} asserted replacements', '', '```diff'] + d + ['```', '']
    print('derived', dst, len(reps), 'replacements')
open(REP, 'w', encoding='utf-8', newline='\n').write('\n'.join(rep) + '\n')
