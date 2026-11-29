function R=g2_lp2b2v2c_pilot(caseId,C,pr,outRoot)
%G2_LP2B2V2C_PILOT  LP2-B2.1 v2c copy of g2_lp2b2v2b_pilot (derived by lp2b2v2c_derive_sources_r3b.py): the exterior options carry the
% ACTUAL parent ring polygons (parent STATE) and Hedge_ring (pr.v2c.ringHedge_mm), the join is g2_lp2b2v2c_join, the checks are
% g2_lp2b2v2c_checks (the unchanged 64 + I1-I5) and the attempt passes only if all 64 AND I1-I5 pass. PROSPECTIVE: requires a v2c pilot
% readiness, an independent review and an explicit investigator release (separate from the non-S12 experiment).
%G2_LP2B2V2B_PILOT  LP2-B2.1-WP2-R1 (v2b) entry point, derived from the unchanged g2_lp2b2v2_pilot by lp2b2v2b_derive_sources.py.
% ONLY change: the verified vendor-path initialization g2_lp2b2v2b_init(C) at entry (before any folder, CAD or mesh; HOLD_INIT on failure)
% and the initialization record in the attempt record. PROSPECTIVE: requires independent review and an explicit investigator release.
%G2_LP2B2V2_PILOT  LP2-B2.1 v2 copy of g2_lp2b2_pilot (derived): design g2_lp2b2v2_design, join g2_lp2b2v2_join, checks
% g2_lp2b2v2_checks. PROSPECTIVE: requires a separate independent review and an explicit investigator release; not executed in A1.
%G2_LP2B2_PILOT  ONE geometry-only pilot mesh of LP2-B2.1 for one frozen S12 candidate (zero FEM; not an admission; no STATE).
%  R = g2_lp2b2_pilot(caseId, C, pr, outRoot)
% caseId   'H' | 'stiff13' | 'soft2' | 'soft1'; the preregistered order is enforced: the previous candidate must have a PASSING attempt,
%          no later candidate may exist; outRoot/caseId must not exist (one generation per candidate; no retry, no repair)
% C        g2_lp2b1s11_context('Preflight',false) (source lock)      pr  LP2-B2.1 preregistration (its SHA-256 is checked by the caller)
% Steps: frozen record and raw polyline (SHA = prereg pins) -> the polyline re-derived with the unchanged g2_lp2_forecast (caps + 1)
% bitwise -> g2_lp2b2_design equal to the preregistered design record (family, gates, envelope numbers) -> HOLD_DESIGN before any CAD
% if a design gate fails -> ONE g2_lp2b2_join with the frozen controls -> g2_lp2b2_checks -> ATTEMPT.json, ATTEMPT_ARRAYS.mat (14 arrays
% as the S11 harness), ATTEMPT_CAD.mat (decomposed geometry dl, seeds, crossing seeds, face IDs). Timing and memory are recorded.
Ini=g2_lp2b2v2b_init(C);bad=fieldnames(Ini.checks);bad=bad(~cell2mat(struct2cell(Ini.checks)));
assert(Ini.pass,'G2LP2B2:HOLD_INIT','Vendor initialization failed: %s',strjoin(bad,', '));
ord=cellstr(pr.pilot.order);i=find(strcmp(ord,caseId));assert(isscalar(i),'G2LP2B2:HOLD_INPUT','Unknown case %s.',caseId);
od=fullfile(outRoot,caseId);assert(~isfolder(od),'G2LP2B2:HOLD_ONE_ATTEMPT','Pilot %s already exists (no second generation).',caseId);
for j=i+1:numel(ord),assert(~isfolder(fullfile(outRoot,ord{j})),'G2LP2B2:HOLD_ORDER','Later candidate %s exists.',ord{j});end
if i>1
 pf=fullfile(outRoot,ord{i-1},'ATTEMPT.json');assert(isfile(pf),'G2LP2B2:HOLD_ORDER','Previous candidate %s has no attempt.',ord{i-1});
 pp=jsondecode(fileread(pf));assert(isequal(pp.pass,true),'G2LP2B2:HOLD_STOPPED','Previous candidate %s failed: global stop.',ord{i-1});
end
pol=C.a3.policy;fz=pr.wp0.freeze;fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));
assert(strcmpi(g2_sha256_file(fp(fz.record.path)),fz.record.sha256),'G2LP2B2:HOLD_SOURCE','Frozen record changed.');
F=jsondecode(fileread(fp(fz.record.path)));cs=F.cases.(caseId);mask=reshape(cs.mask,1,3);
rawp=fp(fz.polylines.(caseId).path);assert(strcmpi(g2_sha256_file(rawp),fz.polylines.(caseId).sha256),'G2LP2B2:HOLD_SOURCE','Frozen polyline changed.');
fid=fopen(rawp,'r','l');x=fread(fid,inf,'float64');fclose(fid);P=reshape(x,[],2);
[St,sh]=g2_trajectory_record('read',fp(cs.stateFile));assert(strcmpi(sh,cs.stateSHA256),'G2LP2B2:HOLD_SOURCE','Parent STATE changed.');
p12=pol;p12.caps.maxStateIndex=pol.caps.maxStateIndex+1;p12.caps.maxArcLength_mm=pol.caps.maxArcLength_mm+pol.caps.increment_mm;
Fc=g2_lp2_forecast(St,p12);assert(isequal(Fc.polyline_mm,P),'G2LP2B2:HOLD_SOURCE','Re-derived S12 polyline differs from the frozen one.');
t=(P(end,:)-P(end-1,:))/norm(P(end,:)-P(end-1,:));k=12;
cs.ring1Parent=St.clearanceGeometry.ringPolygons{1};
prm=pr.wp1.parameters;Dz=g2_lp2b2v2_design(P,mask,pol,prm,St.clearanceGeometry.ringPolygons);
dr=pr.wp1.designRecords.(caseId);
same=strcmp(Dz.family,dr.family)&&isequal(Dz.pass,dr.pass)&&abs(Dz.info.envelopeArea_mm2-dr.envelopeArea_mm2)<=1e-9&& ...
 abs(Dz.info.minJoinDistance_mm-dr.minJoinDistance_mm)<=1e-9&&isequal(sort(fieldnames(Dz.gates)),sort(cellstr(dr.gateNames)));
R=struct('schema','NewMetacomp.G2.LP2B2_1.PilotAttempt.v2c','initialization',Ini,'caseId',caseId,'order',i,'stateIndex',k,'mask',mask,'physicalSolves',0, ...
 'polyline_mm',P,'tangent',t,'designEqualsPreregistration',same,'design',struct('family',Dz.family,'pass',Dz.pass,'gates',Dz.gates, ...
 'failedGates',{Dz.failedGates},'info',Dz.info,'predictions',Dz.predictions),'stage','','message','','pass',false,'startedUTC',utc());
mkdir(od);
if ~(same&&Dz.pass)
 R.stage='HOLD_DESIGN';R.message=strjoin([Dz.failedGates,{sprintf('designEqualsPreregistration=%d',same)}],', ');R.endedUTC=utc();wj(od,R);
 fprintf('G2_LP2B2_PILOT %s HOLD_DESIGN %s\n',caseId,R.message);return
end
E=Dz.envelope;op=pr.pilot.controls;
xo={'BottomVertices_mm',op.BottomVertices_mm(:).','TopVertices_mm',op.TopVertices_mm,'TipGuideHface_mm',op.TipGuideHface_mm, ...
 'SeedSpacing_mm',op.SeedSpacing_mm,'Envelope',E,'EnvelopeHface_mm',op.EnvelopeHface_mm,'MaxArcSpan_rad',op.MaxArcSpan_rad, ...
 'Hmin_mm',op.Hmin_mm,'Hmax_mm',op.Hmax_mm,'Hgrad',op.Hgrad,'Hedge_mm',op.Hedge_mm,'GuideHface_mm',op.GuideHface_mm,'RingParents',St.clearanceGeometry.ringPolygons,'RingHedge_mm',pr.v2c.ringHedge_mm};
[~,m0]=memory;R.memoryBefore_GiB=m0.PhysicalMemory.Available/2^30;tm=tic;
[~,D]=evalc('g2_lp2b2v2c_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',xo,''MaxT3Elements'',op.MaxT3Elements)');
R.joinSeconds=toc(tm);[~,m1]=memory;R.memoryAfter_GiB=m1.PhysicalMemory.Available/2^30;R.geometryBuilds=1;
R.stage=D.stage;R.message=D.message;fg=D.failedGates;if isempty(fg),fg={};end;R.failedGates=fg(:).';
if isfield(D,'exterior'),ex=D.exterior;R.exterior=pickf(ex,{'stage','message','summary','cad','admissibility'});
 seeds=pickf(ex,{'upperSeed','lowerSeed','seedStations','seedStationsUL','seedForced','seedSegment','seedXi','dl'}); %#ok<NASGU>
 save(fullfile(od,'ATTEMPT_CAD.mat'),'-struct','seeds','-v7.3');R.cadFileSHA256=lower(g2_sha256_file(fullfile(od,'ATTEMPT_CAD.mat')));
end
if ~isfield(D,'X3')
 R.endedUTC=utc();wj(od,R);fprintf('G2_LP2B2_PILOT %s %s %s\n',caseId,R.stage,R.message);return
end
R.joinPass=D.pass;R.T3=size(D.T3,1);R.T6nodes=size(D.X6,1);
R.summary=pickf(D.summary,{'T3elements','T3nodes','T6nodes','minAngle_deg','minAngleAt_mm','maxNeighborRatio','maxRatioAt_mm', ...
 'crackBankEdgesPerSide','bankT6NodesPerSide','qActiveT6','tip_mm','tangent','kinkNodeIDs'});
Ref=load(fp(pr.pilot.reference.path));
[ck,Rc,Ki]=g2_lp2b2v2c_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,St.clearanceGeometry.ringPolygons);R.interface=Ki;
for f=fieldnames(Rc).',R.(f{1})=Rc.(f{1});end
R.checks=ck;v=cellfun(@(x)isequal(x,true),struct2cell(ck));fn=fieldnames(ck);R.checksPassed=nnz(v);R.checksTotal=numel(v);R.failedChecks=fn(~v).';
R.checkNamesEqualPreregistration=isequal(sort(fn),sort(cellstr(pr.pilot.checkNames)));
R.pass=D.pass&&all(v)&&R.checkNamesEqualPreregistration&&Ki.pass;
[R.canonicalSHA256,R.metadataSHA256]=g2_lp2b1eq_canon(D);R.endedUTC=utc();
X3=D.X3;T3=D.T3;X6=D.X6;T6=D.T6;upperBankT6=D.upperBankT6;lowerBankT6=D.lowerBankT6;nodalQ=D.nodalQ;qActiveT6Rows=D.qActiveT6Rows; %#ok<NASGU>
elementRows=D.elementRows;crackPolyline=D.crackPolyline;summary=D.summary;gates=D.gates;extraVertexXY=D.extraVertexXY;physicalTipNode=D.physicalTipNode; %#ok<NASGU>
save(fullfile(od,'ATTEMPT_ARRAYS.mat'),'X3','T3','X6','T6','upperBankT6','lowerBankT6','nodalQ','qActiveT6Rows','elementRows','crackPolyline','summary','gates','extraVertexXY','physicalTipNode','-v7.3');
R.arraysFileSHA256=lower(g2_sha256_file(fullfile(od,'ATTEMPT_ARRAYS.mat')));
wj(od,R);
fprintf('G2_LP2B2_PILOT %s stage=%s T3=%d minAng=%.6f ratio=%.6f checks=%d/%d pass=%d (%.1f s)\n',caseId,R.stage,R.T3, ...
 R.independent.minAngle_deg,R.independent.maxNeighborRatio,R.checksPassed,R.checksTotal,R.pass,R.joinSeconds);
if ~isempty(R.failedChecks),fprintf('G2_LP2B2_PILOT %s failed: %s\n',caseId,strjoin(R.failedChecks,', '));end
end

function s=pickf(S,f)
s=struct();for k=1:numel(f),if isfield(S,f{k}),s.(f{k})=S.(f{k});end,end
end
function wj(od,R)
fid=fopen(fullfile(od,'ATTEMPT.json'),'w');fwrite(fid,jsonencode(R,'PrettyPrint',true),'char');fclose(fid);
end
function s=utc()
s=char(datetime('now','TimeZone','UTC','Format','yyyy-MM-dd''T''HH:mm:ss.SSS''Z'''));
end
