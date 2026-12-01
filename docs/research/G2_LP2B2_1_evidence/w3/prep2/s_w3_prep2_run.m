% LP2-B2.1-WP3-PREP session 2: NON-MESHING controls of the prospective W3 arm function g2_lp2b2w3_pilot on the ACTUAL readiness record.
% Every control must end with the expected HOLD identifier BEFORE any folder of its own, CAD or mesh. Controls that pass the release / order
% gates use synthetic CONTROL release records and a SENTINEL readiness copy (altered frozen-record pin, parent pin or design record) so that the
% function stops at its source / design gate; the whole session runs under the profiler: decsg, geometryFromEdges, generateMesh, createpde and
% solver must all be 0. A last attribution probe records the parents of createpde in ONE pre-CAD SeedOnly exterior call (the prep1 count).
ex='<repo>';HEAD='e99fe04f7cdf3d16f190c106d4dc0b32a77a4c86';RSHA='eaaccb599674d9a84c3790f9049e185c3aaa320880a61c088445683514fc13e5';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');
for d={'lp2b1s11/campaign','lp2b2','lp2b2v2','lp2b2v2b','lp2b2v2c','lp2b2v2d','lp2b2w3'},addpath(fullfile(g2d,strrep(d{1},'/',filesep)));end
od=fullfile(ex,'outputs','g2_lp2b2_1_w3','prep2');root=fullfile(od,'ctlroot');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'W3Q:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'W3Q:Exists','Output exists.');mkdir(od);mkdir(root);
 C=g2_lp2b1s11_context('Preflight',false);
 rf=fullfile(g2d,'lp2b2w3','G2_LP2B2_1_W3_READINESS.json');assert(strcmpi(g2_sha256_file(rf),RSHA),'W3Q:Readiness','Readiness changed.');wr=jsondecode(fileread(rf));
 relV=struct('schema','NewMetacomp.G2.LP2B2_1.W3Release.v1','released',true,'readinessSHA256',lower(RSHA),'meshBudget',struct('consumedBefore',5,'cap',9), ...
  'authorizedArms',{{'CAD','MESH'}},'independentReview','https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-CONTROL', ...
  'investigatorAuthorization','https://github.com/mfs9697/NewMetacomp/issues/CONTROL','cadAcceptanceSHA256','');
 RS=repmat('c',1,64);
 wS=wr;wS.wp0.freeze.record.sha256=repmat('0',1,64);           % sentinel 1: frozen record pin altered -> HOLD_SOURCE before forecast
 wP=wr;wP.campaign.parentPins.H.state=repmat('0',1,64);         % sentinel 2: parent STATE pin altered -> HOLD_SOURCE after reading STATE
 wD=wr;wD.wp1.designRecords.H.envelopeArea_mm2=wD.wp1.designRecords.H.envelopeArea_mm2+1;  % sentinel 3: design record altered -> HOLD_DESIGN
 wT=wr;wT.status='RELEASED';
 mk=@(p)mkdir(fullfile(root,strrep(p,'/',filesep)));
 wj=@(p,S)fwritejson(fullfile(root,strrep(p,'/',filesep)),S);
 L=struct('name',{},'expected',{},'got',{},'message',{},'newFolders',{},'ok',{});
 [~,m0]=memory;profile clear;profile('on','-nohistory');t0=tic;
 function_list={ ...
  'C01_noRelease','HOLD_RELEASE','CAD','H',wr,RSHA,[],'',''; ...
  'C02_notReleased','HOLD_RELEASE','CAD','H',wr,RSHA,setf(relV,'released',false),RS,''; ...
  'C03_otherReadiness','HOLD_RELEASE','CAD','H',wr,RSHA,setf(relV,'readinessSHA256',repmat('0',1,64)),RS,''; ...
  'C04_noBudgetExtension','HOLD_RELEASE','CAD','H',wr,RSHA,setf(relV,'meshBudget',struct('consumedBefore',5,'cap',5)),RS,''; ...
  'C05_wrongConsumed','HOLD_RELEASE','CAD','H',wr,RSHA,setf(relV,'meshBudget',struct('consumedBefore',4,'cap',9)),RS,''; ...
  'C06_meshNotAuthorized','HOLD_RELEASE','MESH','H',wr,RSHA,setf(relV,'authorizedArms',{'CAD'}),RS,''; ...
  'C07_meshNoCadAcceptance','HOLD_RELEASE','MESH','H',wr,RSHA,relV,RS,''; ...
  'C08_meshCadAcceptanceNotPinned','HOLD_RELEASE','MESH','H',wr,RSHA,setf(relV,'cadAcceptanceSHA256',repmat('0',1,64)),RS,'acceptPass'; ...
  'C09_meshCadAcceptanceHold','HOLD_RELEASE','MESH','H',wr,RSHA,relV,RS,'acceptHold'; ...
  'C10_readinessStatusTampered','HOLD_RELEASE','CAD','H',wT,RSHA,relV,RS,''; ...
  'C11_reviewLinkForeign','HOLD_RELEASE','CAD','H',wr,RSHA,setf(relV,'independentReview','https://example.org/review'),RS,''; ...
  'C12_releaseShaMalformed','HOLD_RELEASE','CAD','H',wr,RSHA,relV,'abc',''; ...
  'C13_cadStiff13First','HOLD_ORDER','CAD','stiff13',wr,RSHA,relV,RS,''; ...
  'C14_cadSecondH','HOLD_ONE_ATTEMPT','CAD','H',wr,RSHA,relV,RS,'cadH'; ...
  'C15_cadLaterExists','HOLD_ORDER','CAD','H',wr,RSHA,relV,RS,'cadStiff13'; ...
  'C16_cadGlobalStop','HOLD_STOPPED','CAD','stiff13',wr,RSHA,relV,RS,'cadHfailed'; ...
  'C17_meshSecondH','HOLD_ONE_ATTEMPT','MESH','H',wr,RSHA,relV,RS,'acceptPassPinned+meshH'; ...
  'C18_cadSentinelSource','HOLD_SOURCE','CAD','H',wS,RSHA,relV,RS,''; ...
  'C19_meshSentinelSource','HOLD_SOURCE','MESH','H',wS,RSHA,relV,RS,'acceptPassPinned'; ...
  'C20_badArmKind','HOLD_INPUT','FEM','H',wr,RSHA,relV,RS,''; ...
  'C21_badCase','HOLD_INPUT','CAD','S13',wr,RSHA,relV,RS,''; ...
  'C22_cadSentinelParentPin','HOLD_SOURCE','CAD','H',wP,RSHA,relV,RS,''; ...
  'C23_cadSentinelDesignRecord','HOLD_DESIGN','CAD','H',wD,RSHA,relV,RS,''};
 for i=1:size(function_list,1)
  [nm,expd,ak,cs,w,rs,rel,relsha,setup]=function_list{i,:};
  if isfolder(root),rmdir(root,'s');end;mkdir(root);
  acc=struct('verdict','W3_CAD_ALL_PASS','cases',{{'H','stiff13','soft2','soft1'}});
  switch setup
   case 'acceptPass',mk('cad');wj('cad/CAD_ACCEPTANCE.json',acc);
   case 'acceptHold',mk('cad');acc.verdict='W3_CAD_HOLD';wj('cad/CAD_ACCEPTANCE.json',acc);rel.cadAcceptanceSHA256=lower(g2_sha256_file(fullfile(root,'cad','CAD_ACCEPTANCE.json')));
   case 'acceptPassPinned',mk('cad');wj('cad/CAD_ACCEPTANCE.json',acc);rel.cadAcceptanceSHA256=lower(g2_sha256_file(fullfile(root,'cad','CAD_ACCEPTANCE.json')));
   case 'acceptPassPinned+meshH',mk('cad');wj('cad/CAD_ACCEPTANCE.json',acc);rel.cadAcceptanceSHA256=lower(g2_sha256_file(fullfile(root,'cad','CAD_ACCEPTANCE.json')));mk('mesh/H');
   case 'cadH',mk('cad/H');
   case 'cadStiff13',mk('cad/stiff13');
   case 'cadHfailed',mk('cad/H');wj('cad/H/ARM.json',struct('pass',false));
  end
  before=dirs(root);msg='';id='';
  try
   g2_lp2b2w3_pilot(ak,cs,C,w,rs,rel,relsha,root);id='NO_ERROR';
  catch ME
   id=ME.identifier;msg=ME.message;
  end
  after=dirs(root);nf=setdiff(after,before);
  ok=strcmp(id,['G2LP2B2W3:' expd])&&isempty(nf);
  L(end+1)=struct('name',nm,'expected',['G2LP2B2W3:' expd],'got',id,'message',msg,'newFolders',{nf},'ok',ok); %#ok<AGROW>
  fprintf('CTL %-34s expected=%-30s got=%-30s newFolders=%d ok=%d\n',nm,expd,id,numel(nf),ok);
 end
 profile off;p=profile('info');fn={p.FunctionTable.FunctionName};ff={p.FunctionTable.FileName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh'};
 sv=0;for s=solver,sv=sv+cnt(['^' s{1} '$']);end
 Q=struct('controls',L,'calls',struct('generateMesh',cnt('generateMesh'),'generateMeshFileRows',nnz(~cellfun(@isempty,regexp(ff,'generateMesh','once'))),'decsg',cnt('(^|\W)decsg$'), ...
  'geometryFromEdges',cnt('geometryFromEdges'),'createpde',cnt('createpde'),'exteriorMesh',cnt('exterior_mesh$'),'join',cnt('_join$'),'solver',sv,'pilot',cnt('^g2_lp2b2w3_pilot$'), ...
  'vendorInit',cnt('^g2_lp2b2v2b_init$'),'forecast',cnt('^g2_lp2_forecast$'),'design',cnt('^g2_lp2b2v2_design$')),'wall_s',toc(t0));
 % attribution probe (separate profile): ONE pre-CAD SeedOnly exterior call on the H candidate, as in prep1
 profile clear;profile('on','-nohistory');
 F=jsondecode(fileread(fullfile(ex,strrep(wr.wp0.freeze.record.path,'/',filesep))));fid=fopen(fullfile(ex,strrep(wr.wp0.freeze.polylines.H.path,'/',filesep)),'r','l');x=fread(fid,inf,'float64');fclose(fid);Pp=reshape(x,[],2);
 St=g2_trajectory_record('read',fullfile(ex,strrep(F.cases.H.stateFile,'/',filesep)));Dz=g2_lp2b2v2_design(Pp,reshape(F.cases.H.mask,1,3),C.a3.policy,wr.wp1.parameters,St.clearanceGeometry.ringPolygons);
 tt=(Pp(end,:)-Pp(end-1,:))/norm(Pp(end,:)-Pp(end-1,:));op=wr.pilot.controls;
 [~,X4]=evalc('g2_lp2b2v2d_exterior_mesh(Pp,''ExpectedVertices'',14,''ExpectedTangent'',tt,''BottomVertices_mm'',op.BottomVertices_mm(:).'',''TopVertices_mm'',op.TopVertices_mm,''SeedSpacing_mm'',op.SeedSpacing_mm,''Hmin_mm'',op.Hmin_mm,''Hedge_mm'',op.Hedge_mm,''Envelope'',Dz.envelope,''RingParents'',St.clearanceGeometry.ringPolygons,''RingHedge_mm'',op.RingHedge_mm,''HoleParents'',St.clearanceGeometry.holePolygons,''HoleHedge_mm'',op.HoleHedge_mm,''SeedOnly'',true)');
 profile off;p2=profile('info');T2=p2.FunctionTable;fn2={T2.FunctionName};nc2=[T2.NumCalls];
 ic=find(~cellfun(@isempty,regexp(fn2,'createpde','once')));par={};for j=ic,for q=1:numel(T2(j).Parents),par{end+1}=fn2{T2(j).Parents(q).Index};end,end %#ok<AGROW>
 Q.attribution=struct('stage',X4.stage,'createpdeRows',{fn2(ic)},'createpdeCalls',sum(nc2(ic)),'createpdeParents',{unique(par)},'preflightCalls',sum(nc2(strcmp(fn2,'g2_pde_toolbox_preflight'))), ...
  'decsg',sum(nc2(~cellfun(@isempty,regexp(fn2,'(^|\W)decsg$','once')))),'geometryFromEdges',sum(nc2(~cellfun(@isempty,regexp(fn2,'geometryFromEdges','once')))), ...
  'generateMesh',sum(nc2(~cellfun(@isempty,regexp(fn2,'generateMesh','once')))));
 Q.attribution.pass=strcmp(X4.stage,'SEED_ONLY_READY')&&isequal(unique(par),{'g2_pde_toolbox_preflight'})&&Q.attribution.preflightCalls==1&&Q.attribution.decsg==0&&Q.attribution.geometryFromEdges==0&&Q.attribution.generateMesh==0;
 [~,m1]=memory;Q.memory=struct('before_GiB',m0.PhysicalMemory.Available/2^30,'after_GiB',m1.PhysicalMemory.Available/2^30);
 Q.controlsPassed=nnz([L.ok]);Q.controlsTotal=numel(L);
 Q.pass=all([L.ok])&&Q.calls.generateMesh==0&&Q.calls.generateMeshFileRows==0&&Q.calls.decsg==0&&Q.calls.geometryFromEdges==0&&Q.calls.createpde==0&&Q.calls.exteriorMesh==0&& ...
  Q.calls.join==0&&Q.calls.solver==0&&Q.attribution.pass;
 rmdir(root,'s');
 fid=fopen(fullfile(od,'W3_PREP2_CONTROLS.json'),'w');fwrite(fid,jsonencode(Q,'PrettyPrint',true),'char');fclose(fid);
 fprintf('W3Q_RESULT pass=%d controls=%d/%d generateMesh=%d decsg=%d geometryFromEdges=%d createpde=%d exterior=%d solver=%d attribution=%d parents=[%s]\n',Q.pass,Q.controlsPassed,Q.controlsTotal, ...
  Q.calls.generateMesh,Q.calls.decsg,Q.calls.geometryFromEdges,Q.calls.createpde,Q.calls.exteriorMesh,Q.calls.solver,Q.attribution.pass,strjoin(Q.attribution.createpdeParents,','));
catch ME
 fprintf(2,'W3Q_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function S=setf(S,f,v),S.(f)=v;end
function fwritejson(f,S),fid=fopen(f,'w');fwrite(fid,jsonencode(S),'char');fclose(fid);end
function D=dirs(r)
x=dir(fullfile(r,'**'));x=x([x.isdir]&~ismember({x.name},{'.','..'}));D=sort(strcat({x.folder},filesep,{x.name}));
end
