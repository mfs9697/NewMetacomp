function R=g2_lp2b2w3a_pilot(armKind,caseId,C,wr,rsha,rel,relsha,gate,gsha,outRoot,preflightOnly)
%G2_LP2B2W3A_PILOT  W3A amendment (review 6128611424) of g2_lp2b2w3_pilot: identical CAD / mesh construction, checks and exports, with the
% launch-path corrections (called ONLY through g2_lp2b2w3a_launch):
%  - gate      the case-specific Python launch gate (lp2b2w3a_gates.py launch) is REQUIRED: schema, pass, arm kind, case, head = actual clean
%              execution head, readiness / release / contract SHA-256, preceding cases = the exact order prefix, and EVERY preceding record it
%              lists re-hashed here (stale gate or changed record -> HOLD_GATE); each preceding independent verdict is W3A_<KIND>_PASS
%  - release   W3A release schema: kind = arm kind (separate CAD-only / MESH-only records), reviewedHead = actual head, readiness and contract
%              SHA-256, exact authorized order, budget 5 / 9, review URL + reviewed commit, authorization URL + text SHA-256 of the file, full
%              protection digest; MESH: the CAD acceptance file = release pin, W3A_CAD_ALL_PASS, same readiness / contract / CAD release
%  - attempts  preflight (preflightOnly true): own and later arm AND driver folders absent; full run: own driver folder exists and holds exactly
%              ATTEMPT_STARTED.json bound to this gate; started mesh attempts (arm or driver folders) are counted conservatively
%  - records   the MESH record keeps the full decomposed geometry exterior.dl and exports dl.f64 (CAD exports dl.f64 as before)
%G2_LP2B2W3_PILOT  LP2-B2.1-WP3 PROSPECTIVE entry point of ONE arm of the four-candidate S12 geometry qualification. NOT RUN in WP3-PREP.
% Requires a separate independent review AND an explicit investigator release record (budget extension 5 -> 9). Zero FEM, no STATE, no GO.
%  R = g2_lp2b2w3_pilot(armKind, caseId, C, wr, rsha, rel, relsha, outRoot)
% armKind  'CAD'  : v2d CAD only (rings 76 + holes 152 at the parent vertices, asymmetric envelope), 0 generateMesh
%          'MESH' : v2d join (1 generateMesh), the 64 checks (ALL applicable on S12: no informative exceptions), I1-I5, H1-H5, raw export
% caseId   'H' | 'stiff13' | 'soft2' | 'soft1'
% C        g2_lp2b1s11_context('Preflight',false)
% wr,rsha  the W3 readiness record and its SHA-256 (checked by the driver)
% rel,relsha the investigator release record (struct, [] when absent) and its SHA-256 (checked by the driver against the pinned value)
% outRoot  outputs/g2_lp2b2_1_w3/campaign (arms in outRoot/cad/<case>, outRoot/mesh/<case>)
% GATES, all BEFORE any initialization, folder, CAD or mesh (each an error, HOLD_*):
%  release  rel is the W3 release schema, released, for THIS readiness SHA, budget consumed 5 / cap 9, the arm kind authorized, review and
%           authorization links present; MESH additionally: the CAD acceptance record outRoot/cad/CAD_ACCEPTANCE.json exists, its SHA-256 equals
%           the release pin and its verdict is W3_CAD_ALL_PASS for all four cases
%  order    fixed order H, stiff13, soft2, soft1 within each arm kind; own folder absent (one attempt, no retry); no later case folder; the
%           previous case of the same kind has a PASSING record (global stop on first failure); MESH: 5 + existing meshes + 1 <= cap
%  sources  frozen record and polyline pins; parent STATE = the W3 pin; S12 polyline re-derived with the unchanged g2_lp2_forecast bitwise;
%           design equal to the W3 design record and passing; envelope tip = S12 tip
assert(ismember(armKind,{'CAD','MESH'}),'G2LP2B2W3:HOLD_INPUT','Unknown arm kind %s.',armKind);
ord=cellstr(wr.campaign.order);i=find(strcmp(ord,caseId));assert(isscalar(i),'G2LP2B2W3:HOLD_INPUT','Unknown case %s.',caseId);
[hd,cl]=gitHead(C.repo);
releaseGate(armKind,wr,rsha,rel,relsha,outRoot,hd,cl,C.repo);
gateCheck(armKind,caseId,i,ord,wr,rsha,relsha,gate,gsha,hd,C.repo);
kd=fullfile(outRoot,lower(armKind));od=fullfile(kd,caseId);dd=fullfile(kd,[caseId '_driver']);
assert(~isfolder(od),'G2LP2B2W3:HOLD_ONE_ATTEMPT','%s arm %s already exists (no second attempt).',armKind,caseId);
if preflightOnly
 assert(~isfolder(dd),'G2LP2B2W3:HOLD_ONE_ATTEMPT','%s attempt %s already started (driver folder exists).',armKind,caseId);
else
 af=fullfile(dd,'ATTEMPT_STARTED.json');x=dir(dd);x=x(~ismember({x.name},{'.','..'}));
 assert(isfolder(dd)&&numel(x)==1&&isfile(af),'G2LP2B2W3:HOLD_ATTEMPT','Attempt folder missing or not exactly ATTEMPT_STARTED.json.');
 S0=jsondecode(fileread(af));assert(strcmpi(S0.gateSHA256,gsha)&&strcmpi(S0.releaseSHA256,relsha)&&strcmpi(S0.readinessSHA256,rsha),'G2LP2B2W3:HOLD_ATTEMPT','Attempt not bound to this gate.');
end
for j=i+1:numel(ord),assert(~isfolder(fullfile(kd,ord{j}))&&~isfolder(fullfile(kd,[ord{j} '_driver'])),'G2LP2B2W3:HOLD_ORDER','Later case %s exists.',ord{j});end
for j=1:i-1
 assert(isfolder(fullfile(kd,ord{j}))&&isfolder(fullfile(kd,[ord{j} '_driver'])),'G2LP2B2W3:HOLD_ORDER','Previous case %s has no complete attempt.',ord{j});
 vf=fullfile(outRoot,'verdicts',sprintf('%s_%s.json',armKind,ord{j}));assert(isfile(vf),'G2LP2B2W3:HOLD_ORDER','Previous case %s has no independent verdict.',ord{j});
 V=jsondecode(fileread(vf));assert(isfield(V,'verdict')&&strcmp(V.verdict,['W3A_' armKind '_PASS']),'G2LP2B2W3:HOLD_STOPPED','Previous case %s independent verdict is not PASS: global stop.',ord{j});
end
if strcmp(armKind,'MESH')
 n=0;for j=1:numel(ord),n=n+(isfolder(fullfile(kd,ord{j}))||isfolder(fullfile(kd,[ord{j} '_driver'])));end
 if ~preflightOnly,n=n-1;end   % the own driver folder of the full run is this attempt
 assert(n==i-1&&rel.meshBudget.consumedBefore+n+1<=rel.meshBudget.cap,'G2LP2B2W3:HOLD_BUDGET','Mesh budget exhausted or attempts inconsistent.');
end
Ini=g2_lp2b2v2b_init(C);assert(Ini.pass,'G2LP2B2W3:HOLD_INIT','Vendor initialization failed.');
pol=C.a3.policy;fz=wr.wp0.freeze;fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));cen=pol.geometry.centres_mm;
assert(strcmpi(g2_sha256_file(fp(fz.record.path)),fz.record.sha256),'G2LP2B2W3:HOLD_SOURCE','Frozen record changed.');
F=jsondecode(fileread(fp(fz.record.path)));cs=F.cases.(caseId);mask=reshape(cs.mask,1,3);
rawp=fp(fz.polylines.(caseId).path);assert(strcmpi(g2_sha256_file(rawp),fz.polylines.(caseId).sha256),'G2LP2B2W3:HOLD_SOURCE','Frozen polyline changed.');
fid=fopen(rawp,'r','l');x=fread(fid,inf,'float64');fclose(fid);P=reshape(x,[],2);
[St,sh]=g2_trajectory_record('read',fp(cs.stateFile));assert(strcmpi(sh,wr.campaign.parentPins.(caseId).state),'G2LP2B2W3:HOLD_SOURCE','Parent STATE differs from the W3 pin.');
p12=pol;p12.caps.maxStateIndex=pol.caps.maxStateIndex+1;p12.caps.maxArcLength_mm=pol.caps.maxArcLength_mm+pol.caps.increment_mm;
Fc=g2_lp2_forecast(St,p12);assert(isequal(Fc.polyline_mm,P),'G2LP2B2W3:HOLD_SOURCE','Re-derived S12 polyline differs from the frozen one.');
t=(P(end,:)-P(end-1,:))/norm(P(end,:)-P(end-1,:));k=12;parents=St.clearanceGeometry.ringPolygons;holeParents=St.clearanceGeometry.holePolygons;
cs.ring1Parent=parents{1};Dz=g2_lp2b2v2_design(P,mask,pol,wr.wp1.parameters,parents);dr=wr.wp1.designRecords.(caseId);
same=strcmp(Dz.family,dr.family)&&isequal(Dz.pass,dr.pass)&&abs(Dz.info.envelopeArea_mm2-dr.envelopeArea_mm2)<=1e-9&& ...
 abs(Dz.info.minJoinDistance_mm-dr.minJoinDistance_mm)<=1e-9&&isequal(sort(fieldnames(Dz.gates)),sort(cellstr(dr.gateNames)));
assert(same&&Dz.pass,'G2LP2B2W3:HOLD_DESIGN','Design differs from the W3 record or fails: %s',strjoin(Dz.failedGates,', '));
Env=Dz.envelope;assert(isequal(Env.T,P(end,:))&&isequal(Env.c,cen(1,:)),'G2LP2B2W3:HOLD_DESIGN','Envelope tip / centre differ.');
op=wr.pilot.controls;
xd4={'BottomVertices_mm',op.BottomVertices_mm(:).','TopVertices_mm',op.TopVertices_mm,'TipGuideHface_mm',op.TipGuideHface_mm,'SeedSpacing_mm',op.SeedSpacing_mm, ...
 'Envelope',Env,'EnvelopeHface_mm',op.EnvelopeHface_mm,'MaxArcSpan_rad',op.MaxArcSpan_rad,'Hmin_mm',op.Hmin_mm,'Hmax_mm',op.Hmax_mm,'Hgrad',op.Hgrad,'Hedge_mm',op.Hedge_mm, ...
 'GuideHface_mm',op.GuideHface_mm,'RingParents',parents,'RingHedge_mm',op.RingHedge_mm,'HoleParents',holeParents,'HoleHedge_mm',op.HoleHedge_mm};
if preflightOnly
 R=struct('preflight',true,'pass',true,'stage','PREFLIGHT_PASS','armKind',armKind,'caseId',caseId,'gateSHA256',lower(gsha));return
end
mkdir(od);
R=struct('schema','NewMetacomp.G2.LP2B2_1.W3AArm.v1','armKind',armKind,'caseId',caseId,'order',i,'stateIndex',k,'mask',mask,'stateSHA256',lower(sh),'readinessSHA256',lower(rsha), ...
 'releaseSHA256',lower(relsha),'gateSHA256',lower(gsha),'head',hd,'initialization',Ini,'physicalSolves',0,'envelope',struct('tip_mm',Env.T,'centre_mm',Env.c,'r1_mm',Env.r1,'r2_mm',Env.r2,'buffers_mm',Env.b), ...
 'polyline_mm',P,'tangent',t,'designEqualsReadiness',same,'stage','','pass',false,'startedUTC',utc());
[~,m0]=memory;R.memoryBefore_GiB=m0.PhysicalMemory.Available/2^30;tm=tic;
if strcmp(armKind,'CAD')
 [~,X]=evalc('g2_lp2b2v2d_exterior_mesh(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,xd4{:},''CADOnly'',true)');
 R.seconds=toc(tm);R.v2d=strip(X);R.stage=X.stage;
 RS=getf(X,'ringSubdivision',struct('pass',false,'subArcs',0,'breakpointMismatch_mm',inf));HS=getf(X,'holeSubdivision',struct('pass',false,'subArcs',0,'breakpointMismatch_mm',inf));
 e=struct('stageReady',strcmp(X.stage,'CAD_ONLY_READY'));
 e.ringSubdivision=RS.pass&&isequal(RS.subArcs(:).',[76 76 76])&&max(RS.breakpointMismatch_mm)<=1e-12;
 e.holeSubdivision=HS.pass&&isequal(HS.subArcs(:).',[152 152 152])&&max(HS.breakpointMismatch_mm)<=1e-12;
 e.ringParentsExact=isfield(RS,'parentOrdered')&&all(arrayfun(@(h)isequal(sortrows(RS.parentOrdered{h}),sortrows(parents{h})),1:3));
 e.holeParentsExact=isfield(HS,'parentOrdered')&&all(arrayfun(@(h)isequal(sortrows(HS.parentOrdered{h}),sortrows(holeParents{h})),1:3));
 e.cadExact=isfield(X,'cad')&&X.cad.pass;
 e.fiveFaces=isfield(X,'summary')&&isfield(X.summary,'cadFaces')&&X.summary.cadFaces==5&&numel(unique([X.summary.faceIDs.rings(:);X.summary.faceIDs.envelope;X.summary.faceIDs.exterior]))==5;
 e.ringEdges76=isfield(X,'summary')&&isfield(X.summary,'hedgeEdges')&&isequal(X.summary.hedgeEdges.rings(:).',[76 76 76]);
 e.holeEdges152=isfield(X,'summary')&&isfield(X.summary,'hedgeEdges')&&isequal(X.summary.hedgeEdges.holes(:).',[152 152 152])&&isfield(X.summary,'holeEdgeIDs')&& ...
  numel(unique(cell2mat(cellfun(@(q)q(:),X.summary.holeEdgeIDs(:),'UniformOutput',false))))==456;
 e.oneEnvelopeCrossingPair=isfield(X,'summary')&&isfield(X.summary,'envelopeCrossingPairs')&&X.summary.envelopeCrossingPairs==1;
 e.seedSpacing040=isfield(X,'summary')&&isfield(X.summary,'seedSpacing_mm')&&X.summary.seedSpacing_mm==0.4;
 e.seedRecordEqualsReadiness=isfield(X,'seedRecord')&&abs(X.seedRecord.minSpacingUpper_mm-wr.campaign.seed.(caseId).minSpacingUpper_mm)<=1e-12&& ...
  abs(X.seedRecord.minSpacingLower_mm-wr.campaign.seed.(caseId).minSpacingLower_mm)<=1e-12;
 e.ringHedge175=isfield(X,'summary')&&isfield(X.summary,'ringHedge_mm')&&X.summary.ringHedge_mm==1.75;
 e.holeHedge031=isfield(X,'summary')&&isfield(X.summary,'holeHedge_mm')&&X.summary.holeHedge_mm==0.31;
 arcs=[];if isfield(HS,'parentOrdered'),for h=1:3,Qh=HS.parentOrdered{h};ch=vecnorm(Qh([2:end,1],:)-Qh,2,2);arcs=[arcs;2*6.35*asin(ch/(2*6.35))];end,end %#ok<AGROW>
 rarc=[];if isfield(RS,'parentOrdered'),for h=1:3,Qr=RS.parentOrdered{h};ch=vecnorm(Qr([2:end,1],:)-Qr,2,2);rarc=[rarc;2*19.05*asin(ch/(2*19.05))];end,end %#ok<AGROW>
 e.holeHedgeAboveLongestSubArc=~isempty(arcs)&&0.31>max(arcs);e.ringHedgeAboveLongestSubArc=~isempty(rarc)&&1.75>max(rarc);
 R.holeSubArc_mm=[min([arcs;inf]),max([arcs;-inf])];R.ringSubArc_mm=[min([rarc;inf]),max([rarc;-inf])];
 R.cadChecks=e;R.pass=all(cell2mat(struct2cell(e)));
 xd=fullfile(od,'export');mkdir(xd);IX=struct('file',{},'shape',{},'class',{});
 if isfield(X,'dl'),IX=ex64(IX,xd,'dl',X.dl);end
 for h=1:3,IX=ex64(IX,xd,sprintf('parentRing%d',h),parents{h});IX=ex64(IX,xd,sprintf('parentHole%d',h),holeParents{h});end
 IX=ex64(IX,xd,'polyline',P);wjf(fullfile(xd,'RAW_INDEX.json'),IX);
else
 [~,D]=evalc('g2_lp2b2v2d_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',xd4,''MaxT3Elements'',op.MaxT3Elements)');
 R.joinSeconds=toc(tm);R.stage=D.stage;R.message=D.message;R.joinPass=D.pass;
 if isfield(D,'exterior'),R.exterior=pickf(D.exterior,{'stage','message','summary','cad','ringSubdivision','holeSubdivision','dl'});end
 if isfield(D,'X3')
  Ref=load(fp(wr.pilot.reference.path));
  [ck,Rc,Ki,Kh]=g2_lp2b2v2d_checks(D,P,t,k,mask,cs,Ref,C,wr,Dz,parents,holeParents);
  for f=fieldnames(Rc).',R.(f{1})=Rc.(f{1});end
  fn=fieldnames(ck);v=cellfun(@(q)isequal(q,true),struct2cell(ck));
  R.checks=ck;R.checksPassed=nnz(v);R.checksTotal=numel(v);R.failedChecks=fn(~v).';R.checkNamesEqualReadiness=isequal(sort(fn),sort(cellstr(wr.pilot.checkNames)));
  R.interface=Ki;R.holes=Kh;R.holeQuadrants=quadrants(D.X6,D.T6,cen,6.35,holeParents);R.quadrants=quadrants(D.X6,D.T6,cen,19.05,parents);
  R.T3=size(D.T3,1);R.T6nodes=size(D.X6,1);[R.canonicalSHA256,R.metadataSHA256]=g2_lp2b1eq_canon(D);
  R.pass=D.pass&&all(v)&&R.checkNamesEqualReadiness&&numel(fn)==64&&Ki.pass&&Kh.pass;
  X3=D.X3;T3=D.T3;X6=D.X6;T6=D.T6;upperBankT6=D.upperBankT6;lowerBankT6=D.lowerBankT6;nodalQ=D.nodalQ;qActiveT6Rows=D.qActiveT6Rows; %#ok<NASGU>
  elementRows=D.elementRows;crackPolyline=D.crackPolyline;summary=D.summary;gates=D.gates; %#ok<NASGU>
  save(fullfile(od,'ARM_ARRAYS.mat'),'X3','T3','X6','T6','upperBankT6','lowerBankT6','nodalQ','qActiveT6Rows','elementRows','crackPolyline','summary','gates','-v7.3');
  R.arraysFileSHA256=lower(g2_sha256_file(fullfile(od,'ARM_ARRAYS.mat')));
  xd=fullfile(od,'export');mkdir(xd);IX=struct('file',{},'shape',{},'class',{});
  for f={'X3','T3','X6','T6','upperBankT6','lowerBankT6','qActiveT6Rows','crackPolyline','nodalQ'},IX=ex64(IX,xd,f{1},D.(f{1}));end
  pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
  [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
  IX=ex64(IX,xd,'owner',PM.annulusOf);IX=ex64(IX,xd,'coreLast',D.elementRows.core(end));IX=ex64(IX,xd,'seedStationsUL',D.exterior.seedStationsUL);
  nB=max(max(Ref.T3(1:2916,:)));IX=ex64(IX,xd,'refBlockX3',Ref.X3(1:nB,:));IX=ex64(IX,xd,'refBlockT3',Ref.T3(1:2916,:));IX=ex64(IX,xd,'refPolyline',Ref.crackPolyline);
  for h=1:3,IX=ex64(IX,xd,sprintf('parentRing%d',h),parents{h});end
  for h=1:3,IX=ex64(IX,xd,sprintf('parentHole%d',h),holeParents{h});end
  if isfield(D.exterior,'dl'),IX=ex64(IX,xd,'dl',D.exterior.dl);end
  wjf(fullfile(xd,'RAW_INDEX.json'),IX);wjf(fullfile(xd,'PARENT_PINS.json'),struct('state',cs.stateFile,'stateSHA256',lower(sh)));
 end
end
[~,m1]=memory;R.memoryAfter_GiB=m1.PhysicalMemory.Available/2^30;R.endedUTC=utc();
wjf(fullfile(od,'ARM.json'),R);
fprintf('G2_LP2B2W3A_PILOT %s %s stage=%s pass=%d\n',armKind,caseId,R.stage,R.pass);
end

function releaseGate(armKind,wr,rsha,rel,relsha,outRoot,hd,cl,repo)
% fail closed: any missing field or mismatch -> HOLD_RELEASE (raised before initialization, folders, CAD or mesh)
g=@(S,f)isstruct(S)&&isfield(S,f);h64=@(x)ischar(x)&&numel(x)==64&&all(ismember(lower(x),'0123456789abcdef'));
ok=isstruct(rel)&&~isempty(rel)&&g(rel,'schema')&&strcmp(rel.schema,'NewMetacomp.G2.LP2B2_1.W3ARelease.v1')&&g(rel,'released')&&isequal(rel.released,true)&& ...
 g(rel,'kind')&&strcmp(rel.kind,armKind)&&h64(relsha)&&g(rel,'readinessSHA256')&&strcmpi(rel.readinessSHA256,rsha)&&g(wr,'status')&&strcmp(wr.status,'W3A_PREPARED_NOT_RELEASED')&& ...
 g(rel,'contractSHA256')&&strcmpi(rel.contractSHA256,wr.contract.sha256)&&strcmpi(g2_sha256_file(fullfile(repo,strrep(wr.contract.path,'/',filesep))),rel.contractSHA256)&& ...
 g(rel,'reviewedHead')&&strcmp(rel.reviewedHead,hd)&&cl&&g(rel,'authorizedOrder')&&isequal(cellstr(rel.authorizedOrder)',cellstr(wr.campaign.order)')&& ...
 g(rel,'meshBudget')&&g(rel.meshBudget,'consumedBefore')&&isequal(rel.meshBudget.consumedBefore,5)&&g(rel.meshBudget,'cap')&&isequal(rel.meshBudget.cap,9)&& ...
 g(rel,'independentReview')&&g(rel.independentReview,'url')&&startsWith(rel.independentReview.url,'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-')&& ...
 g(rel.independentReview,'reviewedCommit')&&strcmp(rel.independentReview.reviewedCommit,rel.reviewedHead)&& ...
 g(rel,'investigatorAuthorization')&&g(rel.investigatorAuthorization,'url')&&startsWith(rel.investigatorAuthorization.url,'https://github.com/mfs9697/NewMetacomp/')&& ...
 g(rel.investigatorAuthorization,'textPath')&&g(rel.investigatorAuthorization,'textSHA256')&&isfile(fullfile(repo,strrep(rel.investigatorAuthorization.textPath,'/',filesep)))&& ...
 strcmpi(g2_sha256_file(fullfile(repo,strrep(rel.investigatorAuthorization.textPath,'/',filesep))),rel.investigatorAuthorization.textSHA256)&& ...
 g(rel,'protection')&&g(rel.protection,'unionManifestSHA256')&&h64(rel.protection.unionManifestSHA256);
assert(ok,'G2LP2B2W3:HOLD_RELEASE','No valid investigator release for the %s arm (WP3 is prepared, not released).',armKind);
if strcmp(armKind,'MESH')
 af=fullfile(outRoot,'cad','CAD_ACCEPTANCE.json');
 assert(g(rel,'cadAcceptanceSHA256')&&g(rel,'cadReleaseSHA256')&&isfile(af)&&strcmpi(g2_sha256_file(af),rel.cadAcceptanceSHA256),'G2LP2B2W3:HOLD_RELEASE','CAD acceptance record absent or not the released one.');
 A=jsondecode(fileread(af));
 assert(g(A,'verdict')&&strcmp(A.verdict,'W3A_CAD_ALL_PASS')&&isequal(cellstr(A.cases)',cellstr(wr.campaign.order)')&&strcmpi(A.readinessSHA256,rsha)&& ...
  strcmpi(A.contractSHA256,wr.contract.sha256)&&strcmpi(A.cadReleaseSHA256,rel.cadReleaseSHA256),'G2LP2B2W3:HOLD_RELEASE','CAD acceptance is not W3A_CAD_ALL_PASS for this readiness / contract / CAD release.');
end
end
function gateCheck(armKind,caseId,i,ord,wr,rsha,relsha,G,gsha,hd,repo)
% the hash-bound launch gate written by lp2b2w3a_gates.py launch; every preceding record it relied on is re-hashed here
g=@(S,f)isstruct(S)&&isfield(S,f);
ok=isstruct(G)&&~isempty(G)&&g(G,'schema')&&strcmp(G.schema,'NewMetacomp.G2.LP2B2_1.W3ALaunchGate.v1')&&g(G,'pass')&&isequal(G.pass,true)&& ...
 strcmp(G.armKind,armKind)&&strcmp(G.case,caseId)&&strcmp(G.head,hd)&&isequal(G.cleanClone,true)&&strcmpi(G.readinessSHA256,rsha)&&strcmpi(G.releaseSHA256,relsha)&& ...
 strcmpi(G.contractSHA256,wr.contract.sha256)&&ischar(gsha)&&numel(gsha)==64;
assert(ok,'G2LP2B2W3:HOLD_GATE','No valid launch gate for %s %s.',armKind,caseId);
pre={};if ~isempty(G.preceding),pre=cellstr(G.preceding);end   % prep3 run 1: cellstr([]) raised MATLAB:invalidConversion for the first case
assert(numel(pre)==i-1&&(i==1||all(strcmp(reshape(pre,1,[]),reshape(ord(1:i-1),1,[])))),'G2LP2B2W3:HOLD_GATE','Gate preceding cases differ from the order prefix.');
% prep3 runs 2-3: isequal({} 0x0, 1x0) is false and strcmp of differently shaped cells errors; ord is a column, pre a row -> both reshaped to rows
F=G.precedingFiles;if isempty(F),F=struct('path',{},'sha256',{});end
assert(i==1&&~strcmp(armKind,'MESH')||numel(F)>0,'G2LP2B2W3:HOLD_GATE','Gate lists no preceding record.');
for q=1:numel(F)
 p=fullfile(repo,strrep(F(q).path,'/',filesep));
 assert(isfile(p)&&strcmpi(g2_sha256_file(p),F(q).sha256),'G2LP2B2W3:HOLD_GATE','Stale gate: %s changed or missing.',F(q).path);
end
end
function [h,clean]=gitHead(repo)
[~,h]=system(['git -C "',repo,'" rev-parse HEAD']);h=strtrim(h);[~,st]=system(['git -C "',repo,'" status --porcelain --untracked-files=all']);clean=isempty(strtrim(st));
end
function Q=quadrants(X6,T6,cen,Rr,parents)
n3=max(max(T6(:,1:3)));Q=struct('ring',{},'quadrant_deg',{},'parentVertices',{},'meshVertices',{},'equal',{},'segmentsParent',{},'segmentsMesh',{});
for h=1:3
 c=cen(h,:);v=find(abs(vecnorm(X6(1:n3,:)-c,2,2)-Rr)<=1e-9);Xm=X6(v,:);Pp=parents{h};
 am=mod(atan2(Xm(:,2)-c(2),Xm(:,1)-c(1))*180/pi,360);ap=mod(atan2(Pp(:,2)-c(2),Pp(:,1)-c(1))*180/pi,360);
 for q=[0 90 180 270]
  inM=mod(am-q+1e-9,360)<=90+2e-9;inP=mod(ap-q+1e-9,360)<=90+2e-9;A=Xm(inM,:);B=Pp(inP,:);
  eq=size(A,1)==size(B,1)&&all(arrayfun(@(i)min(max(abs(A-B(i,:)),[],2))<=1e-12,1:size(B,1)))&&all(arrayfun(@(i)min(max(abs(B-A(i,:)),[],2))<=1e-12,1:size(A,1)));
  Q(end+1)=struct('ring',h,'quadrant_deg',[q q+90],'parentVertices',size(B,1),'meshVertices',size(A,1),'equal',eq,'segmentsParent',size(B,1)-1,'segmentsMesh',size(A,1)-1); %#ok<AGROW>
 end
end
end
function X=strip(X),if isfield(X,'geometryModel'),X=rmfield(X,'geometryModel');end,end
function v=getf(S,f,d),if isfield(S,f),v=S.(f);else,v=d;end,end
function s=pickf(S,f),s=struct();for i=1:numel(f),if isfield(S,f{i}),s.(f{i})=S.(f{i});end,end,end
function IX=ex64(IX,d,name,x)
fid=fopen(fullfile(d,[name '.f64']),'w','l');fwrite(fid,double(x(:)),'float64');fclose(fid);IX(end+1)=struct('file',[name '.f64'],'shape',size(x),'class',class(x));
end
function wjf(f,S),fid=fopen(f,'w');fwrite(fid,jsonencode(S,'PrettyPrint',true),'char');fclose(fid);end
function s=utc(),s=char(datetime('now','TimeZone','UTC','Format','yyyy-MM-dd''T''HH:mm:ss.SSS''Z''')); end
