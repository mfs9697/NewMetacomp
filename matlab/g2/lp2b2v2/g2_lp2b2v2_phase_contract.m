function K=g2_lp2b2v2_phase_contract(D,P,C,varargin)
%G2_LP2B2V2_PHASE_CONTRACT  LP2-B2.1 v2 phase/clearance contract of the envelope family (geometry only; no FEM; no write).
%  K = g2_lp2b2v2_phase_contract(D, P, C, ...)
% D  mesh (X3,T3,X6,T6,banks,elementRows,...), P crack polyline (tip = last row), C = g2_lp2b1s11_context('Preflight',false)
% Options (CONTROLS ONLY, never for an actual pilot record): 'Tip' (1x2 pseudo-tip: non-meshing fixture), 'OwnerFlip' ([elements, owner]),
% 'LabelFlip' (elements set to phase 2 in every mask), 'ClearanceGeometryFromMesh' (true).
% LEGACY-FAMILY DIAGNOSTICS (recorded, never silently passed): the unchanged g2_lp0_phase_audit (15 mm tip guide); the unchanged
% g2_material_phase_stage with its failed-check list (exact attribution); the derived copy g2_lp2b2_phase_audit at 15 mm must EQUAL the
% unchanged audit (pass, map, legacyVerifier, legacyNegatives, per-case pass/failed).
% ENVELOPE-FAMILY CONDITIONS (all required; K.pass):
%  P0 copy3p3        g2_lp2b2_phase_audit at the protected-collar radius 3.3 mm passes (owner oracle, conforming chords, four masks,
%                    q radii and minQClearance 1 mm unchanged, negatives)
%  P1 blockMatrix    every protected-block element (rows 1..2916) owner 0 AND phase label 1 in every one of the four masks
%  P2 qSupportMatrix every element with ANY T6 node strictly inside ANY q-support outer radius owner 0 AND label 1 in every mask
%  P3 ringClearance  actual ring polygons (mesh nodes on the contours, closed polygons, segment distance): tip outside every polygon,
%                    dist(tip, polygon) - 3.3 >= 1 mm and dist(tip, polygon) - max q radius >= 1 mm
%  P4 wholeElements  every T6 node of every block and q-support element within 3.3 mm (+1e-9) of the tip (straight-sided elements, hence
%                    each whole element inside the collar disk, which with P3 is >= 1 mm from every ring polygon edge) and no such node
%                    inside any ring polygon (no straddling, no intrusion)
%  P5 ownerMap       g2_material_phase_map passes with 76 chords on every ring
%  P6 singleRing     at most one ring fails the ORIGINAL 1 mm guard at the tip (multi-ring conflict fails closed)
%  P7 physical       (when the tip is the polyline tip) every g2_lp0_clearance reason except the legacy HOLD_TIP_GUIDE absent
ip=inputParser;addParameter(ip,'Tip',[]);addParameter(ip,'OwnerFlip',zeros(0,2));addParameter(ip,'LabelFlip',[]);parse(ip,varargin{:});o=ip.Results;
pol=C.a3.policy;lp=C.lp2Policy;cen=pol.geometry.centres_mm;Rr=pol.geometry.ringR_mm;tip=P(end,:);Pt=P;fixture=~isempty(o.Tip);
if fixture,tip=reshape(o.Tip,1,2);Pt(end,:)=tip;end
K=struct('schema','NewMetacomp.G2.LP2B2_1.PhaseContract.v2','fixture',fixture,'tip_mm',tip,'checks',struct(),'legacy',struct(),'pass',false);
% ---- legacy-family diagnostics
[~,A0]=evalc('g2_lp0_phase_audit(D,Pt,lp)');[~,A15]=evalc('g2_lp2b2_phase_audit(D,Pt,lp,15)');[~,A33]=evalc('g2_lp2b2_phase_audit(D,Pt,lp,3.3)');
pmJ=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));
[~,PMs,Vs]=evalc('g2_material_phase_stage(D,pmJ,Pt)');
K.legacy=struct('inheritedPass',A0.pass,'copy15Pass',A15.pass,'copy15EqualsInherited',eqA(A0,A15),'stageVerifierPass',Vs.pass, ...
 'stageVerifierFailed',{Vs.failed},'inheritedCases',casesOf(A0),'tipGuideRadius_mm',15);
% ---- owner map and labels
g=lp.geometry;[~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pmJ.phaseMap.onCircleTolerance_mm,''minGap_mm'',pmJ.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pmJ.phaseMap.midsideOnChordTolerance_mm))');
own=PM.annulusOf(:);if ~isempty(o.OwnerFlip),own(o.OwnerFlip(:,1))=o.OwnerFlip(:,2);end
M=size(D.T6,1);lab=zeros(M,numel(lp.cases));
for k=1:numel(lp.cases),a=g2_m4b_ring_activation(own,reshape(lp.cases(k).mask,1,3));lab(:,k)=a.phaseForAssembly(:);end
if ~isempty(o.LabelFlip),lab(o.LabelFlip,:)=2;end
blk=(1:2916)';r6=vecnorm(D.X6-tip,2,2);rE=min(reshape(r6(D.T6(:)),M,6),[],2);qo=pol.qAnnuli_mm(:,2);qs=find(rE<max(qo));
c=struct();
c.P0_copy3p3=A33.pass;
c.P1_blockMatrix=all(own(blk)==0)&&all(all(lab(blk,:)==1));
c.P2_qSupportMatrix=~isempty(qs)&&all(own(qs)==0)&&all(all(lab(qs,:)==1));
rp=cell(1,3);dP=zeros(1,3);inP=false(1,3);
for h=1:3
 v=find(abs(vecnorm(D.X6-cen(h,:),2,2)-Rr)<=1e-9);[~,s]=sort(atan2(D.X6(v,2)-cen(h,2),D.X6(v,1)-cen(h,1)));rp{h}=D.X6(v(s),:);
 dP(h)=ptPoly(tip,rp{h});inP(h)=inpolygon(tip(1),tip(2),rp{h}(:,1),rp{h}(:,2));
end
K.ringPolygonDistance_mm=dP;K.collarMargin_mm=dP-3.3;K.qMargin_mm=dP-max(qo);
c.P3_ringClearance=~any(inP)&&all(dP-3.3>=1)&&all(dP-max(qo)>=1);
els=unique([blk;qs]);nodes=unique(D.T6(els,:));inAny=false;
for h=1:3,inAny=inAny||any(inpolygon(D.X6(nodes,1),D.X6(nodes,2),rp{h}(:,1),rp{h}(:,2)));end
K.maxNodeRadiusBlockAndQ_mm=max(r6(nodes));
c.P4_wholeElements=K.maxNodeRadiusBlockAndQ_mm<=3.3+1e-9&&~inAny;
chords=arrayfun(@(q)size(q.chords,1),PM.interfaces);c.P5_ownerMap=PM.pass&&isequal(chords(:).',[76 76 76]);
G=g2_lp2a3_guard(tip,[0 0 0],pol);c.P6_singleRing=nnz(G.gap_mm<pol.ringProximityGuard.minGap_mm)<=1;K.guardGap_mm=G.gap_mm;
if ~fixture
 geomA=struct('centres',cen,'ringPolygons',{rp},'holePolygons',{arrayfun(@(h)hp(D.X6,cen(h,:),pol.geometry.holeR_mm),1:3,'UniformOutput',false)});
 Ra=g2_lp0_clearance(P(1:end-1,:),tip,geomA,pol);K.clearanceReasons=Ra.reasons;c.P7_physical=all(strcmp(Ra.reasons,'HOLD_TIP_GUIDE'));
end
K.checks=c;K.copy3p3=summ(A33);K.qSupportElements=numel(qs);K.ownerCounts=arrayfun(@(i)nnz(own==i),0:3);
K.pass=all(cell2mat(struct2cell(c)));
end

function ok=eqA(A,B)
ok=isequal(A.pass,B.pass)&&isequal(A.map,B.map)&&isequal(A.legacyVerifier,B.legacyVerifier)&&isequal(A.legacyNegatives,B.legacyNegatives)&& ...
 isequal(casesOf(A),casesOf(B));
end
function s=casesOf(A)
s=struct();if ~isfield(A,'cases'),return,end
f=fieldnames(A.cases);for i=1:numel(f),s.(f{i})=struct('pass',A.cases.(f{i}).pass,'failed',{A.cases.(f{i}).failed});end
end
function s=summ(A)
s=struct('pass',A.pass,'map',A.map,'legacyVerifier',A.legacyVerifier,'legacyNegatives',A.legacyNegatives,'cases',casesOf(A));
end
function d=ptPoly(p,Q)
d=inf;n=size(Q,1);for k=1:n,a=Q(k,:);b=Q(mod(k,n)+1,:);v=b-a;l=max(0,min(1,((p-a)*v.')/(v*v.')));d=min(d,norm(p-(a+l*v)));end
end
function Q=hp(X,c,R)
v=find(abs(vecnorm(X-c,2,2)-R)<=1e-9);[~,s]=sort(atan2(X(v,2)-c(2),X(v,1)-c(1)));Q=X(v(s),:);
end
