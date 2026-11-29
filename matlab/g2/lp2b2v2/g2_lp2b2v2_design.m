function D=g2_lp2b2v2_design(P,mask,pol,prm,ringPolys)
%G2_LP2B2V2_DESIGN  LP2-B2.1 v2 copy of g2_lp2b2_design (derived by lp2b2v2_derive_sources.py): ASYMMETRIC envelope
% E = conv(D(T, rT + bT) U D(c, rR + bR)) with prm.tipBuffer_mm = 0 and prm.ringBuffer_mm = 1 (g2_lp2b2v2_envelope); amended gates:
%  D03 original tip guide D(T,15) inside with the tip buffer bT (= 0: containment, no extra buffer)
%  D04/D05 ring disk and ring contour (circle and actual polygon) >= bR (1 mm) inside the envelope (unchanged meaning)
%  D08 collar D(T,3.3) inside with margin >= prm.collarMargin_mm (1 mm)
%  D13 BOTH individual bank crossing stations and their mean >= Hmin from every polyline vertex (v1 tested the mean only)
% All other gates unchanged. The actual inherited seed spacing is verified separately (g2_lp2b2v2_seedcheck).
% Inherited documentation of g2_lp2b2_design follows.
%G2_LP2B2_DESIGN  Analytic design record and design gates of the common refinement envelope for ONE frozen target (pure; no CAD/mesh).
%  D = g2_lp2b2_design(P, mask, pol, prm, ringPolys)
% P          frozen S12 polyline (mouth first, tip last)            mask: 1x3 activity of the architecture
% pol        LP2-A3 policy (geometry, ringProximityGuard, qAnnuli_mm)
% prm        design parameters: tipGuideRadius_mm 15, buffer_mm 1, minGap_mm 1, minCadEdge_mm 1.5, channelHalfWidth_mm 0.02,
%            rimRadius_mm 3.3, Hmin_mm 0.12, maxArcSpan_rad pi/2, plateMargin_mm 1, otherRingMargin_mm 1
% ringPolys  actual ring-1..3 polygons of the parent mesh (for the legacy 15 mm owner prediction only)
% Family rule (B2.1): the envelope family applies iff the ORIGINAL 1 mm guard fails and it fails for exactly one ring i; the envelope
% joins the tip guide with ring i only. Separated (guard passes) -> legacy family, no envelope; two failing rings -> unsupported.
% Gates D01-D19 (all must hold; a failing gate is a design HOLD before any CAD):
%  D01 legacy guard fails for exactly one ring (ring 1 here)       D02 envelope non-degenerate (no containment)
%  D03 tip guide D(T,15) inside with buffer >= b                    D04 ring disk D(c,19.05) inside with buffer >= b
%  D05 ring contour (circle and actual polygon) >= b from the envelope boundary
%  D06 the other ring contours >= otherRingMargin outside the envelope   D07 envelope inside the plate with plateMargin
%  D08 collar D(T,3.3) inside with buffer >= b                      D09 crack centre line crosses the boundary exactly once (not at a join)
%  D10 each bank path crosses exactly once, same component and segment as the other bank, not at a join
%  D11 predicted forced-pair station mismatch <= 2w (equivalently crossing angle >= 45 deg for straight boundary pieces)
%  D12 crossings >= minCadEdge from every component join            D13 crossing stations >= Hmin from every polyline vertex
%  D14 every predicted envelope CAD edge >= minCadEdge (arcs split into <= 90 deg pieces)
%  D15 no artificial circle inside the envelope: only the ring-1 contour and hole 1 lie inside; holes 2, 3 outside
%  D16 crack polyline >= 1.52 mm (minSegmentRingClearance) from every nominal ring contour
%  D17 deterministic envelope-face probe exists                     D18 physical q-support clearance (2.6 + 1 mm) to every ring polygon
%  D19 protected collar (3.3 mm) clear of every ring polygon by >= 1 mm
% Predictions of the LEGACY-family gates (recorded, not design gates): auditor/admissibility K9 (dT > 15 + 3R), clearance HOLD_TIP_GUIDE,
% guard classification, 15 mm owner-free / matrix-only phase conditions (ring-1 polygon vertices within 15 mm of the tip).
F=g2_polyline_frame(P);tip=F.tip;t=F.t;n=F.n;N=size(P,1);w=prm.channelHalfWidth_mm;ro=prm.rimRadius_mm;
cen=pol.geometry.centres_mm;R=pol.geometry.ringR_mm;hr=pol.geometry.holeR_mm;W=pol.geometry.plate_mm;
G=g2_lp2a3_guard(tip,mask,pol);fail=find(G.gap_mm<pol.ringProximityGuard.minGap_mm);
D=struct('schema','NewMetacomp.G2.LP2B2_1.Design.v1','tip_mm',tip,'tangent',t,'mask',reshape(mask,1,3),'parameters',prm,'family','', ...
 'legacyGuard',G,'gates',struct(),'info',struct(),'predictions',struct(),'pass',false,'failedGates',{{}});
g=struct();g.D01_legacyGuardFailsExactlyOneRing=~G.pass&&isscalar(fail);
if G.pass,D.family='LEGACY';elseif isscalar(fail),D.family='ENVELOPE';else,D.family='UNSUPPORTED_MULTI_RING';end
i=1;if isscalar(fail),i=fail;end
E=g2_lp2b2v2_envelope(tip,prm.tipGuideRadius_mm,prm.tipBuffer_mm,cen(i,:),R,prm.ringBuffer_mm);D.envelope=rmfield(E,{});D.ringIndex=i;
g.D02_envelopeNonDegenerate=E.ok;
if ~E.ok
 v=cell2mat(struct2cell(g));f=fieldnames(g);D.gates=g;D.failedGates=f(~v).';return
end
b=prm.ringBuffer_mm;bT=prm.tipBuffer_mm;dB=@(p)g2_lp2b2_envq(E,'dist',p);ins=@(p)g2_lp2b2_envq(E,'inside',p);
dT=dB(tip);dC=dB(cen(i,:));
g.D03_tipGuideInsideWithBuffer=ins(tip)&&dT-prm.tipGuideRadius_mm>=bT-1e-12;   % v2: tip buffer bT = 0 (containment)
g.D04_ringDiskInsideWithBuffer=ins(cen(i,:))&&dC-R>=b-1e-12;
pv=ringPolys{i};dPoly=min(dB(pv));
g.D05_ringContourToBoundaryAtLeastBuffer=dC-R>=b-1e-12&&dPoly>=b-1e-12&&all(ins(pv));
oth=setdiff(1:3,i);mo=arrayfun(@(j)g2_lp2b2_envq(E,'distSet',cen(j,:))-R,oth);
g.D06_otherRingsOutsideWithMargin=all(mo>=prm.otherRingMargin_mm);
B=g2_lp2b2_envq(E,'bbox');pm=[B(1),W(1)-B(2),B(3),W(2)-B(4)];
g.D07_insidePlateWithMargin=all(pm>=prm.plateMargin_mm);
g.D08_collarInsideWithBuffer=dT-ro>=prm.collarMargin_mm-1e-12;   % v2: collar margin >= 1 mm
Xc=g2_lp2b2_envq(E,'crossings',P);
g.D09_centrelineCrossesOnce=numel(Xc)==1&&~any([Xc.atJoin]);
% bank paths exactly as the exterior engine (mitred offsets +-w; rim entry split at eta = +-w)
phi=(0:63)'*2*pi/64;Rv=tip+ro*(cos(phi)*t+sin(phi)*n);
EL=Rv(33,:)+w/(ro*sin(phi(32)))*(Rv(32,:)-Rv(33,:));ER=Rv(33,:)+w/(ro*abs(sin(phi(34))))*(Rv(34,:)-Rv(33,:));
m=zeros(max(N-2,0),2);for k=2:N-1,m(k-1,:)=(F.nn(k-1,:)+F.nn(k,:))/(1+dot(F.tt(k-1,:),F.tt(k,:)));end
PU=[P(1,:)+w*F.nn(1,:);P(2:N-1,:)+w*m;EL];PL=[P(1,:)-w*F.nn(1,:);P(2:N-1,:)-w*m;ER];
Cc=[P(1:N-1,:);Rv(33,:)];Sc=[0;cumsum(vecnorm(diff(Cc),2,2))];
XU=g2_lp2b2_envq(E,'crossings',PU);XL=g2_lp2b2_envq(E,'crossings',PL);
okB=numel(XU)==1&&numel(XL)==1&&~any([XU.atJoin XL.atJoin]);
if okB,okB=XU.component==XL.component&&XU.segment==XL.segment;end
g.D10_bankCrossingsPaired=okB;
mis=NaN;sU=NaN;sL=NaN;
if okB
 k=XU.segment;sU=Sc(k)+XU.xi*(Sc(k+1)-Sc(k));sL=Sc(k)+XL.xi*(Sc(k+1)-Sc(k));mis=abs(sU-sL);
end
g.D11_predictedMismatchAtMost2w=okB&&mis<=2*w;
jd=min([[Xc.joinDistance_mm],[XU.joinDistance_mm],[XL.joinDistance_mm],inf]);
g.D12_crossingsAwayFromJoins=okB&&jd>=prm.minCadEdge_mm;
vs=NaN;vsU=NaN;vsL=NaN;if okB,vs=min(abs(.5*(sU+sL)-Sc));vsU=min(abs(sU-Sc));vsL=min(abs(sL-Sc));end
g.D13_crossingAwayFromPolylineVertices=okB&&min([vs,vsU,vsL])>=prm.Hmin_mm;   % v2: both individual banks and the mean
pieces=predictPieces(E,XU,XL,okB,prm.maxArcSpan_rad);
g.D14_envelopeCadEdgesNotShort=okB&&~isempty(pieces)&&min([pieces.length])>=prm.minCadEdge_mm;
holeIn=arrayfun(@(j)ins(cen(j,:)),1:3);
g.D15_noArtificialCircleInside=isequal(holeIn,(1:3)==i)&&all(mo>0);
dRing=arrayfun(@(j)polyDist(P,cen(j,:))-R,1:3);
g.D16_crackClearOfRingContours=all(dRing>=pol.geometry.minSegmentRingClearance_mm);
pr=probe(E,tip,P,cen,R);g.D17_envelopeProbeExists=all(isfinite(pr));
tipPoly=arrayfun(@(j)ptPoly(tip,ringPolys{j}),1:3);qo=max(pol.qAnnuli_mm(:,2));
g.D18_qSupportClearOfRingPolygons=all(tipPoly-qo>=pol.geometry.minQClearance_mm);
g.D19_collarClearOfRingPolygons=all(tipPoly-ro>=1);
v=cell2mat(struct2cell(g));f=fieldnames(g);D.gates=g;D.failedGates=f(~v).';D.pass=all(v)&&strcmp(D.family,'ENVELOPE');
% ---- information and cost
legacyArea=unionArea(tip,prm.tipGuideRadius_mm,cen(i,:),R);
D.info=struct('envelopeArea_mm2',E.area,'envelopeAreaClosedForm_mm2',E.areaClosedForm,'perimeter_mm',E.perimeter,'tangentLength_mm',E.tangentLength, ...
 'alpha_deg',E.alpha*180/pi,'d_mm',E.d,'radii_mm',[E.r1,E.r2],'tangentPoints',E.tangentPoints, ...
 'legacyRefinedUnionArea_mm2',legacyArea,'additionalRefinedArea_mm2',E.area-legacyArea, ...
 'additionalT3Estimate',(E.area-legacyArea)/(sqrt(3)/4*1.5^2),'tipGuideBuffer_mm',dT-prm.tipGuideRadius_mm,'ringDiskBuffer_mm',dC-R, ...
 'ringPolygonToBoundary_mm',dPoly,'otherRingMargins_mm',mo,'plateMargins_mm',pm,'bbox_mm',B,'collarBuffer_mm',dT-ro, ...
 'centrelineCrossing',Xc,'upperCrossing',XU,'lowerCrossing',XL,'predictedMismatch_mm',mis,'crossingStations_mm',[sU,sL], ...
 'minJoinDistance_mm',jd,'crossingToPolylineVertex_mm',vs,'upperCrossingToVertex_mm',vsU,'lowerCrossingToVertex_mm',vsL,'predictedPieces',pieces,'crackToNominalRing_mm',dRing, ...
 'tipToRingPolygon_mm',tipPoly,'envelopeProbe',pr,'holeCentresInside',holeIn);
% ---- legacy-family predictions (not design gates)
dTc=vecnorm(cen-tip,2,2);
D.predictions=struct('K9_tip15_vs_3R',all(dTc>15+3*hr)&&all([tip(1),W(1)-tip(1),tip(2),W(2)-tip(2)]>15), ...
 'clearanceHoldTipGuide',any(dTc.'-R-15<=pol.geometry.distanceTolerance_mm), ...
 'guardPass',G.pass,'guardGap_mm',G.gap_mm, ...
 'ring1VerticesWithin15mm_parentPolygon',nnz(vecnorm(ringPolys{1}-tip,2,2)<15), ...
 'legacyOwnerFree15_pass_ifPolygonsUnchanged',all(cellfun(@(Q)all(vecnorm(Q-tip,2,2)>=15),ringPolys)));
end

function pieces=predictPieces(E,XU,XL,ok,mA)
% the loop is cut at the joins and at the two crossings; the piece between the two crossings (inside the channel) is dropped;
% arcs are split into ceil(span/mA) equal pieces (the same rule as g2_lp2b2_cad)
pieces=struct('component',{},'length',{});if ~ok,return,end
cm=E.components;
for k=1:4
 q=cm(k);
 if strcmp(q.type,'arc'),a=q.theta0;z=q.theta1;else,a=0;z=1;end
 br=[a,z];
 if XU.component==k,br=[br,XU.param,XL.param];end
 br=sort(br);
 for s=1:numel(br)-1
  if XU.component==k&&abs(br(s)-min(XU.param,XL.param))==0&&abs(br(s+1)-max(XU.param,XL.param))==0,continue,end  % channel piece
  if strcmp(q.type,'arc')
   span=br(s+1)-br(s);mm=ceil(span/mA-1e-12);
   for j=1:mm,pieces(end+1)=struct('component',k,'length',q.radius*span/mm); end %#ok<AGROW>
  else
   pieces(end+1)=struct('component',k,'length',norm(q.P1-q.P0)*(br(s+1)-br(s))); %#ok<AGROW>
  end
 end
end
end
function d=polyDist(P,c)
d=inf;for k=1:size(P,1)-1,v=P(k+1,:)-P(k,:);l=max(0,min(1,((c-P(k,:))*v.')/(v*v.')));d=min(d,norm(c-(P(k,:)+l*v)));end
end
function d=ptPoly(p,Q)
d=inf;n=size(Q,1);for k=1:n,a=Q(k,:);b=Q(mod(k,n)+1,:);v=b-a;l=max(0,min(1,((p-a)*v.')/(v*v.')));d=min(d,norm(p-(a+l*v)));end
end
function p=probe(E,tip,P,cen,R)
p=[NaN NaN];
for ph=0:15:345
 q=tip+9.65*[cosd(ph),sind(ph)];
 if g2_lp2b2_envq(E,'inside',q)&&g2_lp2b2_envq(E,'dist',q)>=2&&all(vecnorm(cen-q,2,2)-R>=2)&&polyDist(P,q)>=2,p=q;return,end
end
end
function A=unionArea(c1,r1,c2,r2)
% exact area of the union of two disks (lens formula)
d=norm(c2-c1);
if d>=r1+r2,A=pi*(r1^2+r2^2);return,end
if d<=abs(r1-r2),A=pi*max(r1,r2)^2;return,end
a1=acos((d^2+r1^2-r2^2)/(2*d*r1));a2=acos((d^2+r2^2-r1^2)/(2*d*r2));
lens=r1^2*(a1-sin(2*a1)/2)+r2^2*(a2-sin(2*a2)/2);A=pi*(r1^2+r2^2)-lens;
end
