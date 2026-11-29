"""LP2-B2.1-WP2-R5A: derive the PROSPECTIVE v2d sources from UNCHANGED pinned v2c sources by asserted text replacements; write a unified
difference report. Never edits a source. Each entry is (pattern, replacement, expectedCount) or ('BLOCK', startMarker, endMarker, replacement)
(each marker exactly once; the block from the start marker through the end marker is replaced).
 g2_lp2b2v2c_ring_subdivide_v2.m -> lp2b2v2d/g2_lp2b2v2d_circle_subdivide.m
     the expected count n0 (76 rings, 152 holes) and the kind ('ring' | 'hole') become arguments; check count76 -> countExpected; new check
     sideLabels (hole sub-arcs: left face 0 = void, right face > 0; ring sub-arcs: both faces > 0); algorithm otherwise unchanged
 g2_lp2b2v2c_exterior_mesh.m -> lp2b2v2d/g2_lp2b2v2d_exterior_mesh.m
     'HoleParents' (three actual parent hole polygons) and 'HoleHedge_mm' (fixed 0.31); holes split at the parent vertices after the ring
     subdivision (HOLD_HOLE_SUBDIVISION); the 456 hole sub-arc edges identified at their analytic midpoints (HOLD_HOLE_CAD unless 152
     distinct per hole, 456 in total, disjoint from lips and rim; rings already disjoint from holes) and given Hedge_hole instead of the
     inherited 0.70 * 2 R sin(pi/120) on the 4 quadrant arcs
 g2_lp2b2v2c_join.m -> lp2b2v2d/g2_lp2b2v2d_join.m       exterior g2_lp2b2v2d_exterior_mesh; nothing else
 g2_lp2b2v2c_checks.m -> lp2b2v2d/g2_lp2b2v2d_checks.m   adds Kh = g2_lp2b2v2d_hole_check (H1-H5) against the actual parent hole polygons
 g2_lp2b2v2c_experiment_e3.m -> lp2b2v2d/g2_lp2b2v2d_experiment_e4.m   arms E4CAD (v2d CAD only + v2c CAD reference, 0 meshes) and E4 (v2d
     join, Hgrad 1.10 = E3, Hedge_ring 1.75, Hedge_hole 0.31; 64 checks, I1-I5, H1-H5; export adds parentHole1..3)
 s_lp2b2v2c_e3_template.m -> lp2b2v2d/s_lp2b2v2d_e4_template.m   E4 readiness, E4 function, output root experiment_v2d_e4, arm placeholder
usage: python -I lp2b2v2d_derive.py <repo> <reportPath>"""
import difflib, os, sys
R, REP = sys.argv[1:3]
J = lambda *p: os.path.join(R, *p)
V2C, V2D = 'matlab/g2/lp2b2v2c/', 'matlab/g2/lp2b2v2d/'
X = {
 (V2C + 'g2_lp2b2v2c_ring_subdivide_v2.m', V2D + 'g2_lp2b2v2d_circle_subdivide.m'): [
  ("function [dl2,I]=g2_lp2b2v2c_ring_subdivide_v2(dl,centres,ringR,parentPolys)\n",
   "function [dl2,I]=g2_lp2b2v2d_circle_subdivide(dl,centres,ringR,parentPolys,n0,kind)\n"
   "%G2_LP2B2V2D_CIRCLE_SUBDIVIDE  v2d generalisation (LP2-B2.1-WP2-R5A, review 6103386026; derived by lp2b2v2d_derive.py) of\n"
   "% g2_lp2b2v2c_ring_subdivide_v2, which is preserved unchanged: the same exact circular-arc subdivision at the ACTUAL parent vertices for\n"
   "% rings (kind 'ring', n0 = 76, ringR = 19.05) and holes (kind 'hole', n0 = 152, ringR = 6.35 = the hole radius). Differences: n0 and kind\n"
   "% are arguments; the 76-count check is named countExpected; new check sideLabels: every hole sub-arc keeps left face 0 (void, the circle interior\n"
   "% of a counter-clockwise arc) and right face > 0 (solid); every ring sub-arc keeps two solid faces. No extra vertex, no node deletion,\n"
   "% movement or repair. PROSPECTIVE. Inherited documentation (ring wording applies to either kind) follows.\n", 1),
  ("TOL=1e-12;n0=76;assert(size(dl,1)>=10&&iscell(parentPolys)&&numel(parentPolys)==size(centres,1),'G2LP2B2V2C:HOLD_INPUT','Bad input.');",
   "TOL=1e-12;assert(size(dl,1)>=10&&iscell(parentPolys)&&numel(parentPolys)==size(centres,1)&&isnumeric(n0)&&isscalar(n0)&&n0>=8&&n0==round(n0)&&any(strcmp(kind,{'ring','hole'})),'G2LP2B2V2D:HOLD_INPUT','Bad input.');", 1),
  ("count76", "countExpected", 5),   # 4 code occurrences + 1 in the inherited check list
  ("'labelsPreserved',true,'nonRingUnchanged',true", "'labelsPreserved',true,'sideLabels',true,'nonRingUnchanged',true", 1),
  ("&&all(new(10,:)==ringR);\n",
   "&&all(new(10,:)==ringR);\n"
   "  ck.sideLabels=ck.sideLabels&&(strcmp(kind,'hole')&&all(new(6,:)==0&new(7,:)>0)||strcmp(kind,'ring')&&all(all(new(6:7,:)>0)));\n", 1),
  ("I.pass=all(v);I.tolerance_mm=TOL;", "I.pass=all(v);I.tolerance_mm=TOL;I.kind=kind;I.nExpected=n0;", 1)],
 (V2C + 'g2_lp2b2v2c_exterior_mesh.m', V2D + 'g2_lp2b2v2d_exterior_mesh.m'): [
  ("function R = g2_lp2b2v2c_exterior_mesh(P, varargin)\n",
   "function R = g2_lp2b2v2d_exterior_mesh(P, varargin)\n"
   "%G2_LP2B2V2D_EXTERIOR_MESH  LP2-B2.1 v2d copy of g2_lp2b2v2c_exterior_mesh (derived by lp2b2v2d_derive.py, LP2-B2.1-WP2-R5A); differences:\n"
   "%  - 'HoleParents' (required: the three ACTUAL parent hole polygons, 152 vertices each) and 'HoleHedge_mm' (fixed 0.31 mm, about 1.10\n"
   "%    times the longest parent hole sub-arc 0.2823 mm, the ring precedent 1.75 / 1.59);\n"
   "%  - rings and holes are split by g2_lp2b2v2d_circle_subdivide (rings 76 as v2c; holes 152 at the parent vertices, after the rings and\n"
   "%    before geometryFromEdges; HOLD_HOLE_SUBDIVISION on any failed check, including the void-side labels);\n"
   "%  - the 456 hole sub-arc edges are identified at their analytic midpoints (HOLD_HOLE_CAD unless 152 distinct per hole, 456 in total,\n"
   "%    disjoint from the lip and rim edges; the ring check keeps them disjoint from the rings) and get Hedge_hole instead of the inherited\n"
   "%    0.70*2R*sin(pi/120) on the 4 quadrant arcs (48-point identification). PROSPECTIVE; no other change.\n", 1),
  ("addParameter(ip,'RingParents',{},@iscell);addParameter(ip,'RingHedge_mm',1.75,@(v)isnumeric(v)&&isscalar(v));\n",
   "addParameter(ip,'RingParents',{},@iscell);addParameter(ip,'RingHedge_mm',1.75,@(v)isnumeric(v)&&isscalar(v));\n"
   "addParameter(ip,'HoleParents',{},@iscell);addParameter(ip,'HoleHedge_mm',0.31,@(v)isnumeric(v)&&isscalar(v));\n", 1),
  ("'v2c fixes Hedge_ring = 1.75 mm (no alternative value).');\n",
   "'v2c fixes Hedge_ring = 1.75 mm (no alternative value).');\n"
   "assert(numel(o.HoleParents)==3,'G2KExt:HoleParents','v2d requires the three actual parent hole polygons.');\n"
   "assert(isequal(o.HoleHedge_mm,0.31),'G2KExt:HoleHedge','v2d fixes Hedge_hole = 0.31 mm (no alternative value).');\n", 1),
  ("[dl,RS]=g2_lp2b2v2c_ring_subdivide_v2(dl,[hx,hy],gr(1),o.RingParents);R.ringSubdivision=RS;\n"
   "if ~RS.pass,R.stage='HOLD_RING_SUBDIVISION';R.message=strjoin(RS.failed,', ');return,end\n",
   "[dl,RS]=g2_lp2b2v2d_circle_subdivide(dl,[hx,hy],gr(1),o.RingParents,76,'ring');R.ringSubdivision=RS;\n"
   "if ~RS.pass,R.stage='HOLD_RING_SUBDIVISION';R.message=strjoin(RS.failed,', ');return,end\n"
   "assert(all(hr==hr(1)),'G2KExt:HoleR','Equal hole radii required.');\n"
   "[dl,HS]=g2_lp2b2v2d_circle_subdivide(dl,[hx,hy],hr(1),o.HoleParents,152,'hole');R.holeSubdivision=HS;\n"
   "if ~HS.pass,R.stage='HOLD_HOLE_SUBDIVISION';R.message=strjoin(HS.failed,', ');return,end\n", 1),
  ("for k=1:3,ps=(0:47)'*2*pi/48;holeCAD{k}=unique(nearestEdge(geom,[hx(k)+hr(k)*cos(ps),hy(k)+hr(k)*sin(ps)]));end\n",
   "for k=1:3\n"
   " Qh=HS.parentOrdered{k};ah=atan2(Qh(:,2)-hy(k),Qh(:,1)-hx(k));dh=mod(ah([2:end,1])-ah,2*pi);amh=ah+dh/2;\n"
   " holeCAD{k}=nearestEdge(geom,[hx(k)+hr(k)*cos(amh),hy(k)+hr(k)*sin(amh)]);\n"
   "end\n"
   "holeAll=cell2mat(cellfun(@(e)e(:),holeCAD,'UniformOutput',false));\n"
   "if any(cellfun(@(e)numel(unique(e))~=152||numel(e)~=152,holeCAD))||numel(unique(holeAll))~=456||~isempty(intersect(holeAll,[lipU(:);lipL(:);rimCAD(:)]))\n"
   " R.stage='HOLD_HOLE_CAD';R.message=sprintf('Hole sub-arc edges %s (need 152 distinct each, 456 in total, disjoint).',mat2str(cellfun(@(e)numel(unique(e)),holeCAD).'));return\n"
   "end\n", 1),
  ("for k=1:3,hedge=[hedge,{holeCAD{k}(:)',.70*2*hr(k)*sin(pi/120)}];end", "for k=1:3,hedge=[hedge,{holeCAD{k}(:)',o.HoleHedge_mm}];end", 1),
  ("R.summary.ringHedge_mm=o.RingHedge_mm;R.summary.ringEdgeIDs=ringCAD;",
   "R.summary.ringHedge_mm=o.RingHedge_mm;R.summary.ringEdgeIDs=ringCAD;R.summary.holeHedge_mm=o.HoleHedge_mm;R.summary.holeEdgeIDs=holeCAD;", 1)],
 (V2C + 'g2_lp2b2v2c_join.m', V2D + 'g2_lp2b2v2d_join.m'): [
  ("function R = g2_lp2b2v2c_join(P, varargin)\n",
   "function R = g2_lp2b2v2d_join(P, varargin)\n"
   "%G2_LP2B2V2D_JOIN  LP2-B2.1 v2d copy of g2_lp2b2v2c_join (derived by lp2b2v2d_derive.py, LP2-B2.1-WP2-R5A): identical except the exterior\n"
   "% g2_lp2b2v2d_exterior_mesh (exact ring AND hole subdivision at the parent vertices, Hedge_ring, Hedge_hole). PROSPECTIVE.\n", 1),
  ("E=g2_lp2b2v2c_exterior_mesh(", "E=g2_lp2b2v2d_exterior_mesh(", 1)],
 (V2C + 'g2_lp2b2v2c_checks.m', V2D + 'g2_lp2b2v2d_checks.m'): [
  ("function [ck,R,Ki]=g2_lp2b2v2c_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,parentPolys)\n",
   "function [ck,R,Ki,Kh]=g2_lp2b2v2d_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,parentPolys,holeParents)\n"
   "%G2_LP2B2V2D_CHECKS  v2d copy of g2_lp2b2v2c_checks (derived by lp2b2v2d_derive.py, LP2-B2.1-WP2-R5A): identical, plus\n"
   "% Kh = g2_lp2b2v2d_hole_check (H1-H5, 152 expected) against the ACTUAL parent hole polygons holeParents. PROSPECTIVE.\n", 1),
  ("Ki=struct('pass',false,'failed',{{'NO_MESH'}});", "Ki=struct('pass',false,'failed',{{'NO_MESH'}});Kh=Ki;", 1),
  ("Ki.phaseMapPass=PM.pass;Ki.phaseMapMessage=PM.message;\n",
   "Ki.phaseMapPass=PM.pass;Ki.phaseMapMessage=PM.message;\n Kh=g2_lp2b2v2d_hole_check(D.X6,D.T6,PM.annulusOf,g.centres_mm,6.35,holeParents,152);\n", 1)],
 (V2C + 'g2_lp2b2v2c_experiment_e3.m', V2D + 'g2_lp2b2v2d_experiment_e4.m'): [
  ("function R=g2_lp2b2v2c_experiment_e3(arm,C,xr,outDir)\n",
   "function R=g2_lp2b2v2d_experiment_e4(arm,C,xr,outDir)\n"
   "%G2_LP2B2V2D_EXPERIMENT_E4  E4 copy of g2_lp2b2v2c_experiment_e3 (derived by lp2b2v2d_derive.py, LP2-B2.1-WP2-R5A). PROSPECTIVE: requires an\n"
   "% independent review, a budget extension and a fresh investigator release. Zero FEM; no S12 polyline, tip or CAD.\n"
   "% arm 'E4CAD'  CAD only: v2d CAD (rings 76 + holes 152 at the parent vertices) and, as reference, the unchanged v2c CAD; 0 generateMesh\n"
   "%     'E4'     v2d join on the soft1 S11 fixture, Hgrad 1.10 (= E3), Hedge_ring 1.75, Hedge_hole 0.31; 1 generateMesh; 64 checks, I1-I5,\n"
   "%              H1-H5; the export adds parentHole1..3 (STATE clearanceGeometry.holePolygons)\n", 1),
  ("assert(ismember(arm,{'E3'}),'G2LP2B2V2C:HOLD_INPUT'", "assert(ismember(arm,{'E4CAD','E4'}),'G2LP2B2V2D:HOLD_INPUT'", 1),
  ("parents=St.clearanceGeometry.ringPolygons;\n", "parents=St.clearanceGeometry.ringPolygons;holeParents=St.clearanceGeometry.holePolygons;\n", 1),
  ("hg=xr.e3.hgrad;assert(isequal(hg,1.10),'G2LP2B2V2C:HOLD_INPUT','E3 fixes Hgrad = 1.10 (no alternative value).');",
   "hg=xr.e4.hgrad;assert(isequal(hg,1.10),'G2LP2B2V2D:HOLD_INPUT','E4 fixes Hgrad = 1.10 (the E3 value; no alternative).');", 1),
  ("xc=[xo,{'RingParents',parents,'RingHedge_mm',xr.ringHedge_mm}];\n",
   "xc=[xo,{'RingParents',parents,'RingHedge_mm',xr.ringHedge_mm}];xd4=[xc,{'HoleParents',holeParents,'HoleHedge_mm',xr.holeHedge_mm}];\n", 1),
  ("'NewMetacomp.G2.LP2B2_1.V2CExperimentArm.e3','arm',arm,'hgrad',hg,", "'NewMetacomp.G2.LP2B2_1.V2DExperimentArm.e4','arm',arm,'hgrad',hg,'holeHedge_mm',xr.holeHedge_mm,", 1),
  ('BLOCK', " case 'E0'\n", "  R.e0=e;R.pass=all(cell2mat(struct2cell(e)));R.stage=X.stage;\n",
   " case 'E4CAD'\n"
   "  [~,X]=evalc('g2_lp2b2v2d_exterior_mesh(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,xd4{:},''CADOnly'',true)');\n"
   "  [~,X0]=evalc('g2_lp2b2v2c_exterior_mesh(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,xc{:},''CADOnly'',true)');\n"
   "  R.seconds=toc(tm);R.v2d=strip(X);R.v2cReference=strip(X0);\n"
   "  e=struct('stageReady',strcmp(X.stage,'CAD_ONLY_READY')&&strcmp(X0.stage,'CAD_ONLY_READY'));\n"
   "  RS=getf(X,'ringSubdivision',struct('pass',false,'subArcs',0,'breakpointMismatch_mm',inf));HS=getf(X,'holeSubdivision',struct('pass',false,'subArcs',0,'breakpointMismatch_mm',inf));\n"
   "  e.ringSubdivision=RS.pass&&isequal(RS.subArcs,[76 76 76])&&max(RS.breakpointMismatch_mm)<=1e-12;\n"
   "  e.holeSubdivision=HS.pass&&isequal(HS.subArcs,[152 152 152])&&max(HS.breakpointMismatch_mm)<=1e-12;\n"
   "  e.holeParentsExact=isfield(HS,'parentOrdered')&&all(arrayfun(@(h)isequal(sortrows(HS.parentOrdered{h}),sortrows(holeParents{h})),1:3));\n"
   "  e.cadExact=isfield(X,'cad')&&X.cad.pass;\n"
   "  e.fiveFaces=isfield(X.summary,'cadFaces')&&X.summary.cadFaces==5&&numel(unique([X.summary.faceIDs.rings,X.summary.faceIDs.envelope,X.summary.faceIDs.exterior]))==5;\n"
   "  e.ringEdges76=isfield(X.summary,'hedgeEdges')&&isequal(X.summary.hedgeEdges.rings(:).',[76 76 76]);\n"
   "  e.holeEdges152=isfield(X.summary,'hedgeEdges')&&isequal(X.summary.hedgeEdges.holes(:).',[152 152 152])&&isfield(X.summary,'holeEdgeIDs')&& ...\n"
   "   numel(unique(cell2mat(cellfun(@(x)x(:),X.summary.holeEdgeIDs(:),'UniformOutput',false))))==456;\n"
   "  e.otherEdgesAsV2c=isfield(X0.summary,'hedgeEdges')&&isfield(X.summary,'hedgeEdges')&&X.summary.hedgeEdges.lipUpper==X0.summary.hedgeEdges.lipUpper&& ...\n"
   "   X.summary.hedgeEdges.lipLower==X0.summary.hedgeEdges.lipLower&&X.summary.hedgeEdges.rim==X0.summary.hedgeEdges.rim&&isequal(X.summary.hedgeEdges.rings,X0.summary.hedgeEdges.rings);\n"
   "  e.edgeVertexIncrease444=isfield(X.summary,'cadEdges')&&X.summary.cadEdges-X0.summary.cadEdges==444&&X.summary.cadVertices-X0.summary.cadVertices==444;\n"
   "  e.faceIDsAsV2c=isfield(X.summary,'faceIDs')&&isequal(X.summary.faceIDs,X0.summary.faceIDs);\n"
   "  e.ringHedge175=isfield(X.summary,'ringHedge_mm')&&X.summary.ringHedge_mm==1.75;e.holeHedge031=isfield(X.summary,'holeHedge_mm')&&X.summary.holeHedge_mm==0.31;\n"
   "  arcs=[];if isfield(HS,'parentOrdered'),for h=1:3,Qh=HS.parentOrdered{h};ch=vecnorm(Qh([2:end,1],:)-Qh,2,2);arcs=[arcs;2*6.35*asin(ch/(2*6.35))];end,end %#ok<AGROW>\n"
   "  e.holeHedgeAboveLongestSubArc=~isempty(arcs)&&0.31>max(arcs);R.holeSubArc_mm=[min([arcs;inf]),max([arcs;-inf])];\n"
   "  R.e4cad=e;R.pass=all(cell2mat(struct2cell(e)));R.stage=X.stage;\n"),
  ("   [~,D]=evalc('g2_lp2b2v2c_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',xc,''MaxT3Elements'',op.MaxT3Elements)');",
   "   [~,D]=evalc('g2_lp2b2v2d_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',xd4,''MaxT3Elements'',op.MaxT3Elements)');", 1),
  ("{'stage','message','summary','cad','ringSubdivision'}", "{'stage','message','summary','cad','ringSubdivision','holeSubdivision'}", 1),
  ("[ck,Rc,Ki]=g2_lp2b2v2c_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,parents);", "[ck,Rc,Ki,Kh]=g2_lp2b2v2d_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,parents,holeParents);", 1),
  ("inf_=xr.e2.informative64(:);", "inf_=xr.e4.informative64(:);", 1),
  ("R.interface=Ki;", "R.interface=Ki;R.holes=Kh;R.holeQuadrants=quadrants(D.X6,D.T6,cen,6.35,holeParents);", 1),
  ("R.pass=D.pass&&R.checkNamesEqualReadiness&&isempty(R.applicable64Failed)&&Ki.pass;", "R.pass=D.pass&&R.checkNamesEqualReadiness&&isempty(R.applicable64Failed)&&Ki.pass&&Kh.pass;", 1),
  ("   for h=1:3,IX=ex64(IX,xd,sprintf('parentRing%d',h),parents{h});end\n",
   "   for h=1:3,IX=ex64(IX,xd,sprintf('parentRing%d',h),parents{h});end\n   for h=1:3,IX=ex64(IX,xd,sprintf('parentHole%d',h),holeParents{h});end\n", 1),
  ("fprintf('G2_LP2B2V2C_EXPERIMENT %s", "fprintf('G2_LP2B2V2D_EXPERIMENT %s", 1)],
 (V2C + 's_lp2b2v2c_e3_template.m', V2D + 's_lp2b2v2d_e4_template.m'): [
  ("% LP2-B2.1-WP2-R4A PROSPECTIVE driver template of the single E3 arm (Hgrad 1.10) of LP2B2-V2C-E (derived by lp2b2v2c_derive_e3.py). NOT RUN in\n"
   "% R4A; a release fills the two placeholders (__HEAD__, __RSHA__) and nothing else. NO FEM. One clean MATLAB session.\n",
   "% LP2-B2.1-WP2-R5A PROSPECTIVE driver template of ONE arm (__ARM__ = E4CAD or E4) of the v2d hole-boundary experiment (derived by\n"
   "% lp2b2v2d_derive.py). NOT RUN in R5A; a release fills the three placeholders (__HEAD__, __RSHA__, __ARM__) and nothing else. NO FEM.\n"
   "% One clean MATLAB session per arm; expected generateMesh method calls: E4CAD 0, E4 1.\n", 1),
  ("HEAD='__HEAD__';RSHA='__RSHA__';arm='E3';", "HEAD='__HEAD__';RSHA='__RSHA__';arm='__ARM__';", 1),
  ("addpath(fullfile(g2d,'lp2b2v2c'));", "addpath(fullfile(g2d,'lp2b2v2c'));addpath(fullfile(g2d,'lp2b2v2d'));", 1),
  ("root=fullfile(ex,'outputs','g2_lp2b2_1_v2','experiment_v2c_e3');", "root=fullfile(ex,'outputs','g2_lp2b2_1_v2','experiment_v2d_e4');", 1),
  ("rf=fullfile(g2d,'lp2b2v2c','G2_LP2B2_1_V2C_E3_READINESS.json');", "rf=fullfile(g2d,'lp2b2v2d','G2_LP2B2_1_V2D_E4_READINESS.json');", 1),
  ("  R=g2_lp2b2v2c_experiment_e3(arm,C,xr,od);", "  R=g2_lp2b2v2d_experiment_e4(arm,C,xr,od);", 1)]}
rep = ['# LP2-B2.1-WP2-R5A v2d source-difference report (generated by scripts/g2/lp2b2v2d/lp2b2v2d_derive.py)', '']
for (src, dst), reps in X.items():
    t = open(J(*src.split('/')), 'rb').read().decode('utf-8').replace('\r\n', '\n'); t0 = t
    for r in reps:
        if r[0] == 'BLOCK':
            _, a, b, new = r; assert t.count(a) == 1 and t.count(b) == 1, (src, a[:60], b[:60]); i = t.index(a); j = t.index(b) + len(b); assert j > i; t = t[:i] + new + t[j:]
        else:
            a, b, n = r; assert t.count(a) == n, (src, t.count(a), n, a[:90]); t = t.replace(a, b)
    out = J(*dst.split('/')); os.makedirs(os.path.dirname(out), exist_ok=True); assert not os.path.exists(out) or open(out, encoding='utf-8').read() == t, out
    open(out, 'w', encoding='utf-8', newline='\n').write(t)
    d = list(difflib.unified_diff(t0.split('\n'), t.split('\n'), fromfile=src, tofile=dst, lineterm='', n=1))
    rep += [f'## {dst}', '', f'source `{src}`, {len(reps)} asserted replacements', '', '```diff'] + d + ['```', '']
    print('derived', dst, len(reps), 'replacements')
open(REP, 'w', encoding='utf-8', newline='\n').write('\n'.join(rep) + '\n')
