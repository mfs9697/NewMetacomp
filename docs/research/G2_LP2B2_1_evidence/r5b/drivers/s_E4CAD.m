% LP2-B2.1-WP2-R5A PROSPECTIVE driver template of ONE arm (E4CAD = E4CAD or E4) of the v2d hole-boundary experiment (derived by
% lp2b2v2d_derive.py). NOT RUN in R5A; a release fills the three placeholders (c87ee3dbeb8869aa3c6849c92658f051a82e7a45, 374517c07795ae5d95a622a40f5abb8b7f48eab3f2d62cea5f9664220c81208c, E4CAD) and nothing else. NO FEM.
% One clean MATLAB session per arm; expected generateMesh method calls: E4CAD 0, E4 1.
% Exact head and clean clone, readiness SHA-256, fresh arm folder; ONE g2_lp2b2v2c_experiment call under the MATLAB profiler; the profiler
% table of the same session is written by rows (FunctionName, FileName, Type, NumCalls); one generation = one call of the
% +pde/@EquationModel/generateMesh.m method row (non-nested, non-sub); expected E0 0, E1 1, E2 1.
ex='<repo>';HEAD='c87ee3dbeb8869aa3c6849c92658f051a82e7a45';RSHA='374517c07795ae5d95a622a40f5abb8b7f48eab3f2d62cea5f9664220c81208c';arm='E4CAD';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));addpath(fullfile(g2d,'lp2b2v2c'));addpath(fullfile(g2d,'lp2b2v2d'));
root=fullfile(ex,'outputs','g2_lp2b2_1_v2','experiment_v2d_e4');od=fullfile(root,arm);dd=fullfile(root,[arm '_driver']);
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'EXP:Head','Not at the authorized head or not clean.');
 C=g2_lp2b1s11_context('Preflight',false);
 rf=fullfile(g2d,'lp2b2v2d','G2_LP2B2_1_V2D_E4_READINESS.json');assert(strcmpi(g2_sha256_file(rf),RSHA),'EXP:Readiness','Readiness record changed.');
 assert(~isfolder(od)&&~isfolder(dd),'EXP:Exists','Arm folder exists (one attempt per arm).');if ~isfolder(root),mkdir(root);end;mkdir(dd);
 xr=jsondecode(fileread(rf));
 [~,m0]=memory;profile clear;profile('on','-nohistory');t0=tic;err='';
 try
  R=g2_lp2b2v2d_experiment_e4(arm,C,xr,od);
 catch ME
  err=[ME.identifier ': ' ME.message];R=struct('pass',false,'stage','EXCEPTION');
 end
 wall=toc(t0);profile off;p=profile('info');[~,m1]=memory;
 T=p.FunctionTable;fnm={T.FunctionName};ffl={T.FileName};fty={T.Type};nc=[T.NumCalls];
 pat='generateMesh|(^|\W)decsg$|geometryFromEdges|exterior_mesh$|_join$|^g2_kinked_regular_block$|main_m1i_increment_ring_geometry_only|ring_subdivide|^g2_m4b_sif_partial$|^g2_t6_elasticity|^g2_sif_|^g2_lp1_admit_state$|^g2_material_sif_on_mesh$|^g2_trajectory_sif_on_mesh$';
 sel=find(~cellfun(@isempty,regexp(fnm,pat,'once')));rows=struct('FunctionName',fnm(sel),'FileName',ffl(sel),'Type',fty(sel),'NumCalls',num2cell(nc(sel)));
 isM=~cellfun(@isempty,regexp(ffl,'[\\/]\+pde[\\/]@EquationModel[\\/]generateMesh\.m$','once'))&cellfun(@isempty,regexpi(fty,'sub|nested','once'));
 cnt=@(q)sum(nc(~cellfun(@isempty,regexp(fnm,q,'once'))));
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh'};
 sv=0;for s=solver,sv=sv+cnt(['^' s{1} '$']);end
 pk=System.Diagnostics.Process.GetCurrentProcess();pk.Refresh();
 K=struct('arm',arm,'head',c,'readinessSHA256',lower(RSHA),'exception',err,'armPass',R.pass,'armStage',R.stage,'wall_s',wall, ...
  'memoryBefore_GiB',m0.PhysicalMemory.Available/2^30,'memoryAfter_GiB',m1.PhysicalMemory.Available/2^30,'peakWorkingSet_GiB',double(pk.PeakWorkingSet64)/2^30, ...
  'generateMeshMethodCalls',sum(nc(isM)),'generateMeshMethodRows',{fnm(isM)},'generateMeshRegexTotal',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'), ...
  'geometryFromEdges',cnt('geometryFromEdges'),'solverFunctions',sv,'physicalSolves',sv,'rows',rows);
 fid=fopen(fullfile(dd,'ARM_CALLS.json'),'w');fwrite(fid,jsonencode(K,'PrettyPrint',true),'char');fclose(fid);
 fprintf('ARM_CALLS %s generateMeshMethod=%d regex=%d decsg=%d geometryFromEdges=%d solver=%d wall=%.1fs pass=%d stage=%s %s\n',arm,K.generateMeshMethodCalls, ...
  K.generateMeshRegexTotal,K.decsg,K.geometryFromEdges,sv,wall,R.pass,R.stage,err);
catch ME
 fprintf(2,'ARM_DRIVER_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
