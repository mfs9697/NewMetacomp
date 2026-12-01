function T=g2_lp2b2_tests(C,prm,outDir)
%G2_LP2B2_TESTS  Geometry-only controls of LP2-B2.1 (analytic + CAD; NO generateMesh, NO FEM). Not an S12 mesh.
%  T = g2_lp2b2_tests(C, prm, outDir)      C: g2_lp2b1s11_context('Preflight',false); prm: design parameters; outDir fresh folder
% Synthetic targets are built from the ACCEPTED soft1 S11 polyline (P11) by replacing the direction of a hypothetical next segment
% (a geometry probe only; never a forecast). CAD-only controls use g2_lp2b2_exterior_mesh(...,'CADOnly',true) on P11 (no mesh).
% The phase-audit copy is controlled on the ACCEPTED soft1 S11 MESH (read only).
assert(~isfolder(outDir),'G2LP2B2:HOLD_OVERWRITE','Output exists.');mkdir(outDir);
pol=C.a3.policy;cen=pol.geometry.centres_mm;R=pol.geometry.ringR_mm;fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));
St=g2_trajectory_record('read',fp('outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/STATE.mat'));P11=St.polyline_mm;rp=St.clearanceGeometry.ringPolygons;
r=struct('name',{},'pass',{},'info',{});
% ---- T01 regular envelope: tangency, orientation, closed-form area
E=g2_lp2b2_envelope([118 70],15,cen(1,:),R,1);tp=E.tangentPoints;
okT=abs(norm(tp.Aplus-E.T)-16)<1e-12&&abs(norm(tp.Bplus-E.c)-20.05)<1e-12&&abs(dot(E.nuPlus,tp.Bplus-tp.Aplus))<1e-12&& ...
 abs(dot(E.nuMinus,tp.Bminus-tp.Aminus))<1e-12&&abs(E.area-E.areaClosedForm)<=1e-12*E.area&&E.area>0;
mids=[E.T-16*E.u;E.c+20.05*E.u;.5*(tp.Aplus+tp.Bplus)+1e-6*E.nuPlus;.5*(tp.Aplus+tp.Bplus)-1e-6*E.nuPlus];
okT=okT&&isequal(g2_lp2b2_envq(E,'inside',mids).',[true true false true]);
r(end+1)=struct('name','T01_regularTangencyOrientationArea','pass',okT,'info',struct('area',E.area,'closedForm',E.areaClosedForm,'alpha_deg',E.alpha*180/pi));
% ---- T02 equal radii
E2=g2_lp2b2_envelope([0 0],20,[30 0],20,1);
r(end+1)=struct('name','T02_equalRadii','pass',E2.ok&&E2.alpha==0&&abs(E2.area-(pi*21^2+30*42))<=1e-12*E2.area,'info',struct('area',E2.area));
% ---- T03 containment, T04 wrong inputs
E3=g2_lp2b2_envelope([150 70],15,cen(1,:),R,1);
r(end+1)=struct('name','T03_containmentHold','pass',~E3.ok&&strcmp(E3.reason,'HOLD_ENVELOPE_CONTAINMENT'),'info',struct('reason',E3.reason));
bad={{[NaN 0],15,[1 1],19,1},{[0 0],-1,[30 0],19,1},{[0 0],15,[30 0],19,0},{[0 0 0],15,[30 0],19,1}};okW=true;
for i=1:numel(bad),Eb=g2_lp2b2_envelope(bad{i}{:});okW=okW&&~Eb.ok&&strcmp(Eb.reason,'HOLD_INPUT');end
r(end+1)=struct('name','T04_wrongInputsHold','pass',okW,'info',struct('cases',numel(bad)));
% ---- T05-T07 family decision on synthetic next segments of P11 (separated / near-touch / overlap)
gapAt=@(h)norm(P11(end,:)+4*[cosd(h),sind(h)]-cen(1,:))-R-15;
hs=bisect(@(h)gapAt(h)-.5,62.07,120);ho=bisect(@(h)gapAt(h)+.5,-60,62.07);hsep=120;   % v3: v2 bracketed [0, 62.07] (no root); gap rises with the heading
fam={};pss=[];fg={};
for h=[hsep,hs,ho]
 Ps=[P11;P11(end,:)+4*[cosd(h),sind(h)]];Dd=g2_lp2b2_design(Ps,[1 0 0],pol,prm,rp);fam{end+1}=Dd.family;pss(end+1)=Dd.pass;fg{end+1}=Dd.failedGates; %#ok<AGROW>
end
onlyD13=@(f)isempty(f)||isequal(f,{'D13_crossingAwayFromPolylineVertices'});   % b = 1 mm: D13 recorded, not asserted
r(end+1)=struct('name','T05_separatedIsLegacy','pass',strcmp(fam{1},'LEGACY')&&~pss(1),'info',struct('gap',gapAt(hsep)));
r(end+1)=struct('name','T06_nearTouchEnvelopeFamilyGates','pass',strcmp(fam{2},'ENVELOPE')&&onlyD13(fg{2})&&abs(gapAt(hs)-.5)<1e-9,'info',struct('gap',gapAt(hs),'heading',hs,'designPass',pss(2),'failedGates',{fg{2}}));
r(end+1)=struct('name','T07_overlapEnvelopeFamilyGates','pass',strcmp(fam{3},'ENVELOPE')&&onlyD13(fg{3})&&abs(gapAt(ho)+.5)<1e-9,'info',struct('gap',gapAt(ho),'heading',ho,'designPass',pss(3),'failedGates',{fg{3}}));
% ---- T08 join crossing (exactly through a tangent point) and T09 crossing on a tangent segment
A=E.tangentPoints.Aplus;nv=E.nuPlus;Xj=g2_lp2b2_envq(E,'crossings',[A-3*nv;A+3*nv]);
r(end+1)=struct('name','T08_crossingAtJoinFlagged','pass',numel(Xj)==2&&all([Xj.atJoin])&&numel(unique([Xj.component]))==2,'info',struct('n',numel(Xj)));
M=.5*(E.tangentPoints.Aplus+E.tangentPoints.Bplus);d=(E.tangentPoints.Bplus-E.tangentPoints.Aplus)/norm(E.tangentPoints.Bplus-E.tangentPoints.Aplus);
q=cosd(60)*d+sind(60)*nv;Xs=g2_lp2b2_envq(E,'crossings',[M-3*q;M+3*q]);
r(end+1)=struct('name','T09_tangentSegmentCrossing','pass',isscalar(Xs)&&Xs.component==2&&abs(Xs.angle_deg-60)<1e-9&&~Xs.atJoin,'info',struct('angle',Xs.angle_deg));
% ---- T10 station mismatch of two parallel bank lines (+-w) through a straight boundary at angle beta = 2w cot(beta)
w=.02;okM=true;mm=zeros(1,3);bet=[30 45 80];
for k=1:3
 tv=[cosd(bet(k)),sind(bet(k))];cr=@(o)g2_lp2b2_envq(E,'crossings',[M-3*tv+o*[-tv(2) tv(1)];M+3*tv+o*[-tv(2) tv(1)]]);
 % rotate frame: use the tangent segment as boundary; the bank direction makes angle beta with it
 dirB=cosd(bet(k))*d+sind(bet(k))*nv;nb=[-dirB(2),dirB(1)];XU=g2_lp2b2_envq(E,'crossings',[M-3*dirB+w*nb;M+3*dirB+w*nb]);
 XL=g2_lp2b2_envq(E,'crossings',[M-3*dirB-w*nb;M+3*dirB-w*nb]);mm(k)=abs(((XU.point-XL.point)*dirB.'));okM=okM&&abs(mm(k)-2*w*cotd(bet(k)))<1e-12;
end
r(end+1)=struct('name','T10_mismatchEquals2wCotBeta','pass',okM&&mm(2)<=2*w+1e-15&&mm(1)>2*w&&mm(3)<2*w,'info',struct('beta',bet,'mismatch',mm));
% ---- T11 two failing rings -> unsupported; T12 envelope near ring 2 (synthetic ring spacing) -> D06 fails
Pm=[101.6 0;101.6 25.4;132.4 95.25];Dm=g2_lp2b2_design(Pm,[1 1 0],pol,prm,rp);
r(end+1)=struct('name','T11_twoFailingRingsUnsupported','pass',strcmp(Dm.family,'UNSUPPORTED_MULTI_RING')&&~Dm.pass,'info',struct('gaps',Dm.legacyGuard.gap_mm));
p2=pol;p2.geometry.centres_mm(2,:)=[152.4 108];Ps=[P11;P11(end,:)+4*[cosd(hs),sind(hs)]];D2=g2_lp2b2_design(Ps,[1 0 0],p2,prm,rp);
r(end+1)=struct('name','T12_ring2TooCloseFailsD06','pass',~D2.gates.D06_otherRingsOutsideWithMargin&&~D2.pass,'info',struct('margins',D2.info.otherRingMargins_mm));
% ---- T13 CAD-only insertion on the accepted S11 geometry with a forced ring-1 envelope (arc crossing)
op=struct('BottomVertices_mm',[25.4 482.6],'TopVertices_mm',254);t11=(P11(end,:)-P11(end-1,:))/norm(P11(end,:)-P11(end-1,:));
E13=g2_lp2b2_envelope(P11(end,:),15,cen(1,:),R,1);
[~,X13]=evalc('g2_lp2b2_exterior_mesh(P11,''ExpectedVertices'',13,''ExpectedTangent'',t11,''BottomVertices_mm'',op.BottomVertices_mm,''TopVertices_mm'',op.TopVertices_mm,''SeedSpacing_mm'',0.4,''Envelope'',E13,''CADOnly'',true)');
% the b = 1 mm envelope (r1 = 16 mm = 4 increments) makes the bank crossing fall next to the polyline vertex four increments behind
% the tip: the engine must HOLD at the inherited forced-seed rule BEFORE any CAD (negative control of design gate D13)
ok13=strcmp(X13.stage,'HOLD_GUIDE_CROSSING_UNPAIRED')&&~isfield(X13,'cad');
r(end+1)=struct('name','T13_b1DegenerateCrossingHoldsBeforeCad','pass',ok13,'info',cadInfo(X13));
% CAD-insertion CODE control on the same accepted S11 geometry with a tip radius placing the crossing mid-increment (r1 = 18 mm).
% It verifies the exact insertion only; it is NOT a design proposal and not a parameter choice.
E13b=g2_lp2b2_envelope(P11(end,:),17,cen(1,:),R,1);
[~,X13b]=evalc('g2_lp2b2_exterior_mesh(P11,''ExpectedVertices'',13,''ExpectedTangent'',t11,''BottomVertices_mm'',op.BottomVertices_mm,''TopVertices_mm'',op.TopVertices_mm,''SeedSpacing_mm'',0.4,''Envelope'',E13b,''CADOnly'',true)');
ok13b=strcmp(X13b.stage,'CAD_ONLY_READY')&&X13b.cad.pass&&X13b.summary.cadFaces==5&&X13b.summary.envelopeCrossingPairs==1;
r(end+1)=struct('name','T13b_cadInsertionCodeControlArc','pass',ok13b,'info',cadInfo(X13b));
% ---- T14 CAD-only insertion with a tangent-SEGMENT crossing (synthetic centre beside the S11 tip; a code control, not a ring)
n11=[-t11(2),t11(1)];found=false;
for del=-12:2:2   % v3: v2 searched 0:2:12 only (crossing near a join or a vertex; none accepted)
 cf=P11(end,:)+30*n11+del*t11;Ef=g2_lp2b2_envelope(P11(end,:),15,cf,R,1);Xf=g2_lp2b2_envq(Ef,'crossings',P11);
 if Ef.ok&&isscalar(Xf)&&any(Xf.component==[2 4])&&Xf.joinDistance_mm>=3&&all(vecnorm(cen-cf,2,2)>R+20.05+1)&&all(g2_lp2b2_envq(Ef,'bbox')>[0 0 0 0]),found=true;break,end
end
ok14=false;inf14=struct('found',found);
if found
 [~,X14]=evalc('g2_lp2b2_exterior_mesh(P11,''ExpectedVertices'',13,''ExpectedTangent'',t11,''BottomVertices_mm'',op.BottomVertices_mm,''TopVertices_mm'',op.TopVertices_mm,''SeedSpacing_mm'',0.4,''Envelope'',Ef,''CADOnly'',true)');
 ok14=strcmp(X14.stage,'CAD_ONLY_READY')&&X14.cad.pass&&X14.summary.cadFaces==5;inf14=cadInfo(X14);inf14.component=Xf.component;inf14.delta=del;
end
r(end+1)=struct('name','T14_cadOnlyTangentSegmentCrossing','pass',ok14,'info',inf14);
% ---- T15 legacy tip guide refused by the envelope engine
try
 g2_lp2b2_exterior_mesh(P11,'ExpectedVertices',13,'ExpectedTangent',t11,'TipGuideRadius_mm',15,'Envelope',E13,'CADOnly',true);id15='<none>';
catch ME,id15=ME.identifier;end
r(end+1)=struct('name','T15_legacyTipGuideRefused','pass',strcmp(id15,'G2LP2B2:HOLD_LEGACY_TIP_GUIDE'),'info',struct('id',id15));
% ---- T16 phase-audit copy on the accepted soft1 S11 MESH: radius 15 == inherited; radius 3.3 passes
Dm11=load(fp('outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/MESH.mat'));
[~,A0]=evalc('g2_lp0_phase_audit(Dm11,Dm11.crackPolyline,C.lp2Policy)');[~,A15]=evalc('g2_lp2b2_phase_audit(Dm11,Dm11.crackPolyline,C.lp2Policy,15)');
[~,A33]=evalc('g2_lp2b2_phase_audit(Dm11,Dm11.crackPolyline,C.lp2Policy,3.3)');
r(end+1)=struct('name','T16_phaseAuditCopyControl','pass',A0.pass&&A15.pass&&A33.pass&&isequal(A15.clearanceGeometry,A0.clearanceGeometry), ...
 'info',struct('inherited',A0.pass,'copy15',A15.pass,'copy3p3',A33.pass));
% ---- T17 negative: a ring vertex within 15 mm (S12 H geometry, analytic) makes the 15 mm owner rule fail but not the 3.3 mm rule
tipH=[118.41326101517032,70.16742796998204];Q=rp{1};
r(end+1)=struct('name','T17_ownerRadiusArithmetic','pass',any(vecnorm(Q-tipH,2,2)<15)&&all(vecnorm(Q-tipH,2,2)>3.3+1),'info',struct('minVertex_mm',min(vecnorm(Q-tipH,2,2))));
T=struct('schema','NewMetacomp.G2.LP2B2_1.Tests.v1','physicalSolves',0,'meshesGenerated',0,'tests',r,'passed',nnz([r.pass]),'total',numel(r));
T.pass=T.passed==T.total;
fid=fopen(fullfile(outDir,'LP2B2_TESTS.json'),'w');fwrite(fid,jsonencode(T,'PrettyPrint',true),'char');fclose(fid);
for i=1:numel(r),fprintf('LP2B2_TEST %-40s %d\n',r(i).name,r(i).pass);end
fprintf('LP2B2_TESTS %d/%d\n',T.passed,T.total);
end

function x=bisect(f,a,b)
fa=f(a);for it=1:200,x=.5*(a+b);fx=f(x);if sign(fx)==sign(fa),a=x;fa=fx;else,b=x;end,end
end
function s=cadInfo(X)
s=struct('stage',X.stage,'message',X.message);
if isfield(X,'summary'),f={'seedStationMismatchForced_mm','minSeedSpacing_mm','guideCrossingPairs','envelopeCrossingPairs','cadFaces','cadEdges','faceIDs','envelopeProbe'};
 for k=1:numel(f),if isfield(X.summary,f{k}),s.(f{k})=X.summary.(f{k});end,end,end
if isfield(X,'cad'),s.cadChecks=X.cad.checks;s.faceArea_mm2=X.cad.faceArea_mm2;s.minNewEdge_mm=X.cad.minNewEdge_mm;s.droppedLength_mm=X.cad.droppedLength_mm;
 s.crossingVertexDeviation_mm=X.cad.crossingVertexDeviation_mm;end
end
