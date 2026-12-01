% LP2-B2.1-WP3 PROSPECTIVE driver template of ONE arm (__ARMKIND__ = CAD or MESH, __CASE__ = H | stiff13 | soft2 | soft1). NOT RUN in WP3-PREP.
% A future investigator release fills exactly six placeholders (__HEAD__, __RSHA__, __RELPATH__, __RELSHA__, __ARMKIND__, __CASE__) and nothing
% else. NO FEM. One clean MATLAB session per arm, after the inherited pre-start check (>= 8.2 GiB free, removable drive present).
% Order: CAD H, stiff13, soft2, soft1 -> independent CAD acceptance (CAD_ACCEPTANCE.json, pinned in the release) -> MESH H, stiff13, soft2, soft1;
% global stop on the first failure; no retry, fallback, repair or tuning. Expected generateMesh method calls: CAD 0, MESH 1 (one row
% +pde/@EquationModel/generateMesh.m, non-nested, non-sub); decsg 1; geometryFromEdges 1; solver 0.
ex='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_a0_exec';HEAD='__HEAD__';RSHA='__RSHA__';RELPATH='__RELPATH__';RELSHA='__RELSHA__';armKind='__ARMKIND__';caseId='__CASE__';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');
for d={'lp2b1s11/campaign','lp2b2','lp2b2v2','lp2b2v2b','lp2b2v2c','lp2b2v2d','lp2b2w3'},addpath(fullfile(g2d,strrep(d{1},'/',filesep)));end
root=fullfile(ex,'outputs','g2_lp2b2_1_w3','campaign');kd=fullfile(root,lower(armKind));dd=fullfile(kd,[caseId '_driver']);
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'W3:Head','Not at the authorized head or not clean.');
 C=g2_lp2b1s11_context('Preflight',false);
 rf=fullfile(g2d,'lp2b2w3','G2_LP2B2_1_W3_READINESS.json');assert(strcmpi(g2_sha256_file(rf),RSHA),'W3:Readiness','Readiness record changed.');
 assert(isfile(RELPATH)&&strcmpi(g2_sha256_file(RELPATH),RELSHA),'W3:Release','Release record absent or changed.');
 wr=jsondecode(fileread(rf));rel=jsondecode(fileread(RELPATH));
 assert(~isfolder(fullfile(kd,caseId))&&~isfolder(dd),'W3:Exists','Arm folder exists (one attempt per arm).');if ~isfolder(kd),mkdir(kd);end;mkdir(dd);
 [~,m0]=memory;profile clear;profile('on','-nohistory');t0=tic;err='';
 try
  R=g2_lp2b2w3_pilot(armKind,caseId,C,wr,RSHA,rel,RELSHA,root);
 catch ME
  err=[ME.identifier ': ' ME.message];R=struct('pass',false,'stage','EXCEPTION');
 end
 wall=toc(t0);profile off;p=profile('info');[~,m1]=memory;
 T=p.FunctionTable;fnm={T.FunctionName};ffl={T.FileName};fty={T.Type};nc=[T.NumCalls];
 pat='generateMesh|(^|\W)decsg$|geometryFromEdges|exterior_mesh$|_join$|^g2_kinked_regular_block$|main_m1i_increment_ring_geometry_only|circle_subdivide|ring_subdivide|^g2_m4b_sif_partial$|^g2_t6_elasticity|^g2_sif_|^g2_lp1_admit_state$|^g2_material_sif_on_mesh$|^g2_trajectory_sif_on_mesh$';
 sel=find(~cellfun(@isempty,regexp(fnm,pat,'once'))|~cellfun(@isempty,regexp(ffl,'generateMesh','once')));
 rows=struct('FunctionName',fnm(sel),'FileName',ffl(sel),'Type',fty(sel),'NumCalls',num2cell(nc(sel)));
 isM=~cellfun(@isempty,regexp(ffl,'[\\/]\+pde[\\/]@EquationModel[\\/]generateMesh\.m$','once'))&cellfun(@isempty,regexpi(fty,'sub|nested','once'));
 cnt=@(q)sum(nc(~cellfun(@isempty,regexp(fnm,q,'once'))));
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh'};
 sv=0;for s=solver,sv=sv+cnt(['^' s{1} '$']);end
 pk=System.Diagnostics.Process.GetCurrentProcess();pk.Refresh();
 K=struct('arm',[armKind ':' caseId],'head',c,'readinessSHA256',lower(RSHA),'releaseSHA256',lower(RELSHA),'exception',err,'armPass',R.pass,'armStage',R.stage,'wall_s',wall, ...
  'memoryBefore_GiB',m0.PhysicalMemory.Available/2^30,'memoryAfter_GiB',m1.PhysicalMemory.Available/2^30,'peakWorkingSet_GiB',double(pk.PeakWorkingSet64)/2^30, ...
  'generateMeshMethodCalls',sum(nc(isM)),'generateMeshMethodRows',{fnm(isM)},'generateMeshRegexTotal',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'), ...
  'geometryFromEdges',cnt('geometryFromEdges'),'solverFunctions',sv,'physicalSolves',sv,'rows',rows);
 fid=fopen(fullfile(dd,'ARM_CALLS.json'),'w');fwrite(fid,jsonencode(K,'PrettyPrint',true),'char');fclose(fid);
 fprintf('ARM_CALLS %s %s generateMeshMethod=%d regex=%d decsg=%d geometryFromEdges=%d solver=%d wall=%.1fs pass=%d stage=%s %s\n',armKind,caseId, ...
  K.generateMeshMethodCalls,K.generateMeshRegexTotal,K.decsg,K.geometryFromEdges,sv,wall,R.pass,R.stage,err);
catch ME
 fprintf(2,'ARM_DRIVER_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
