function [ck,R]=g2_lp2b1s11_checks(D,P,t,k,mask,nominalGeom,Ref,C,pr)
%G2_LP2B1S11_CHECKS  The 40 preregistered geometry checks of ONE joined mesh (zero FEM, no mesh generation, no write).
%  [ck, R] = g2_lp2b1s11_checks(D, P, t, k, mask, nominalGeom, Ref, C, pr)
% D      joined mesh (g2_lp2a2_join output, or a saved MESH.mat with the same fields)
% P,t,k  fixed polyline, tip tangent, state index;  mask: case mask;  nominalGeom: clearance geometry of the parent STATE
% Ref    accepted mesh of a DIFFERENT geometry, used only for rigid-motion invariants (g2_lp2b1s11_block)
% C      g2_lp2a3_context;  pr: preregistration (wp1.limits, wp1.blockTolerances, wp1.phaseAreaRelTol, target)
% ck     struct of logical checks, field names = pr.wp1.checkNames;  R: reported details
% 13 baseline-free checks of the accepted LP2-B1 harness (unchanged), 6 independent quality/topology checks, 16
% protected-block checks (g2_lp2b1s11_block), 5 direct phase-area checks (g2_lp2b1s11_phase).
pol=C.policy;op=pol.meshFamily.ExteriorOptions;R=struct();ck=struct();
% ---- independent quality and topology (different algorithm from the join gates)
Mi=g2_lp2b1_metrics(D.X3,D.T3,1.8);rows=struct('coreLast',D.elementRows.core(end),'collarLast',D.elementRows.collar(end));
ctx=struct('polyline_mm',P,'tip_mm',P(end,:),'rows',rows,'centres_mm',pol.geometry.centres_mm,'ringR_mm',pol.geometry.ringR_mm,'holeR_mm',pol.geometry.holeR_mm, ...
 'guideR_mm',15,'collarR_mm',3.3,'coreR_mm',3.0,'plate_mm',pol.geometry.plate_mm,'extraVertexXY',D.extraVertexXY);
loops=g2_lp2b1s11_loops(Mi.boundaryEdgeNodes);
R.independent=struct('T3',Mi.T3,'minAngle_deg',Mi.minAngle_deg,'maxNeighborRatio',Mi.maxNeighborRatio,'violations',Mi.violations,'ratioCounts',Mi.ratioCounts, ...
 'allAreasPositive',Mi.allAreasPositive,'minArea_mm2',Mi.minArea_mm2,'nonmanifoldEdges',Mi.nonmanifoldEdges,'euler',Mi.euler,'boundaryLoops',loops, ...
 'edges',Mi.edges,'boundaryEdges',Mi.boundaryEdges,'usedNodes',Mi.usedNodes);
R.worstPairs=g2_lp2b1_locate(Mi,D.X3,D.T3,ctx,Mi.pairOrderDesc(1:min(5,end)));
if Mi.violations>0,R.violations=g2_lp2b1_locate(Mi,D.X3,D.T3,ctx,Mi.violationPairs);end
gv=cell2mat(struct2cell(D.gates));
ck.independentAgreesWithJoin=Mi.T3==D.summary.T3elements&&abs(Mi.maxNeighborRatio-D.summary.maxNeighborRatio)<=1e-12&&abs(Mi.minAngle_deg-D.summary.minAngle_deg)<=1e-10;
ck.join13=D.pass&&nnz(gv)==13&&numel(gv)==13;
lim=pr.wp1.limits;
ck.independentMinAngleAtLeast20=Mi.minAngle_deg>=lim.minAngle_deg;
ck.independentMaxNeighborRatioAtMost1p8=Mi.maxNeighborRatio<=lim.maxNeighborRatio&&Mi.violations==0;
ck.independentAllAreasPositive=Mi.allAreasPositive;
ck.independentNoNonmanifoldEdges=Mi.nonmanifoldEdges==0;
ck.eulerCharacteristicMinus2=Mi.euler==lim.eulerCharacteristic&&Mi.usedNodes==size(D.X3,1);
ck.fourBoundaryLoops=loops==lim.boundaryLoops;
% ---- protected block without a same-geometry baseline (direct + cross-geometry invariants)
Bk=g2_lp2b1s11_block(D,Ref,pr.wp1.blockTolerances);R.block=rmfield(Bk,'checks');
bf=fieldnames(Bk.checks);for i=1:numel(bf),ck.(['block_' bf{i}])=Bk.checks.(bf{i});end
% ---- every inherited q annulus inside the core (unchanged from the LP2-B1 harness)
qa=pol.qAnnuli_mm;tip=P(end,:);r6=vecnorm(D.X6-tip,2,2);qOK=true;qn=zeros(size(qa,1),1);
for j=1:size(qa,1)
 a=qa(j,1);b=qa(j,2);q=ones(size(r6));q(r6>=b)=0;tr=r6>a&r6<b;q(tr)=(b-r6(tr))/(b-a);
 act=find(max(q(D.T6),[],2)-min(q(D.T6),[],2)>1e-14);qn(j)=numel(act);
 qOK=qOK&&all(act<=D.elementRows.core(end))&&max(r6(unique(D.T6(act,:))))<3*cos(pi/64);
end
ck.allQAnnuliInsideCore=qOK;R.qAnnuliActiveRows=qn.';
R.tangentFrameMinusInput=norm(D.tipTangent(:).'-t(:).');ck.exactPolylineTangent=isequal(D.crackPolyline,P)&&R.tangentFrameMinusInput<=1e-12;
% ---- pairing and inherited audits (meshes that pass the join only)
auditNames={'pairingP1toP10','kinkedAudit34','phaseAuditFourMasks','ownerReMap','chords76','T3Budget','actualClearanceMatrixAdvance', ...
 'nominalClearanceMatrixAdvance','guide1mmEveryRing','phase_positiveAreas','phase_ringAnnuliTiled','phase_totalArea','phase_activeAreaEqualsActiveAnnuli','phase_counts'};
for f=auditNames,ck.(f{1})=false;end
if D.pass
 PA=g2_lp2a2_pairing_audit(D);R.pairing=struct('pass',PA.pass,'gatesPassed',PA.gatesPassed,'gatesTotal',PA.gatesTotal,'failedGates',{PA.failedGates},'metrics',PA.metrics);
 ck.pairingP1toP10=PA.pass&&PA.gatesPassed==10;
 D.tipTangent=t;Caud=struct('repo',C.repo,'here',C.here,'policy',C.lp2Policy);
 auditOK=false;
 try   % only the inherited audits and clearance calls (which assert) are inside the try
  [~,A,PM]=evalc('g2_lp1_audit(D,k,Caud)');
  Ra=g2_lp0_clearance(P(1:end-1,:),P(end,:),A.clearanceGeometry,pol);Ta=g2_lp2a3_classify(Ra,mask,pol,P(end,:));
  Rn=g2_lp0_clearance(P(1:end-1,:),P(end,:),nominalGeom,pol);Tn=g2_lp2a3_classify(Rn,mask,pol,P(end,:));
  auditOK=true;
 catch ME
  R.auditError=[ME.identifier ': ' ME.message];
 end
 if auditOK
  ck.kinkedAudit34=A.meshAudit.gatesPassed==34&&A.meshAudit.gatesTotal==34&&A.meshAudit.pass;
  cs=fieldnames(A.cases);pm=struct();for q=1:numel(cs),pm.(cs{q})=A.cases.(cs{q}).pass;end
  ck.phaseAuditFourMasks=A.pass&&numel(cs)==4&&all(cellfun(@(x)x,struct2cell(pm)));ck.ownerReMap=PM.pass;
  chords=arrayfun(@(q)size(q.chords,1),PM.interfaces);ck.chords76=isequal(chords(:).',[76 76 76]);
  ck.T3Budget=size(D.T3,1)<=op.MaxT3Elements;
  ck.actualClearanceMatrixAdvance=Ra.pass&&strcmp(Ta.classification,'MATRIX_ADVANCE');
  ck.nominalClearanceMatrixAdvance=Rn.pass&&strcmp(Tn.classification,'MATRIX_ADVANCE');
  ck.guide1mmEveryRing=Ta.ringProximity.pass&&Ta.ringProximity.minGap_mm>=1&&Tn.ringProximity.pass&&Tn.ringProximity.minGap_mm>=1;
  Ph=g2_lp2b1s11_phase(D,PM.annulusOf,mask,pol.geometry,pr.wp1.phaseAreaRelTol);
  pf=fieldnames(Ph.checks);for i=1:numel(pf),ck.(['phase_' pf{i}])=Ph.checks.(pf{i});end
  R.phase=rmfield(Ph,'checks');R.ownerRing=PM.annulusOf;
  R.audit=struct('meshAudit',sprintf('%d/%d',A.meshAudit.gatesPassed,A.meshAudit.gatesTotal),'failed',{A.meshAudit.failedGates},'phaseMasks',pm, ...
   'chordsPerCircle',chords(:).','actualClassification',Ta.classification,'nominalClassification',Tn.classification, ...
   'actualGuideRingGap_mm',Ta.ringProximity.gap_mm,'nominalGuideRingGap_mm',Tn.ringProximity.gap_mm,'actualClearance',Ra.metrics,'nominalClearance',Rn.metrics, ...
   'actualRing1PolygonDistance_mm',Ra.metrics.tipToRingPolygon_mm(1), ...
   'ring1PolygonDistanceEqualsS10Terminal_informative',isequal(Ra.metrics.tipToRingPolygon_mm(1),pr.target.actualArchivedRing1PolygonDistance_mm));
 end
end
end
