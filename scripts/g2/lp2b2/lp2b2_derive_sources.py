"""Derive matlab/g2/lp2b2/g2_lp2b2_exterior_mesh.m and g2_lp2b2_join.m from the UNCHANGED LP2-A2 sources by explicit, asserted text
replacements (each pattern must occur exactly once). Everything not replaced stays byte-identical to the inherited routine.
usage: python -I lp2b2_derive_sources.py <repo>"""
import os, sys
R = sys.argv[1]
src = os.path.join(R, 'matlab', 'g2', 'lp2a2')
dst = os.path.join(R, 'matlab', 'g2', 'lp2b2')
t = open(os.path.join(src, 'g2_lp2a2_exterior_mesh.m'), 'rb').read().decode('utf-8').replace('\r\n', '\n')
REP = [
 ("function R = g2_lp2a2_exterior_mesh(P, varargin)\n",
  "function R = g2_lp2b2_exterior_mesh(P, varargin)\n"
  "%G2_LP2B2_EXTERIOR_MESH  LP2-B2.1 copy of g2_lp2a2_exterior_mesh with the COMMON REFINEMENT ENVELOPE (geometry only).\n"
  "% Derived from the unchanged g2_lp2a2_exterior_mesh by the asserted replacements of derive_exterior.py; differences:\n"
  "%  - no tip-guide circle (TipGuideRadius_mm must be empty); instead 'Envelope' (g2_lp2b2_envelope: buffered convex hull of the\n"
  "%    original 15 mm tip guide and the ring-1 disk) is inserted EXACTLY (circular arcs and common external tangent segments) into\n"
  "%    the decsg decomposition of the unchanged base geometry by g2_lp2b2_cad; the ring contours and holes stay exact decsg circles;\n"
  "%  - the analytic crossings of both crack banks with the envelope boundary are FORCED paired seeds exactly as the inherited guide\n"
  "%    crossings (same segment, same component, mismatch <= 2w, min seed spacing >= Hmin); a crossing at an envelope join is a HOLD;\n"
  "%  - five CAD faces (exterior, three ring faces, envelope face) identified by analytic probes; the envelope face gets\n"
  "%    EnvelopeHface_mm (1.5 = both original guide controls), the ring faces GuideHface_mm as before;\n"
  "%  - 'CADOnly',true returns after the face identification WITHOUT generateMesh (geometry-only controls).\n"
  "% Inherited documentation of g2_lp2a2_exterior_mesh follows.\n"
  "%G2_LP2A2_EXTERIOR_MESH (inherited)\n"),
 ("addParameter(ip,'TipGuideHface_mm',1.5,@(v)isnumeric(v)&&isscalar(v)&&v>0);\n",
  "addParameter(ip,'TipGuideHface_mm',1.5,@(v)isnumeric(v)&&isscalar(v)&&v>0);\n"
  "addParameter(ip,'Envelope',[],@isstruct);\n"
  "addParameter(ip,'EnvelopeHface_mm',1.5,@(v)isnumeric(v)&&isscalar(v)&&v>0);\n"
  "addParameter(ip,'MaxArcSpan_rad',pi/2,@(v)isnumeric(v)&&isscalar(v)&&v>0&&v<=pi/2);\n"
  "addParameter(ip,'CADOnly',false,@islogical);\n"),
 ("w=o.ChannelHalfWidth_mm;ro=o.RimRadius_mm;Rg=o.TipGuideRadius_mm;tg=~isempty(Rg);\n",
  "w=o.ChannelHalfWidth_mm;ro=o.RimRadius_mm;Rg=o.TipGuideRadius_mm;tg=~isempty(Rg);\n"
  "assert(~tg,'G2LP2B2:HOLD_LEGACY_TIP_GUIDE','The envelope family has no tip-guide circle (TipGuideRadius_mm must be empty).');\n"
  "Env=o.Envelope;assert(isstruct(Env)&&isfield(Env,'ok')&&Env.ok,'G2LP2B2:HOLD_ENVELOPE','A valid g2_lp2b2_envelope is required.');\n"),
 ("SP=seedPairs(upperPath,lowerPath,mSeg,circ);\n",
  "SP=seedPairs(upperPath,lowerPath,mSeg,circ,Env);\n"),
 ("R.summary.seedCount=size(upperSeed,1);",
  "envSeed=SP.fid>=10;R.summary.envelopeCrossingPairs=nnz(envSeed);\n"
  "if nnz(envSeed)~=1,R.stage='HOLD_GUIDE_CROSSING_UNPAIRED';R.message=sprintf('%d envelope crossing pairs (exactly 1 required).',nnz(envSeed));return,end\n"
  "R.summary.seedCount=size(upperSeed,1);"),
 ("[dl,~]=decsg(gd,sf,char(names{:}).');\nmodel=createpde(1);geometryFromEdges(model,dl);geom=model.Geometry;\nR.summary.cadFaces=geom.NumFaces;\nsample=[hx+2*hr,hy];\nif tg,sample=[sample;tip+.5*(ro+Rg)*t];end\nsample=[sample;xmax-25,(ymin+ymax)/2];\n",
  "[dl,~]=decsg(gd,sf,char(names{:}).');\n"
  "cctx=struct('outer',outer,'holeC',[hx,hy],'holeR',hr,'ringR',gr,'E',Env,'cross',[upperSeed(envSeed,:);lowerSeed(envSeed,:)],'eps_mm',1e-7,'maxArc',o.MaxArcSpan_rad);\n"
  "[dl,CI]=g2_lp2b2_cad(dl,cctx);R.cad=CI;\n"
  "if ~CI.pass,R.stage='HOLD_ENVELOPE_CAD';R.message=strjoin(CI.failed,', ');return,end\n"
  "model=createpde(1);geometryFromEdges(model,dl);geom=model.Geometry;\n"
  "R.summary.cadFaces=geom.NumFaces;R.summary.cadEdges=geom.NumEdges;R.summary.cadVertices=geom.NumVertices;R.dl=dl;\n"
  "eprobe=envelopeProbe(Env,tip,P,[hx,hy],gr);R.summary.envelopeProbe=eprobe;\n"
  "sample=[hx+2*hr,hy;eprobe;xmax-25,(ymin+ymax)/2];\n"),
 ("annulusFaces=fIDs(1:3);tipFace=[];if tg,tipFace=fIDs(4);end\n",
  "annulusFaces=fIDs(1:3);envFace=fIDs(4);R.summary.faceIDs=struct('rings',annulusFaces(:).','envelope',envFace,'exterior',fIDs(5));\n"),
 ("hface={annulusFaces(:)',o.GuideHface_mm};if tg,hface=[hface,{tipFace,o.TipGuideHface_mm}];end\n",
  "hface={annulusFaces(:)',o.GuideHface_mm,envFace,o.EnvelopeHface_mm};R.summary.hface=struct('rings',o.GuideHface_mm,'envelope',o.EnvelopeHface_mm);\n"
  "R.summary.hedgeEdges=struct('lipUpper',numel(lipU),'lipLower',numel(lipL),'rim',numel(unique(rimCAD)),'holes',cellfun(@numel,holeCAD).');\n"
  "if o.CADOnly,R.pass=true;R.stage='CAD_ONLY_READY';R.message='CAD built and faces identified; no mesh generated.';R.geometryModel=model;return,end\n"),
 ("R.summary.controls=struct('Hmin_mm',o.Hmin_mm,'Hmax_mm',o.Hmax_mm,'Hgrad',o.Hgrad,'lipHedge_mm',o.Hedge_mm, ...\n 'guideHface_mm',o.GuideHface_mm,'rimHedge_mm',chord,'tipGuideRadius_mm',Rg,'tipGuideHface_mm',o.TipGuideHface_mm);\n",
  "R.summary.controls=struct('Hmin_mm',o.Hmin_mm,'Hmax_mm',o.Hmax_mm,'Hgrad',o.Hgrad,'lipHedge_mm',o.Hedge_mm, ...\n 'guideHface_mm',o.GuideHface_mm,'rimHedge_mm',chord,'tipGuideRadius_mm',Rg,'tipGuideHface_mm',o.TipGuideHface_mm, ...\n 'envelopeHface_mm',o.EnvelopeHface_mm,'envelopeBuffer_mm',Env.b,'envelopeRadii_mm',[Env.r1,Env.r2]);\n"),
 ("function SP=seedPairs(PU,PL,mSeg,circ)\n",
  "function SP=seedPairs(PU,PL,mSeg,circ,Env)\n"),
 ("cU=crossings(PU,circ);cL=crossings(PL,circ);   % rows [segment xi circle]\n",
  "cU=sortrows([crossings(PU,circ);envCross(PU,Env)],[1 2]);cL=sortrows([crossings(PL,circ);envCross(PL,Env)],[1 2]);   % rows [segment xi id]: circles 1-3, envelope 10+component\n"
  "if any(isnan(cU(:)))||any(isnan(cL(:))),SP.ok=false;SP.message='Bank crossing at an envelope join.';SP.QU=[];SP.QL=[];SP.seg=[];SP.xiU=[];SP.xiL=[];SP.forced=[];SP.fid=[];return,end\n"),
 (" SP.QU=[];SP.QL=[];SP.seg=[];SP.xiU=[];SP.xiL=[];SP.forced=[];return\nend\n",
  " SP.QU=[];SP.QL=[];SP.seg=[];SP.xiU=[];SP.xiL=[];SP.forced=[];SP.fid=[];return\nend\n"),
 ("QU=PU(1,:);QL=PL(1,:);seg=1;xU=0;xL=0;fr=false;\n",
  "QU=PU(1,:);QL=PL(1,:);seg=1;xU=0;xL=0;fr=false;fi=0;\n"),
 (" m=mSeg(k);a=(1:m-1)'/m;b=a;f=false(m-1,1);r=find(cU(:,1)==k);\n",
  " m=mSeg(k);a=(1:m-1)'/m;b=a;f=false(m-1,1);id=zeros(m-1,1);r=find(cU(:,1)==k);\n"),
 ("  if j>=1&&j<=m-1&&~f(j),a(j)=cU(q,2);b(j)=cL(q,2);f(j)=true;\n  else,a=[a;cU(q,2)];b=[b;cL(q,2)];f=[f;true];end %#ok<AGROW>\n",
  "  if j>=1&&j<=m-1&&~f(j),a(j)=cU(q,2);b(j)=cL(q,2);f(j)=true;id(j)=cU(q,3);\n  else,a=[a;cU(q,2)];b=[b;cL(q,2)];f=[f;true];id=[id;cU(q,3)];end %#ok<AGROW>\n"),
 (" [a,o]=sort(a);b=b(o);f=f(o);\n",
  " [a,o]=sort(a);b=b(o);f=f(o);id=id(o);\n"),
 (" a=[a;1];b=[b;1];f=[f;false]; %#ok<AGROW>\n",
  " a=[a;1];b=[b;1];f=[f;false];id=[id;0]; %#ok<AGROW>\n"),
 (" seg=[seg;sg];xU=[xU;x1];xL=[xL;x2];fr=[fr;f]; %#ok<AGROW>\n",
  " seg=[seg;sg];xU=[xU;x1];xL=[xL;x2];fr=[fr;f];fi=[fi;id]; %#ok<AGROW>\n"),
 ("SP.QU=QU;SP.QL=QL;SP.seg=seg;SP.xiU=xU;SP.xiL=xL;SP.forced=fr;SP.nForced=nnz(fr);SP.forcedSeg=unique(cU(:,1));\nend\n",
  "SP.QU=QU;SP.QL=QL;SP.seg=seg;SP.xiU=xU;SP.xiL=xL;SP.forced=fr;SP.nForced=nnz(fr);SP.forcedSeg=unique(cU(:,1));SP.fid=fi;\nend\n\n"
  "function C=envCross(Pth,Env)\n"
  "% analytic crossings (0<xi<1) of every path segment with the envelope boundary: rows [segment xi 10+component]; a crossing at a\n"
  "% component join is returned as a NaN row (the caller HOLDs: no deterministic component assignment)\n"
  "X=g2_lp2b2_envq(Env,'crossings',Pth);C=zeros(0,3);\n"
  "for i=1:numel(X)\n"
  " if X(i).atJoin,C=[C;NaN NaN NaN];else,C=[C;X(i).segment,X(i).xi,10+X(i).component];end %#ok<AGROW>\n"
  "end\n"
  "end\n\n"
  "function p=envelopeProbe(Env,tip,P,hc,gr)\n"
  "% deterministic interior probe of the envelope face: the first of tip + 9.65 (cos phi, sin phi), phi = 0,15,...,345 deg, that is inside\n"
  "% the envelope at >= 2 mm from its boundary, >= 2 mm outside every ring contour and >= 2 mm from the crack polyline\n"
  "p=[NaN NaN];\n"
  "for ph=0:15:345\n"
  " q=tip+9.65*[cosd(ph),sind(ph)];\n"
  " dC=inf;for k=1:size(P,1)-1,v=P(k+1,:)-P(k,:);l=max(0,min(1,((q-P(k,:))*v.')/(v*v.')));dC=min(dC,norm(q-(P(k,:)+l*v)));end\n"
  " if g2_lp2b2_envq(Env,'inside',q)&&g2_lp2b2_envq(Env,'dist',q)>=2&&all(vecnorm(hc-q,2,2)-gr(:)>=2)&&dC>=2,p=q;return,end\n"
  "end\n"
  "end\n"),
]
for a, b in REP:
    n = t.count(a)
    assert n == 1, (n, a[:90])
    t = t.replace(a, b)
os.makedirs(dst, exist_ok=True)
open(os.path.join(dst, 'g2_lp2b2_exterior_mesh.m'), 'w', encoding='utf-8', newline='\n').write(t)
j = open(os.path.join(src, 'g2_lp2a2_join.m'), 'rb').read().decode('utf-8').replace('\r\n', '\n')
JREP = [
 ("function R = g2_lp2a2_join(P, varargin)\n",
  "function R = g2_lp2b2_join(P, varargin)\n"
  "%G2_LP2B2_JOIN  LP2-B2.1 copy of g2_lp2a2_join: identical, except that the exterior is g2_lp2b2_exterior_mesh (common refinement\n"
  "% envelope, ExteriorOptions must contain 'Envelope' and no TipGuideRadius_mm) and the summary records the envelope. The protected p010\n"
  "% kernel and collar (g2_kinked_regular_block, called with TipGuideRadius_mm = [] because the legacy tip-guide circle does not exist in\n"
  "% this family), the join, banks, q field and all 13 gates are unchanged. Derived by derive_exterior.py.\n"
  "%G2_LP2A2_JOIN (inherited documentation follows)\n"),
 ("E=g2_lp2a2_exterior_mesh(P,'ExpectedTangent',o.ExpectedTangent,'ExpectedVertices',o.ExpectedVertices,xo{:});\n",
  "E=g2_lp2b2_exterior_mesh(P,'ExpectedTangent',o.ExpectedTangent,'ExpectedVertices',o.ExpectedVertices,xo{:});\n"),
 ("R.exterior=rmfield(E,intersect(fieldnames(E),{'coord3','connect3'}));\n",
  "R.exterior=rmfield(E,intersect(fieldnames(E),{'coord3','connect3','geometryModel'}));\n"),
]
for a, b in JREP:
    n = j.count(a)
    assert n == 1, (n, a[:90])
    j = j.replace(a, b)
open(os.path.join(dst, 'g2_lp2b2_join.m'), 'w', encoding='utf-8', newline='\n').write(j)
print('derived', len(REP), 'exterior replacements,', len(JREP), 'join replacements')
# ---- phase audit copy with an explicit tip-guide radius argument (everything else byte-identical)
ph = open(os.path.join(R, 'matlab', 'g2', 'g2_lp0_phase_audit.m'), 'rb').read().decode('utf-8').replace('\r\n', '\n')
PREP = [
 ("function R=g2_lp0_phase_audit(D,P,pol)\n",
  "function R=g2_lp2b2_phase_audit(D,P,pol,guideRadius_mm)\n"
  "%G2_LP2B2_PHASE_AUDIT  LP2-B2.1 copy of g2_lp0_phase_audit with the tip-guide radius as an ARGUMENT (derived by derive_exterior.py).\n"
  "% guideRadius_mm = 15 reproduces the inherited audit (legacy family: the 15 mm tip guide must be free of ring owners / matrix only);\n"
  "% guideRadius_mm = 3.3 (protected collar) is the envelope-family physical condition: the protected block and every q support must\n"
  "% be free of ring owners, q clearance >= 1 mm unchanged. The radius enters exactly the two places where the inherited audit uses\n"
  "% 15 mm: opts.tipGuideRadius_mm of g2_m4b_activation_verify and frozenGeometry.tipGuideRadius_mm of the material policy passed to\n"
  "% the unchanged g2_material_phase_stage. Everything else is identical.\n"
  "%G2_LP0_PHASE_AUDIT (inherited documentation follows)\n"),
 ("here=fileparts(mfilename('fullpath'));pm=jsondecode(fileread(fullfile(here,'G2_MATERIAL_POLICY_v1.json')));\n",
  "here=fileparts(fileparts(mfilename('fullpath')));pm=jsondecode(fileread(fullfile(here,'G2_MATERIAL_POLICY_v1.json')));\n"
  "assert(pm.frozenGeometry.tipGuideRadius_mm==15,'G2LP2B2:HOLD_SOURCE','Material policy tip guide is not the inherited 15 mm.');pm.frozenGeometry.tipGuideRadius_mm=guideRadius_mm;\n"),
 ("'tip',P(end,:),'tipGuideRadius_mm',15,", "'tip',P(end,:),'tipGuideRadius_mm',guideRadius_mm,"),
]
for a, b in PREP:
    n = ph.count(a)
    assert n == 1, (n, a[:90])
    ph = ph.replace(a, b)
open(os.path.join(dst, 'g2_lp2b2_phase_audit.m'), 'w', encoding='utf-8', newline='\n').write(ph)
print('derived phase audit', len(PREP), 'replacements')
