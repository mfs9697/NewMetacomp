function K=g2_lp2b2w3a_launch(armKind,caseId,ex,HEAD,RSHA,RELPATH,RELSHA,GATEPATH,GATESHA,root)
%G2_LP2B2W3A_LAUNCH  W3A (review 6128611424, correction 1) ACTUAL launch path of ONE W3 arm. Called by s_lp2b2w3a_template.m only. NOT RUN in
% the preparation except in non-meshing controls whose gates stop before any CAD or mesh.
% Order of operations (every failure is an error; nothing below a failed step runs):
%  1 execution clone at HEAD and clean; readiness amendment SHA-256 = RSHA; release record SHA-256 = RELSHA; launch gate SHA-256 = GATESHA
%  2 PREFLIGHT: g2_lp2b2w3a_pilot(..., preflightOnly = true) runs every release, gate (incl. the re-hash of all preceding records), order,
%    attempt, budget, source and design gate WITHOUT creating any folder and without CAD or mesh
%  3 only then the attempt starts: <root>/<kind>/<case>_driver is created with ATTEMPT_STARTED.json (gate, release, readiness SHA-256, head);
%    from here on the attempt counts (conservatively) even if it fails, and every failed attempt is preserved
%  4 the full run under the profiler; ARM_CALLS.json in the driver folder (accounting as in the W3 template)
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(g2d);   % prep3 run 1: without the g2 root g2_sha256_file was undefined before the context
for d={'lp2b1s11/campaign','lp2b2','lp2b2v2','lp2b2v2b','lp2b2v2c','lp2b2v2d','lp2b2w3'},addpath(fullfile(g2d,strrep(d{1},'/',filesep)));end
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);
assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'G2LP2B2W3:HOLD_HEAD','Execution clone not at the released head or not clean.');
rf=fullfile(g2d,'lp2b2w3','G2_LP2B2_1_W3A_READINESS.json');
assert(isfile(rf)&&strcmpi(g2_sha256_file(rf),RSHA),'G2LP2B2W3:HOLD_READINESS','Readiness amendment absent or changed.');
assert(isfile(RELPATH)&&strcmpi(g2_sha256_file(RELPATH),RELSHA),'G2LP2B2W3:HOLD_RELEASE','Release record absent or changed.');
assert(isfile(GATEPATH)&&strcmpi(g2_sha256_file(GATEPATH),GATESHA),'G2LP2B2W3:HOLD_GATE','Launch gate absent or changed.');
C=g2_lp2b1s11_context('Preflight',false);wr=jsondecode(fileread(rf));rel=jsondecode(fileread(RELPATH));G=jsondecode(fileread(GATEPATH));
P0=g2_lp2b2w3a_pilot(armKind,caseId,C,wr,RSHA,rel,RELSHA,G,GATESHA,root,true);
assert(isequal(P0.pass,true)&&strcmp(P0.stage,'PREFLIGHT_PASS'),'G2LP2B2W3:HOLD_PREFLIGHT','Preflight did not pass.');
kd=fullfile(root,lower(armKind));dd=fullfile(kd,[caseId '_driver']);if ~isfolder(kd),mkdir(kd);end
mkdir(dd);fid=fopen(fullfile(dd,'ATTEMPT_STARTED.json'),'w');
fwrite(fid,jsonencode(struct('armKind',armKind,'caseId',caseId,'gateSHA256',lower(GATESHA),'releaseSHA256',lower(RELSHA),'readinessSHA256',lower(RSHA),'head',c, ...
 'utc',char(datetime('now','TimeZone','UTC','Format','yyyy-MM-dd''T''HH:mm:ss.SSS''Z''')))),'char');fclose(fid);
[~,m0]=memory;profile clear;profile('on','-nohistory');t0=tic;err='';
try
 R=g2_lp2b2w3a_pilot(armKind,caseId,C,wr,RSHA,rel,RELSHA,G,GATESHA,root,false);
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
K=struct('arm',[armKind ':' caseId],'head',c,'readinessSHA256',lower(RSHA),'releaseSHA256',lower(RELSHA),'gateSHA256',lower(GATESHA),'exception',err,'armPass',R.pass,'armStage',R.stage, ...
 'wall_s',wall,'memoryBefore_GiB',m0.PhysicalMemory.Available/2^30,'memoryAfter_GiB',m1.PhysicalMemory.Available/2^30,'peakWorkingSet_GiB',double(pk.PeakWorkingSet64)/2^30, ...
 'generateMeshMethodCalls',sum(nc(isM)),'generateMeshMethodRows',{fnm(isM)},'generateMeshRegexTotal',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'), ...
 'geometryFromEdges',cnt('geometryFromEdges'),'solverFunctions',sv,'physicalSolves',sv,'rows',rows);
fid=fopen(fullfile(dd,'ARM_CALLS.json'),'w');fwrite(fid,jsonencode(K,'PrettyPrint',true),'char');fclose(fid);
fprintf('ARM_CALLS %s %s generateMeshMethod=%d regex=%d decsg=%d geometryFromEdges=%d solver=%d wall=%.1fs pass=%d stage=%s %s\n',armKind,caseId, ...
 K.generateMeshMethodCalls,K.generateMeshRegexTotal,K.decsg,K.geometryFromEdges,sv,wall,R.pass,R.stage,err);
end
