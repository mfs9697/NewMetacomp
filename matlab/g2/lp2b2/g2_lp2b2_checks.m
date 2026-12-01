function [ck,R]=g2_lp2b2_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz)
%G2_LP2B2_CHECKS  Preregistered checks of ONE LP2-B2.1 pilot mesh (zero FEM, no mesh generation, no write).
%  [ck, R] = g2_lp2b2_checks(D, P, t, k, mask, cs, Ref, C, pr, Dz)
% D     g2_lp2b2_join output                     P,t,k  frozen S12 polyline, tip tangent, state index 12 (ExpectedVertices 14)
% mask  case mask                                cs     frozen case record (S12_CANDIDATES.json case: legacy classification, metrics)
% Ref   accepted soft1 S11 MESH (rigid-motion reference of the protected block only; NOT a baseline)
% C     g2_lp2b1s11_context('Preflight',false)   pr     LP2-B2.1 preregistration          Dz  g2_lp2b2_design record of this target
% Three groups (names = pr.pilot.checkNames):
%  Q/B/A  inherited, family-neutral (must pass): independent quality/topology, join 13/13, q annuli, tangent, budget, the 16 protected
%         block checks of g2_lp2b1s11_block, pairing P1-P10, the 34-gate auditor EXCEPT its legacy tip-guide gate (G10 K1-K10 with K9),
%         state adapter, phase audit with the protected-collar radius (g2_lp2b2_phase_audit 3.3 mm), owner re-map, 76 chords, five direct
%         phase-area checks, physical clearance (every g2_lp0_clearance reason except the legacy HOLD_TIP_GUIDE);
%  L      legacy-family gates (recorded; must EQUAL the preregistered prediction, any deviation is a HOLD): auditor K9, phase audit with the
%         15 mm tip guide (prediction re-derived from the pilot's actual ring-1 vertices, and the copy equal to the unchanged
%         g2_lp0_phase_audit), clearance HOLD_TIP_GUIDE, the original guard classification = the frozen TERMINAL classification;
%  E      envelope (must pass): design gates, exact CAD partition, five faces, one envelope crossing pair, Hface 1.5 on the envelope and
%         ring faces, no material owner created by the envelope, q support owner-free.
pol=C.a3.policy;R=struct();ck=struct();rows=struct('coreLast',D.elementRows.core(end),'collarLast',D.elementRows.collar(end));
tip=P(end,:);cen=pol.geometry.centres_mm;Rr=pol.geometry.ringR_mm;
% ---------------------------------------------------------------- Q: independent quality / topology / q / tangent / budget
Mi=g2_lp2b1_metrics(D.X3,D.T3,1.8);
ctx=struct('polyline_mm',P,'tip_mm',tip,'rows',rows,'centres_mm',cen,'ringR_mm',Rr,'holeR_mm',pol.geometry.holeR_mm, ...
 'guideR_mm',15,'collarR_mm',3.3,'coreR_mm',3.0,'plate_mm',pol.geometry.plate_mm,'extraVertexXY',D.extraVertexXY);
loops=g2_lp2b1s11_loops(Mi.boundaryEdgeNodes);
R.independent=struct('T3',Mi.T3,'minAngle_deg',Mi.minAngle_deg,'maxNeighborRatio',Mi.maxNeighborRatio,'violations',Mi.violations,'ratioCounts',Mi.ratioCounts, ...
 'allAreasPositive',Mi.allAreasPositive,'minArea_mm2',Mi.minArea_mm2,'nonmanifoldEdges',Mi.nonmanifoldEdges,'euler',Mi.euler,'boundaryLoops',loops, ...
 'edges',Mi.edges,'boundaryEdges',Mi.boundaryEdges,'usedNodes',Mi.usedNodes);
R.worstPairs=g2_lp2b1_locate(Mi,D.X3,D.T3,ctx,Mi.pairOrderDesc(1:min(5,end)));
gv=cell2mat(struct2cell(D.gates));lim=pr.pilot.limits;
ck.Q01_independentAgreesWithJoin=Mi.T3==D.summary.T3elements&&abs(Mi.maxNeighborRatio-D.summary.maxNeighborRatio)<=1e-12&&abs(Mi.minAngle_deg-D.summary.minAngle_deg)<=1e-10;
ck.Q02_join13=D.pass&&nnz(gv)==13&&numel(gv)==13;
ck.Q03_minAngleAtLeast20=Mi.minAngle_deg>=lim.minAngle_deg;
ck.Q04_maxNeighborRatioAtMost1p8=Mi.maxNeighborRatio<=lim.maxNeighborRatio&&Mi.violations==0;
ck.Q05_allAreasPositive=Mi.allAreasPositive;
ck.Q06_noNonmanifoldEdges=Mi.nonmanifoldEdges==0;
ck.Q07_eulerMinus2=Mi.euler==lim.eulerCharacteristic&&Mi.usedNodes==size(D.X3,1);
ck.Q08_fourBoundaryLoops=loops==lim.boundaryLoops;
qa=pol.qAnnuli_mm;r6=vecnorm(D.X6-tip,2,2);qOK=true;qn=zeros(size(qa,1),1);
for j=1:size(qa,1)
 a=qa(j,1);b=qa(j,2);q=ones(size(r6));q(r6>=b)=0;tr=r6>a&r6<b;q(tr)=(b-r6(tr))/(b-a);
 act=find(max(q(D.T6),[],2)-min(q(D.T6),[],2)>1e-14);qn(j)=numel(act);
 qOK=qOK&&all(act<=D.elementRows.core(end))&&max(r6(unique(D.T6(act,:))))<3*cos(pi/64);
end
ck.Q09_allQAnnuliInsideCore=qOK;R.qAnnuliActiveRows=qn.';
R.tangentFrameMinusInput=norm(D.tipTangent(:).'-t(:).');ck.Q10_exactPolylineTangent=isequal(D.crackPolyline,P)&&R.tangentFrameMinusInput<=1e-12;
ck.Q11_T3Budget=size(D.T3,1)<=lim.maxT3;
% ---------------------------------------------------------------- B: protected block (local tip frame vs the accepted soft1 S11 MESH)
Bk=g2_lp2b1s11_block(D,Ref,pr.pilot.blockTolerances);R.block=rmfield(Bk,'checks');
bf=fieldnames(Bk.checks);for i=1:numel(bf),ck.(['B_' bf{i}])=Bk.checks.(bf{i});end
ck.B_nearTipStations57=Bk.info.nearTipStations==pr.pilot.nearTipStations;
% ---------------------------------------------------------------- A / L: pairing, auditor, phase, clearance
names={'A01_pairingP1toP10','A02_auditorAllButLegacyG10','A03_stateAdapter','A04_phaseAuditProtectedCollar','A05_ownerReMap','A06_chords76', ...
 'A07_phase_positiveAreas','A08_phase_ringAnnuliTiled','A09_phase_totalArea','A10_phase_activeAreaEqualsActiveAnnuli','A11_phase_counts', ...
 'A12_physicalClearance','L01_legacyAuditorK9AsPredicted','L02_legacyPhase15AsPredicted','L03_legacyPhaseCopyEqualsInherited', ...
 'L04_legacyClearanceTipGuideAsPredicted','L05_legacyClassificationAsFrozen','E06_noMaterialOwnerFromEnvelope','E07_qSupportOwnerFree'};
for f=names,ck.(f{1})=false;end
if D.pass
 PA=g2_lp2a2_pairing_audit(D);R.pairing=struct('pass',PA.pass,'gatesPassed',PA.gatesPassed,'gatesTotal',PA.gatesTotal,'failedGates',{PA.failedGates},'metrics',PA.metrics);
 ck.A01_pairingP1toP10=PA.pass&&PA.gatesPassed==10;
 D.tipTangent=t;j=fullfile(C.repo,'docs','research','crack-growth-gaps-2026','G2_SPECIMEN1_1990_GEOMETRY.json');
 p0=fullfile(C.repo,'outputs','g2_p010_isolated','run_20261118_163657_790','P010_ISOLATED_REGULAR_ONLY.mat');
 try
  [~,Q]=evalc('g2_kinked_mesh_auditor(D,j,p0,k+2)');
  gq=Q.gates;kq=Q.kGates;fn=fieldnames(gq);others=setdiff(fn,{'G10_kinkAdmissibilityK1toK10'});
  kOthers=rmfield(kq,'K9');
  ck.A02_auditorAllButLegacyG10=Q.gatesTotal==34&&all(cellfun(@(f)gq.(f),others))&&all(cell2mat(struct2cell(kOthers)));
  ck.L01_legacyAuditorK9AsPredicted=isequal(kq.K9,pr.pilot.predictions.(cs.id).K9)&&isequal(gq.G10_kinkAdmissibilityK1toK10,all(cell2mat(struct2cell(kq))));
  R.auditor=struct('gatesPassed',Q.gatesPassed,'gatesTotal',Q.gatesTotal,'failedGates',{Q.failedGates},'kGates',kq,'summary',Q.summary);
  [~,V]=evalc('g2_m2_state_adapter(D,''LP1'',D.crackPolyline)');ck.A03_stateAdapter=V.pass;
  [~,A33]=evalc('g2_lp2b2_phase_audit(D,D.crackPolyline,C.lp2Policy,3.3)');
  [~,A15]=evalc('g2_lp2b2_phase_audit(D,D.crackPolyline,C.lp2Policy,15)');
  [~,A0]=evalc('g2_lp0_phase_audit(D,D.crackPolyline,C.lp2Policy)');
  ck.A04_phaseAuditProtectedCollar=A33.pass;
  pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
  [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
  ck.A05_ownerReMap=PM.pass;chords=arrayfun(@(q)size(q.chords,1),PM.interfaces);ck.A06_chords76=isequal(chords(:).',[76 76 76]);
  Ph=g2_lp2b1s11_phase(D,PM.annulusOf,mask,pol.geometry,pr.pilot.phaseAreaRelTol);pf=fieldnames(Ph.checks);
  map=struct('positiveAreas','A07_phase_positiveAreas','ringAnnuliTiled','A08_phase_ringAnnuliTiled','totalArea','A09_phase_totalArea', ...
   'activeAreaEqualsActiveAnnuli','A10_phase_activeAreaEqualsActiveAnnuli','counts','A11_phase_counts');
  for i=1:numel(pf),ck.(map.(pf{i}))=Ph.checks.(pf{i});end
  R.phase=rmfield(Ph,'checks');
  ring1=X6ring(D.X6,cen(1,:),Rr);within15=nnz(vecnorm(ring1-tip,2,2)<15);
  anyWithin15=false;for h=1:3,anyWithin15=anyWithin15||any(vecnorm(X6ring(D.X6,cen(h,:),Rr)-tip,2,2)<15);end
  ck.L02_legacyPhase15AsPredicted=A15.pass==~anyWithin15;
  ck.L03_legacyPhaseCopyEqualsInherited=isequal(A15.pass,A0.pass)&&isequal(A15.map,A0.map)&&isequal(A15.legacyVerifier,A0.legacyVerifier);
  R.phaseAudits=struct('protectedCollar3p3',summ(A33),'legacy15',summ(A15),'inherited',summ(A0),'ring1VerticesWithin15mm',within15, ...
   'ringPolygonsIdenticalToParent_informative',isequal(ring1,cs.ring1Parent));
  geomA=struct('centres',cen,'ringPolygons',{arrayfun(@(h)X6ring(D.X6,cen(h,:),Rr),1:3,'UniformOutput',false)}, ...
   'holePolygons',{arrayfun(@(h)X6ring(D.X6,cen(h,:),pol.geometry.holeR_mm),1:3,'UniformOutput',false)});   % actual pilot-mesh polygons
  Ra=g2_lp0_clearance(P(1:end-1,:),tip,geomA,pol);Ta=g2_lp2a3_classify(Ra,mask,pol,tip);
  ck.A12_physicalClearance=all(strcmp(Ra.reasons,'HOLD_TIP_GUIDE'));
  ck.L04_legacyClearanceTipGuideAsPredicted=any(strcmp(Ra.reasons,'HOLD_TIP_GUIDE'))==pr.pilot.predictions.(cs.id).clearanceHoldTipGuide;
  ck.L05_legacyClassificationAsFrozen=strcmp(Ta.classification,cs.legacy.classification);
  R.clearance=struct('reasons',{Ra.reasons},'metrics',Ra.metrics,'classification',Ta.classification,'guardGap_mm',Ta.ringProximity.gap_mm, ...
   'frozenClassification',cs.legacy.classification);
  own=PM.annulusOf(:);X=D.X3;T=D.T3;cT=(X(T(:,1),:)+X(T(:,2),:)+X(T(:,3),:))/3;
  inE=g2_lp2b2_envq(Dz.envelope,'inside',cT);outRings=all(vecnorm(permute(cT,[1 3 2])-permute(cen,[3 1 2]),2,3)>Rr,2);
  in1=vecnorm(cT-cen(1,:),2,2)<Rr&vecnorm(cT-cen(1,:),2,2)>pol.geometry.holeR_mm;
  ck.E06_noMaterialOwnerFromEnvelope=all(own(inE&outRings)==0)&&all(own(in1)==1);
  ck.E07_qSupportOwnerFree=all(own(D.qActiveT6Rows)==0);
  R.envelopeElements=struct('inEnvelopeMatrix',nnz(inE&outRings),'inRing1Annulus',nnz(in1),'sizes',sizes(X,T,cT,tip,cen(1,:),Rr,pol.geometry.holeR_mm));
 catch ME
  R.auditError=[ME.identifier ': ' ME.message];
 end
end
% ---------------------------------------------------------------- E: envelope design and CAD
ex=D.exterior;
ck.E01_designGatesPass=Dz.pass;
ck.E02_cadExactPartition=isfield(ex,'cad')&&ex.cad.pass;
ck.E03_fiveFacesIdentified=ex.summary.cadFaces==5&&numel(unique([ex.summary.faceIDs.rings,ex.summary.faceIDs.envelope,ex.summary.faceIDs.exterior]))==5;
ck.E04_oneEnvelopeCrossingPair=ex.summary.envelopeCrossingPairs==1&&ex.summary.seedStationMismatchForced_mm<=2*ex.summary.channelHalfWidth_mm;
ck.E05_hface1p5EnvelopeAndRings=ex.summary.hface.envelope==1.5&&ex.summary.hface.rings==1.5;
ck.E08_bothOriginalRegionsInRefinedFaces=Dz.gates.D03_tipGuideInsideWithBuffer&&Dz.gates.D04_ringDiskInsideWithBuffer&&ck.E05_hface1p5EnvelopeAndRings;
R.cad=struct('faces',ex.summary.cadFaces,'edges',ex.summary.cadEdges,'vertices',ex.summary.cadVertices,'faceIDs',ex.summary.faceIDs, ...
 'faceArea_mm2',ex.cad.faceArea_mm2,'minNewEdge_mm',ex.cad.minNewEdge_mm,'droppedLength_mm',ex.cad.droppedLength_mm,'probe',ex.summary.envelopeProbe);
end

function Q=X6ring(X,c,R)
v=find(abs(vecnorm(X-c,2,2)-R)<=1e-6);[~,o]=sort(atan2(X(v,2)-c(2),X(v,1)-c(1)));Q=X(v(o),:);
end
function s=summ(A)
s=struct('pass',A.pass,'map',A.map,'legacyVerifier',A.legacyVerifier,'legacyNegatives',A.legacyNegatives);
if isfield(A,'ownerOracle'),s.ownerOracle=A.ownerOracle;end
if isfield(A,'cases'),cs=fieldnames(A.cases);for i=1:numel(cs),c=A.cases.(cs{i});s.cases.(cs{i})=struct('pass',c.pass,'failed',{c.failed});end,end
if isfield(A,'activationNegatives'),s.activationNegatives=A.activationNegatives.pass;end
end
function S=sizes(X,T,cT,tip,c1,R,hr)
L=max([vecnorm(X(T(:,2),:)-X(T(:,1),:),2,2),vecnorm(X(T(:,3),:)-X(T(:,2),:),2,2),vecnorm(X(T(:,1),:)-X(T(:,3),:),2,2)],[],2);
rT=vecnorm(cT-tip,2,2);r1=vecnorm(cT-c1,2,2);g1=rT<15&rT>3.3;g2=r1<R&r1>hr;
S=struct('tipGuideRegion',st(L(g1)),'ring1Annulus',st(L(g2)));
end
function s=st(v)
if isempty(v),s=struct('n',0,'maxLongestEdge_mm',NaN,'p95LongestEdge_mm',NaN,'meanLongestEdge_mm',NaN);return,end
v=sort(v);s=struct('n',numel(v),'maxLongestEdge_mm',v(end),'p95LongestEdge_mm',v(max(1,ceil(.95*numel(v)))),'meanLongestEdge_mm',mean(v));
end
