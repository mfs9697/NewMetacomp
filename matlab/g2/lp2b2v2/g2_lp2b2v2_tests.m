function T=g2_lp2b2v2_tests(C,prm,op,outDir)
%G2_LP2B2V2_TESTS  LP2-B2.1 v2 controls (analytic, pre-CAD seeding, S11 CAD-only, phase contract on EXISTING meshes). NO generateMesh,
% NO FEM, NO S12 geometry. Synthetic targets are built from the ACCEPTED soft1 S11 polyline (P11); pseudo-tips are non-meshing fixtures.
assert(~isfolder(outDir),'G2LP2B2:HOLD_OVERWRITE','Output exists.');mkdir(outDir);
pol=C.a3.policy;cen=pol.geometry.centres_mm;R=pol.geometry.ringR_mm;fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));
s11='outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/';St=g2_trajectory_record('read',fp([s11 'STATE.mat']));P11=St.polyline_mm;rp=St.clearanceGeometry.ringPolygons;
t11=(P11(end,:)-P11(end-1,:))/norm(P11(end,:)-P11(end-1,:));r=struct('name',{},'pass',{},'info',{});
% ---- A1 asymmetric geometry
E=g2_lp2b2v2_envelope([118 70],15,0,cen(1,:),R,1);
okA1=E.ok&&E.r1==15&&E.r2==20.05&&abs(g2_lp2b2_envq(E,'dist',E.T)-15)<=1e-12&&abs(g2_lp2b2_envq(E,'dist',E.c)-20.05)<=1e-12&& ...
 abs(E.area-E.areaClosedForm)<=1e-12*E.area&&abs(dot(E.nuPlus,E.tangentPoints.Bplus-E.tangentPoints.Aplus))<1e-12&&strcmp(E.construction,'asymmetric');
r(end+1)=struct('name','A01_asymmetricGeometry','pass',okA1,'info',struct('r',[E.r1 E.r2],'area',E.area,'tipBuffer',g2_lp2b2_envq(E,'dist',E.T)-15,'ringBuffer',g2_lp2b2_envq(E,'dist',E.c)-R));
% ---- A2 buffer / input validation
bad={{[118 70],15,-0.1,cen(1,:),R,1},{[118 70],15,0,cen(1,:),R,0},{[118 70],15,0,cen(1,:),R,-1},{[118 70],NaN,0,cen(1,:),R,1}, ...
 {[118 70 1],15,0,cen(1,:),R,1},{[118 70],0.5,0,cen(1,:),R,1},{[118 70],15,Inf,cen(1,:),R,1}};okA2=true;
for i=1:numel(bad),Eb=g2_lp2b2v2_envelope(bad{i}{:});okA2=okA2&&~Eb.ok&&strcmp(Eb.reason,'HOLD_INPUT');end
r(end+1)=struct('name','A02_bufferAndInputValidation','pass',okA2,'info',struct('cases',numel(bad)));
% ---- A3 original symmetric failure through the ACTUAL inherited seeding (S11 geometry, v1 envelope b = 1 mm)
E1=g2_lp2b2_envelope(P11(end,:),15,cen(1,:),R,1);S1=g2_lp2b2v2_seedcheck(P11,t11,11,E1,op);
r(end+1)=struct('name','A03_symmetricB1FailsActualSeeding','pass',strcmp(S1.stage,'HOLD_GUIDE_CROSSING_UNPAIRED')&&min(S1.minSpacingUpper_mm,S1.minSpacingLower_mm)<op.Hmin_mm&&~S1.cadBuilt, ...
 'info',rmfield(S1,intersect(fieldnames(S1),{'forcedSeeds'})));
% ---- A4 asymmetric envelope, actual seeding on the S11 geometry; A5 S11 CAD-only insertion
E2=g2_lp2b2v2_envelope(P11(end,:),15,0,cen(1,:),R,1);S2=g2_lp2b2v2_seedcheck(P11,t11,11,E2,op);
r(end+1)=struct('name','A04_asymmetricActualSeedingS11','pass',S2.pass,'info',S2);
[~,X5]=evalc('g2_lp2b2v2_exterior_mesh(P11,''ExpectedVertices'',13,''ExpectedTangent'',t11,''BottomVertices_mm'',op.BottomVertices_mm,''TopVertices_mm'',op.TopVertices_mm,''SeedSpacing_mm'',op.SeedSpacing_mm,''Envelope'',E2,''CADOnly'',true)');
ok5=strcmp(X5.stage,'CAD_ONLY_READY')&&X5.cad.pass&&X5.summary.cadFaces==5;i5=struct('stage',X5.stage);
if isfield(X5,'cad'),i5.cadChecks=X5.cad.checks;i5.faceArea_mm2=X5.cad.faceArea_mm2;i5.minNewEdge_mm=X5.cad.minNewEdge_mm;end
r(end+1)=struct('name','A05_asymmetricCadOnlyS11','pass',ok5,'info',i5);
% ---- A6 join crossing flagged (deterministic, analytic)
A=E.tangentPoints.Aplus;Xj=g2_lp2b2_envq(E,'crossings',[A-3*E.nuPlus;A+3*E.nuPlus]);
r(end+1)=struct('name','A06_joinCrossingFlagged','pass',numel(Xj)==2&&all([Xj.atJoin]),'info',struct('n',numel(Xj)));
% ---- A7 legacy family unchanged, A8 multi-ring unsupported, A9 determinism, A10 D13 per bank, A11 wrapper equality
Ps=[P11;P11(end,:)+4*[cosd(120),sind(120)]];D7=g2_lp2b2v2_design(Ps,[1 0 0],pol,prm,rp);
r(end+1)=struct('name','A07_separatedIsLegacyFamily','pass',strcmp(D7.family,'LEGACY')&&~D7.pass,'info',struct('gap',D7.legacyGuard.gap_mm));
D8=g2_lp2b2v2_design([101.6 0;101.6 25.4;132.4 95.25],[1 1 0],pol,prm,rp);
r(end+1)=struct('name','A08_multiRingUnsupported','pass',strcmp(D8.family,'UNSUPPORTED_MULTI_RING')&&~D8.pass,'info',struct('gaps',D8.legacyGuard.gap_mm));
gapAt=@(h)norm(P11(end,:)+4*[cosd(h),sind(h)]-cen(1,:))-R-15;hs=bisect(@(h)gapAt(h)-.5,62.07,120);Pn=[P11;P11(end,:)+4*[cosd(hs),sind(hs)]];
Da=g2_lp2b2v2_design(Pn,[1 0 0],pol,prm,rp);Db=g2_lp2b2v2_design(Pn,[1 0 0],pol,prm,rp);Sa=g2_lp2b2v2_seedcheck(P11,t11,11,E2,op);
r(end+1)=struct('name','A09_deterministic','pass',isequal(Da,Db)&&isequal(Sa,S2),'info',struct('family',Da.family,'designPass',Da.pass,'failed',{Da.failedGates}));
p16=prm;p16.tipBuffer_mm=1;Dd=g2_lp2b2v2_design(Pn,[1 0 0],pol,p16,rp);
okA10=~Dd.gates.D13_crossingAwayFromPolylineVertices&&min([Dd.info.upperCrossingToVertex_mm,Dd.info.lowerCrossingToVertex_mm])<prm.Hmin_mm&& ...
 Dd.gates.D13_crossingAwayFromPolylineVertices==(min([Dd.info.crossingToPolylineVertex_mm,Dd.info.upperCrossingToVertex_mm,Dd.info.lowerCrossingToVertex_mm])>=prm.Hmin_mm);
r(end+1)=struct('name','A10_D13IndividualBanks','pass',okA10,'info',struct('mean',Dd.info.crossingToPolylineVertex_mm,'upper',Dd.info.upperCrossingToVertex_mm,'lower',Dd.info.lowerCrossingToVertex_mm));
Ew=g2_lp2b2_envelope([118 70],14,cen(1,:),R,1);
r(end+1)=struct('name','A11_wrapperEqualsDirectHull','pass',isequal(Ew.components,E.components)&&Ew.area==E.area,'info',struct());
% ---- B phase contract on EXISTING accepted meshes (controls; NOT S12 verification)
M1=load(fp([s11 'MESH.mat']));Mh=load(fp('outputs/g2_lp2a3_paths_v1/run_lp2a3_s9_s11_v1/H/S11/MESH.mat'));
K1=g2_lp2b2v2_phase_contract(M1,M1.crackPolyline,C);
r(end+1)=struct('name','B01_soft1S11MeshPasses','pass',K1.pass&&K1.legacy.inheritedPass&&K1.legacy.copy15EqualsInherited,'info',kinfo(K1));
K2=g2_lp2b2v2_phase_contract(Mh,Mh.crackPolyline,C);
r(end+1)=struct('name','B02_HS11MeshPasses','pass',K2.pass&&K2.legacy.inheritedPass&&K2.legacy.copy15EqualsInherited,'info',kinfo(K2));
u=(M1.crackPolyline(end,:)-cen(1,:))/norm(M1.crackPolyline(end,:)-cen(1,:));pt=@(d)cen(1,:)+(R+d)*u;
K3=g2_lp2b2v2_phase_contract(M1,M1.crackPolyline,C,'Tip',pt(12));
ok3=~K3.legacy.inheritedPass&&K3.legacy.copy15EqualsInherited&&isequal(cellstr(K3.legacy.stageVerifierFailed),{'tipGuideMatrixOnly'})&&K3.checks.P0_copy3p3&& ...
 K3.checks.P3_ringClearance&&~K3.checks.P4_wholeElements&&K3.checks.P6_singleRing;
r(end+1)=struct('name','B03_expectedLegacyFailureFixture12mm','pass',ok3,'info',kinfo(K3));
K4=g2_lp2b2v2_phase_contract(M1,M1.crackPolyline,C,'OwnerFlip',[1 1]);
r(end+1)=struct('name','B04_wrongBlockOwnerRejected','pass',~K4.checks.P1_blockMatrix&&~K4.pass,'info',kinfo(K4));
qe=M1.qActiveT6Rows(1);K5=g2_lp2b2v2_phase_contract(M1,M1.crackPolyline,C,'LabelFlip',qe);
r(end+1)=struct('name','B05_wrongQSupportLabelRejected','pass',~K5.checks.P2_qSupportMatrix&&~K5.pass,'info',kinfo(K5));
K6=g2_lp2b2v2_phase_contract(M1,M1.crackPolyline,C,'Tip',pt(3.2));
r(end+1)=struct('name','B06_qIntrusionFixtureRejected','pass',~K6.checks.P3_ringClearance&&~K6.checks.P0_copy3p3&&~K6.pass,'info',kinfo(K6));
K7=g2_lp2b2v2_phase_contract(M1,M1.crackPolyline,C,'Tip',pt(4.0));
r(end+1)=struct('name','B07_collarMarginFixtureRejected','pass',~K7.checks.P3_ringClearance&&K7.checks.P0_copy3p3&&~K7.pass,'info',kinfo(K7));
M8=M1;bn=M8.T6(5,4);M8.X6(bn,:)=cen(1,:)+[0,-15];   % one block midside node moved inside the ring-1 polygon (straddling fixture)
K8=g2_lp2b2v2_phase_contract(M8,M8.crackPolyline,C);
r(end+1)=struct('name','B08_straddlingNodeRejected','pass',~K8.checks.P4_wholeElements&&~K8.pass,'info',kinfo(K8));
T=struct('schema','NewMetacomp.G2.LP2B2_1.TestsV2.v1','physicalSolves',0,'meshesGenerated',0,'s12Geometry',false,'tests',r,'passed',nnz([r.pass]),'total',numel(r));
T.pass=T.passed==T.total;
fid=fopen(fullfile(outDir,'LP2B2V2_TESTS.json'),'w');fwrite(fid,jsonencode(T,'PrettyPrint',true),'char');fclose(fid);
for i=1:numel(r),fprintf('LP2B2V2_TEST %-42s %d\n',r(i).name,r(i).pass);end
fprintf('LP2B2V2_TESTS %d/%d\n',T.passed,T.total);
end

function x=bisect(f,a,b)
fa=f(a);for it=1:200,x=.5*(a+b);fx=f(x);if sign(fx)==sign(fa),a=x;fa=fx;else,b=x;end,end
end
function s=kinfo(K)
s=struct('pass',K.pass,'checks',K.checks,'legacy',K.legacy,'ringPolygonDistance_mm',K.ringPolygonDistance_mm,'collarMargin_mm',K.collarMargin_mm, ...
 'qMargin_mm',K.qMargin_mm,'maxNodeRadiusBlockAndQ_mm',K.maxNodeRadiusBlockAndQ_mm,'fixture',K.fixture);
end
