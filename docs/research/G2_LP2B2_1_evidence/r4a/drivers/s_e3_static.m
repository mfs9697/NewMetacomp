% LP2-B2.1-WP2-R4A static qualification of the PROSPECTIVE E3 sources (checkcode, static call graph; no CAD, NO generateMesh, NO FEM; profiled)
% plus a read-only check that the E3 readiness record is decoded with the fields used by g2_lp2b2v2c_experiment_e3.
ex='<repo>';HEAD='6ffc6bf9e61db6e05595f97deae02a9d330e6ba6';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));addpath(fullfile(g2d,'lp2b2v2c'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','gradation_r4a_static');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'ST:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'ST:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false); %#ok<NASGU>
 profile clear;profile('on','-nohistory');
 S=struct();for f={'g2_lp2b2v2c_experiment_e3.m','s_lp2b2v2c_e3_template.m'},m=checkcode(fullfile(g2d,'lp2b2v2c',f{1}),'-id');S.checkcode.(strrep(f{1},'.m',''))=struct('messages',numel(m),'ids',{unique({m.id})});end
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 [f2,~]=matlab.codetools.requiredFilesAndProducts('g2_lp2b2v2c_experiment_e3');[~,nm]=cellfun(@fileparts,f2,'UniformOutput',false);
 [f3,~]=matlab.codetools.requiredFilesAndProducts('g2_lp2b2v2c_experiment');[~,nm3]=cellfun(@fileparts,f3,'UniformOutput',false);
 S.callGraph=struct('files',numel(f2),'solverReachable',{intersect(nm,solver)},'differenceToE2Function',{setxor(nm,nm3)});
 xr=jsondecode(fileread(fullfile(g2d,'lp2b2v2c','G2_LP2B2_1_V2C_E3_READINESS.json')));
 S.readinessFields=struct('hgrad',xr.e3.hgrad,'ringHedge',xr.ringHedge_mm,'fixtureFields',{fieldnames(xr.fixture)},'informative',{xr.e2.informative64});
 S.readinessOK=isequal(xr.e3.hgrad,1.10)&&isequal(xr.ringHedge_mm,1.75)&&all(isfield(xr.fixture,{'mesh','state','v2bReadiness','freeze'}))&&numel(xr.e2.informative64)==4;
 profile off;p=profile('info');fn={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(q)sum(nc(~cellfun(@isempty,regexp(fn,q,'once'))));
 S.calls=struct('generateMesh',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'));
 S.pass=isempty(S.callGraph.solverReachable)&&S.readinessOK&&S.calls.generateMesh==0&&S.calls.decsg==0&&S.calls.geometryFromEdges==0;
 fid=fopen(fullfile(od,'E3_STATIC.json'),'w');fwrite(fid,jsonencode(S,'PrettyPrint',true),'char');fclose(fid);
 fprintf('E3_STATIC pass=%d files=%d solver=[%s] diffToE2=[%s] checkcode=%d/%d readiness=%d mesh=%d\n',S.pass,numel(f2),strjoin(S.callGraph.solverReachable,','),strjoin(S.callGraph.differenceToE2Function,','), ...
  S.checkcode.g2_lp2b2v2c_experiment_e3.messages,S.checkcode.s_lp2b2v2c_e3_template.messages,S.readinessOK,S.calls.generateMesh);
catch ME
 fprintf(2,'E3_STATIC_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
