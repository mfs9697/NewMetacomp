% LP2-B2.1-WP3 amendment W3A session prep3 (review 6128611424): NON-MESHING controls of the actual launch path g2_lp2b2w3a_launch and of
% g2_lp2b2w3a_pilot on the ACTUAL readiness amendment, with the synthetic CONTROL scenarios of lp2b2w3a_prep3_setup.py (real gates).
% Each control runs on a fresh copy of its scenario root (gate re-rooted to the copy; byte-identical records, same hashes) and must end with
% the expected result and NO new folder. Positive controls stop at PREFLIGHT_PASS (preflight never builds CAD or a mesh). Whole session under
% the profiler: decsg, geometryFromEdges, generateMesh, createpde, exterior, join and solver must all be 0.
ex='<repo>';HEAD='a5370f95e2daa2061635f93e864afcefa138d84c';RSHA='9d87784336b026cc8f2a9affa014c9504559e27803faeb4c3a060615f4ef4f88';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');
for d={'lp2b1s11/campaign','lp2b2','lp2b2v2','lp2b2v2b','lp2b2v2c','lp2b2v2d','lp2b2w3'},addpath(fullfile(g2d,strrep(d{1},'/',filesep)));end
P3=fullfile(ex,'outputs','g2_lp2b2_1_w3','prep3');SU=fullfile(P3,'setup');CT=fullfile(P3,'ctl');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'W3AQ:Head','Not at the authorized head or not clean.');assert(isfolder(SU)&&~isfolder(CT),'W3AQ:Exists','Setup missing or ctl exists.');mkdir(CT);
 C=g2_lp2b1s11_context('Preflight',false);
 rf=fullfile(g2d,'lp2b2w3','G2_LP2B2_1_W3A_READINESS.json');assert(strcmpi(g2_sha256_file(rf),RSHA),'W3AQ:Readiness','Readiness amendment changed.');wr=jsondecode(fileread(rf));
 M=jsondecode(fileread(fullfile(SU,'SETUP_MANIFEST.json')));fp=@(r)fullfile(ex,strrep(r,'/',filesep));
 rl=@(n)fp(M.releases.(n));
 L=struct('name',{},'expected',{},'got',{},'message',{},'newFolders',{},'ok',{});
 [~,m0]=memory;profile clear;profile('on','-nohistory');t0=tic;
 % name, scenario, gate, release, kind, case, mode(pre|full|launch), expected, mutation
 T={'P01_preflightCadH','S_H','G_CAD_H','CAD','CAD','H','pre','PREFLIGHT_PASS','';
    'P02_preflightCadStiff13AfterH','S_ST','G_CAD_ST','CAD','CAD','stiff13','pre','PREFLIGHT_PASS','';
    'P03_preflightMeshH','S_M','G_MESH_H','MESH','MESH','H','pre','PREFLIGHT_PASS','';
    'P04_preflightCadSoft2AfterHStiff13','S_SO','G_CAD_SO','CAD','CAD','soft2','pre','PREFLIGHT_PASS','';
    'N01_staleGatePrecedingChanged','S_ST','G_CAD_ST','CAD','CAD','stiff13','pre','HOLD_GATE','staleH';
    'N02_gateOtherCase','S_ST','G_CAD_H','CAD','CAD','stiff13','pre','HOLD_GATE','';
    'N03_gatePassFalse','S_H','G_CAD_H','CAD','CAD','H','pre','HOLD_GATE','gatePassFalse';
    'N04_gateHeadAltered','S_H','G_CAD_H','CAD','CAD','H','pre','HOLD_GATE','gateHead';
    'N05_releaseKindMeshForCad','S_H','G_CAD_H','CAD_kindMESH','CAD','H','pre','HOLD_RELEASE','';
    'N06_releaseReviewedHeadWrong','S_H','G_CAD_H','CAD_badHead','CAD','H','pre','HOLD_RELEASE','';
    'N07_authorizationTextHashWrong','S_H','G_CAD_H','CAD_badAuth','CAD','H','pre','HOLD_RELEASE','';
    'N08_contractShaWrong','S_H','G_CAD_H','CAD_badContract','CAD','H','pre','HOLD_RELEASE','';
    'N09_priorIndependentHoldRehashedGate','S_ST','G_CAD_ST','CAD','CAD','stiff13','pre','HOLD_STOPPED','verdictHoldRehash';
    'N10_ownDriverOnlyFolder','S_H','G_CAD_H','CAD','CAD','H','pre','HOLD_ONE_ATTEMPT','ownDriver';
    'N11_laterFolderExists','S_H','G_CAD_H','CAD','CAD','H','pre','HOLD_ORDER','laterStiff13';
    'N12_meshLaterDriverExists','S_M','G_MESH_H','MESH','MESH','H','pre','HOLD_ORDER','meshLaterDriver';
    'N13_meshAcceptanceChanged','S_M','G_MESH_H','MESH','MESH','H','pre','HOLD_RELEASE','acceptanceChanged';
    'F01_fullNoAttemptFolder','S_H','G_CAD_H','CAD','CAD','H','full','HOLD_ATTEMPT','';
    'F02_fullAttemptOtherGate','S_H','G_CAD_H','CAD','CAD','H','full','HOLD_ATTEMPT','attemptOtherGate';
    'F03_fullAttemptExtraFile','S_H','G_CAD_H','CAD','CAD','H','full','HOLD_ATTEMPT','attemptExtra';
    'L01_launchHeadWrong','S_H','G_CAD_H','CAD','CAD','H','launch','HOLD_HEAD','argHead';
    'L02_launchReadinessShaWrong','S_H','G_CAD_H','CAD','CAD','H','launch','HOLD_READINESS','argRsha';
    'L03_launchReleaseShaWrong','S_H','G_CAD_H','CAD','CAD','H','launch','HOLD_RELEASE','argRelsha';
    'L04_launchGateShaWrong','S_H','G_CAD_H','CAD','CAD','H','launch','HOLD_GATE','argGsha';
    'L05_launchStaleGate','S_ST','G_CAD_ST','CAD','CAD','stiff13','launch','HOLD_GATE','staleH';
    'L06_launchOwnDriverOnly','S_H','G_CAD_H','CAD','CAD','H','launch','HOLD_ONE_ATTEMPT','ownDriver'};
 for i=1:size(T,1)
  [nm,scn,gn,rn,ak,cs,md,expd,mu]=T{i,:};
  root=fullfile(CT,nm);copyfile(fullfile(SU,'roots',scn),root);
  oldRel=strrep(M.roots.(scn),'\','/');newRel=['outputs/g2_lp2b2_1_w3/prep3/ctl/' nm];
  G=jsondecode(fileread(fp(M.gates.(gn))));
  if ~isempty(G.precedingFiles),for q=1:numel(G.precedingFiles),G.precedingFiles(q).path=strrep(G.precedingFiles(q).path,oldRel,newRel);end,end
  relp=rl(rn);rel=jsondecode(fileread(relp));relsha=lower(g2_sha256_file(relp));
  switch mu
   case 'staleH',fw(fullfile(root,'cad','H','ARM.json'),'{"changed":true}');
   case 'gatePassFalse',G.pass=false;
   case 'gateHead',G.head=repmat('0',1,40);
   case 'verdictHoldRehash'
    vf=fullfile(root,'verdicts','CAD_H.json');V=jsondecode(fileread(vf));V.verdict='W3A_CAD_HOLD';fw(vf,jsonencode(V));
    for q=1:numel(G.precedingFiles),if endsWith(G.precedingFiles(q).path,'verdicts/CAD_H.json'),G.precedingFiles(q).sha256=lower(g2_sha256_file(vf));end,end
   case 'ownDriver',mkdir(fullfile(root,'cad','H_driver'));
   case 'laterStiff13',mkdir(fullfile(root,'cad','stiff13'));
   case 'meshLaterDriver',mkdir(fullfile(root,'mesh','stiff13_driver'));
   case 'acceptanceChanged',fw(fullfile(root,'cad','CAD_ACCEPTANCE.json'),'{"verdict":"W3A_CAD_ALL_PASS"}');
   case 'attemptOtherGate',mkdir(fullfile(root,'cad','H_driver'));fw(fullfile(root,'cad','H_driver','ATTEMPT_STARTED.json'),jsonencode(struct('gateSHA256',repmat('a',1,64),'releaseSHA256',relsha,'readinessSHA256',lower(RSHA))));
   case 'attemptExtra'   % filled after the gate file exists (needs its SHA-256)
  end
  gp=fullfile(CT,[nm '_gate.json']);fw(gp,jsonencode(G));gsha=lower(g2_sha256_file(gp));
  if strcmp(mu,'attemptExtra'),mkdir(fullfile(root,'cad','H_driver'));fw(fullfile(root,'cad','H_driver','ATTEMPT_STARTED.json'),jsonencode(struct('gateSHA256',gsha,'releaseSHA256',relsha,'readinessSHA256',lower(RSHA))));fw(fullfile(root,'cad','H_driver','extra.txt'),'x');end
  before=dirs(root);id='';msg='';
  try
   switch md
    case 'pre',R=g2_lp2b2w3a_pilot(ak,cs,C,wr,RSHA,rel,relsha,G,gsha,root,true);id=R.stage;
    case 'full',R=g2_lp2b2w3a_pilot(ak,cs,C,wr,RSHA,rel,relsha,G,gsha,root,false);id=R.stage;
    case 'launch'
     h=c;rs=RSHA;rr=relsha;gg=gsha;
     switch mu,case 'argHead',h=repmat('1',1,40);case 'argRsha',rs=repmat('2',1,64);case 'argRelsha',rr=repmat('3',1,64);case 'argGsha',gg=repmat('4',1,64);end
     K=g2_lp2b2w3a_launch(ak,cs,ex,h,rs,relp,rr,gp,gg,root);id='LAUNCHED';
   end
  catch ME
   id=strrep(ME.identifier,'G2LP2B2W3:','');msg=ME.message;
  end
  after=dirs(root);nf=setdiff(after,before);ok=strcmp(id,expd)&&isempty(nf);
  L(end+1)=struct('name',nm,'expected',expd,'got',id,'message',msg,'newFolders',{nf},'ok',ok); %#ok<AGROW>
  fprintf('CTL %-40s expected=%-18s got=%-18s newFolders=%d ok=%d\n',nm,expd,id,numel(nf),ok);
 end
 profile off;p=profile('info');fn={p.FunctionTable.FunctionName};ff={p.FunctionTable.FileName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh'};
 sv=0;for s=solver,sv=sv+cnt(['^' s{1} '$']);end
 Q=struct('controls',L,'calls',struct('generateMesh',cnt('generateMesh'),'generateMeshFileRows',nnz(~cellfun(@isempty,regexp(ff,'generateMesh','once'))),'decsg',cnt('(^|\W)decsg$'), ...
  'geometryFromEdges',cnt('geometryFromEdges'),'createpde',cnt('createpde'),'exteriorMesh',cnt('exterior_mesh$'),'join',cnt('_join$'),'solver',sv,'pilot',cnt('^g2_lp2b2w3a_pilot$'), ...
  'launch',cnt('^g2_lp2b2w3a_launch$'),'forecast',cnt('^g2_lp2_forecast$'),'design',cnt('^g2_lp2b2v2_design$')),'wall_s',toc(t0));
 [~,m1]=memory;Q.memory=struct('before_GiB',m0.PhysicalMemory.Available/2^30,'after_GiB',m1.PhysicalMemory.Available/2^30);
 Q.controlsPassed=nnz([L.ok]);Q.controlsTotal=numel(L);
 Q.pass=all([L.ok])&&Q.calls.generateMesh==0&&Q.calls.generateMeshFileRows==0&&Q.calls.decsg==0&&Q.calls.geometryFromEdges==0&&Q.calls.createpde==0&&Q.calls.exteriorMesh==0&&Q.calls.join==0&&Q.calls.solver==0;
 fid=fopen(fullfile(P3,'W3A_PREP3_CONTROLS.json'),'w');fwrite(fid,jsonencode(Q,'PrettyPrint',true),'char');fclose(fid);
 fprintf('W3AQ_RESULT pass=%d controls=%d/%d generateMesh=%d decsg=%d geometryFromEdges=%d createpde=%d exterior=%d join=%d solver=%d\n',Q.pass,Q.controlsPassed,Q.controlsTotal, ...
  Q.calls.generateMesh,Q.calls.decsg,Q.calls.geometryFromEdges,Q.calls.createpde,Q.calls.exteriorMesh,Q.calls.join,Q.calls.solver);
catch ME
 fprintf(2,'W3AQ_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function fw(f,s),fid=fopen(f,'w');fwrite(fid,s,'char');fclose(fid);end
function D=dirs(r)
x=dir(fullfile(r,'**'));x=x([x.isdir]&~ismember({x.name},{'.','..'}));D=sort(strcat({x.folder},filesep,{x.name}));
end
