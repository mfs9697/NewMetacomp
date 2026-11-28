function Tq=g2_lp2b1s11_target(C)
%G2_LP2B1S11_TARGET  Read-only qualification of the sole authoritative parent (accepted soft1 S10 of G2-LP2B1-S10-001) and of
% the fixed soft1 S11 target geometry (zero FEM, no mesh, no write). Every check is named in Tq.checks; Tq.pass = all.
%  Tq = g2_lp2b1s11_target(C)     C: struct with fields repo, policy (G2_LP2B1S11 preregistration or policy), a3 (g2_lp2a3_context)
%  parentRecords   accepted S10 STATE/PHASE/SOLUTION/TERMINAL through their manifests, ADMIT/RECEIPT of the S10 ledger, MESH and the
%                  S10 campaign summary: file SHA-256 = pins
%  parentIdentity  S10, soft1, mask 100, ratio 0.5, ACCEPTED, 0.40 mm, S10 schema and campaign, parent = ORIGINAL LP2-A3 soft1 S9
%  parentLinks     STATE -> MESH/PHASE/SOLUTION, PHASE/SOLUTION -> MESH; signed KI, KII, J, compliance of STATE == SOLUTION bitwise; all
%                  16 gates; kink gates; TERMINAL -> STATE; ADMIT key soft1_S10 under the S10 receipt with the S10 token
%  mtsIndependent  signed MTS root of S10 recomputed independently (rationalized closed form) equals g2_mts_direction (<= 4 eps rad) and
%                  the recorded STATE value bitwise; admissible root (status OK, stationarity <= 1e-12)
%  forecast        g2_lp2_forecast(S10, LP2-A3 policy): S11, s = 69.4 mm, polyline == S10 TERMINAL candidate polyline bitwise, tip ==
%                  pinned (116.16893588019792, 66.71972087185763) bitwise; independent 4-mm recurrence within 1e-12 mm
%  terminal        S10 TERMINAL: SINGLE_STATE_LIMIT_REACHED, last accepted 10, information-only candidate classified MATRIX_ADVANCE
%  nominalClearance g2_lp0_clearance on the S10 clearance geometry + g2_lp2a3_classify (1 mm guide-to-every-ring guard): MATRIX_ADVANCE;
%                  guide gaps == pinned bitwise; nominal ring-1 distance and actual archived polygon distance == pinned bitwise
INT='G2LP2B1S11:HOLD_TARGET';repo=C.repo;fp=@(p)fullfile(repo,strrep(p,'/',filesep));pol=C.policy;a3=C.a3.policy;p=pol.parent;tg=pol.target;
c=struct();info=struct();
pinOK=@(x)isfile(fp(x.path))&&strcmpi(g2_sha256_file(fp(x.path)),x.sha256);
recOK=@(r)pinOK(r.record)&&pinOK(r.manifest);
c.parentRecords=recOK(p.STATE)&&recOK(p.PHASE)&&recOK(p.SOLUTION)&&recOK(p.TERMINAL)&&recOK(p.ADMIT)&&recOK(p.RECEIPT)&&pinOK(p.MESH)&&pinOK(p.summary);
St=[];So=[];sth='';F=[];P=[];
if c.parentRecords
 [St,sth,o1]=g2_trajectory_record('read',fp(p.STATE.record.path));[So,sos,o2]=g2_trajectory_record('read',fp(p.SOLUTION.record.path));
 [Ph,phs,o3]=g2_trajectory_record('read',fp(p.PHASE.record.path));[Tm,~,o4]=g2_trajectory_record('read',fp(p.TERMINAL.record.path));
 [Ad,~,o5]=g2_trajectory_record('read',fp(p.ADMIT.record.path));[Rc,~,o6]=g2_trajectory_record('read',fp(p.RECEIPT.record.path));
 mh=lower(g2_sha256_file(fp(p.MESH.path)));Sm=jsondecode(fileread(fp(p.summary.path)));
 c.parentRecords=o1&&o2&&o3&&o4&&o5&&o6&&strcmpi(sth,p.STATE.record.sha256);
 c.parentIdentity=St.stateIndex==10&&strcmp(St.caseId,'soft1')&&isequal(reshape(St.mask,1,3),[1 0 0])&&St.ratio==0.5&&strcmp(St.numericalStatus,'ACCEPTED')&& ...
  St.seedSpacing_mm==0.40&&strcmp(St.schema,'NewMetacomp.G2.LP2B1S10.State.v1')&&strcmp(St.campaignId,'G2-LP2B1-S10-001')&&strcmp(St.token,p.s10Token)&& ...
  strcmpi(St.parentSHA256,p.originalS9StateSHA256)&&strcmp(St.parentSchema,'NewMetacomp.G2.LP2A3.State.v1')&&strcmp(Sm.outcome,'STATE_ACCEPTED')&& ...
  Sm.admissions==1&&Sm.solveCalls==1&&strcmp(Sm.verification.outcome,'VERIFIED_ACCEPTED');
 K=So.K;g=struct2cell(K.criteria);
 c.parentLinks=strcmpi(St.meshSHA256,mh)&&strcmpi(St.phaseSHA256,phs)&&strcmpi(St.solutionSHA256,sos)&&strcmpi(Ph.meshSHA256,mh)&&strcmpi(So.meshSHA256,mh)&& ...
  strcmpi(So.phaseSHA256,phs)&&isequal(St.KI,K.KI)&&isequal(St.KII,K.KII)&&isequal(St.J,K.J)&&isequal(St.compliance_mm_per_N,K.compliance_mm_per_N)&& ...
  K.pass&&numel(g)==16&&all(cellfun(@(x)isequal(x,true),g))&&K.KI>0&&St.kinkGatesPass==true&&strcmpi(Tm.stateSHA256,sth)&&strcmpi(Tm.parentSHA256,sth)&& ...
  strcmp(Ad.stateKey,'soft1_S10')&&strcmp(Ad.campaignId,'G2-LP2B1-S10-001')&&strcmp(Rc.campaignId,'G2-LP2B1-S10-001')&&strcmp(Rc.token,p.s10Token)&&strcmp(Ad.token,p.s10Token);
 M=g2_mts_direction(St.KI,St.KII);thI=2*atan(-2*St.KII/(St.KI+sqrt(St.KI^2+8*St.KII^2)));
 c.mtsIndependent=strcmp(M.status,'OK')&&M.admissibleForStep&&M.stationarityResidual_rel<=pol.tolerances.mtsStationarity_rel&& ...
  abs(thI-M.theta_rad)<=4*eps(abs(M.theta_rad))&&isequal(M.theta_deg,St.MTS_deg)&&isequal(St.MTS_deg,tg.parentMTS_deg);
 info.mts=struct('theta_deg',M.theta_deg,'thetaIndependent_deg',thI*180/pi,'diff_rad',thI-M.theta_rad,'stationarity',M.stationarityResidual_rel,'stateMTS_deg',St.MTS_deg);
 F=g2_lp2_forecast(St,a3);P=F.polyline_mm;t=St.tangent;n=[-t(2),t(1)];tipI=St.tip_mm+4*(cos(thI)*t+sin(thI)*n);
 c.forecast=F.stateIndex==11&&abs(F.arc_mm-tg.arc_mm)<=1e-9&&isequal(P(end,:),reshape(tg.expectedTip_mm,1,2))&&isequal(P(1:end-1,:),St.polyline_mm)&& ...
  isequal(P,Tm.candidate.polyline_mm)&&norm(tipI-P(end,:))<=1e-12&&isequal(size(P),[13 2])&&isequal(St.heading_deg,tg.parentHeading_deg);
 info.forecast=struct('tip_mm',P(end,:),'tangent',F.tangent,'heading_deg',F.heading_deg,'arc_mm',F.arc_mm,'parentMTS_deg',F.parentMTS_deg, ...
  'independentTipDiff_mm',norm(tipI-P(end,:)),'stepLength_mm',norm(P(end,:)-P(end-1,:)));
 c.terminal=strcmp(Tm.classification,'SINGLE_STATE_LIMIT_REACHED')&&Tm.lastAcceptedState==10&&Tm.candidateIsInformationOnly==true&& ...
  strcmp(Tm.candidate.classification,'MATRIX_ADVANCE')&&Tm.candidate.clearancePass==true&&~Tm.interfaceEncounter&&~Tm.physicalArrest;
 Rn=g2_lp0_clearance(P(1:end-1,:),P(end,:),St.clearanceGeometry,a3);Tn=g2_lp2a3_classify(Rn,[1 0 0],a3,P(end,:));gp=Tn.ringProximity.gap_mm;
 d1=norm(pol.geometry.centres_mm(1,:)-P(end,:))-pol.geometry.ringR_mm;
 c.nominalClearance=Rn.pass&&strcmp(Tn.classification,'MATRIX_ADVANCE')&&Tn.ringProximity.pass&&min(gp)>=1&&isequal(gp(:).',reshape(tg.guideRingGap_mm,1,3))&& ...
  isequal(gp(:).',reshape(Tm.candidate.guideRingGap_mm,1,3))&&isequal(d1,tg.nominalRing1Distance_mm)&& ...
  isequal(Tm.candidate.clearance.tipToRingPolygon_mm(1),tg.actualArchivedRing1PolygonDistance_mm)&&isequal(Rn.metrics.tipToRingPolygon_mm(1),tg.actualArchivedRing1PolygonDistance_mm);
 info.nominal=struct('classification',Tn.classification,'guideRingGap_mm',gp,'nominalRing1Distance_mm',d1,'clearance',Rn.metrics, ...
  'tipToRingCircle_mm',vecnorm(pol.geometry.centres_mm-P(end,:),2,2).'-pol.geometry.ringR_mm);
else
 for f={'parentIdentity','parentLinks','mtsIndependent','forecast','terminal','nominalClearance'},c.(f{1})=false;end
end
v=cellfun(@(x)isequal(x,true),struct2cell(c));f=fieldnames(c);
Tq=struct('pass',all(v),'checks',c,'failed',{f(~v).'},'info',info,'parent',St,'parentSHA256',lower(sth),'solution',So,'forecast',F, ...
 'nominalGeometry',[],'identifier',INT);
if ~isempty(St),Tq.nominalGeometry=St.clearanceGeometry;end
end
