% LP2-B2.1-WP2-R5B PREFLIGHT: static call graphs of the E4 experiment and of every evalc-invoked function (v2d join, v2d exterior, v2c exterior
% used by the E4CAD reference, v2d circle subdivision, v2d checks, hole check), solver reachability, v2b vendor initialization, and a jsonencode
% precision probe (the E4CAD dl is recorded in ARM.json). Static analysis only: no decsg, no CAD, no mesh, no FEM.
ex='<repo>';HEAD='c87ee3dbeb8869aa3c6849c92658f051a82e7a45';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));addpath(fullfile(g2d,'lp2b2v2c'));addpath(fullfile(g2d,'lp2b2v2d'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','v2d_r5b_preflight','callgraph');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'CG:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'CG:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);
 profile clear;profile('on','-nohistory');
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 E={'g2_lp2b2v2d_experiment_e4','g2_lp2b2v2d_join','g2_lp2b2v2d_exterior_mesh','g2_lp2b2v2c_exterior_mesh','g2_lp2b2v2d_circle_subdivide','g2_lp2b2v2d_checks','g2_lp2b2v2d_hole_check','g2_lp2b2v2c_join'};
 G=struct();
 for e=E
  [f2,pl]=matlab.codetools.requiredFilesAndProducts(e{1});[~,nm]=cellfun(@fileparts,f2,'UniformOutput',false);
  G.(e{1})=struct('files',numel(f2),'names',{nm},'solverReachable',{intersect(nm,solver)},'products',{{pl.Name}});
  fprintf('CG %s files=%d solver=[%s]\n',e{1},numel(f2),strjoin(intersect(nm,solver),','));
 end
 G.v2dJoinMinusV2cJoin=setdiff(G.g2_lp2b2v2d_join.names,G.g2_lp2b2v2c_join.names);fprintf('CG v2d-join minus v2c-join: %s\n',strjoin(G.v2dJoinMinusV2cJoin,', '));
 Ini=g2_lp2b2v2b_init(C);G.initialization=Ini;
 x=[152.4+6.35*cos(0.1234567) 1/3 pi*100 69.85+6.35*sin(2.2)];s=jsondecode(jsonencode(x));G.jsonPrecision=struct('values',x,'roundTripMaxAbsDiff',max(abs(s(:).'-x)),'roundTripBitwise',isequal(s(:).',x),'encoded',jsonencode(x));
 profile off;p=profile('info');fn={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 G.calls=struct('generateMesh',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'));
 G.pass=all(cellfun(@(f)isempty(G.(f).solverReachable),E))&&Ini.pass&&G.calls.generateMesh==0&&G.calls.decsg==0&&G.calls.geometryFromEdges==0;
 fid=fopen(fullfile(od,'V2D_R5B_CALLGRAPH.json'),'w');fwrite(fid,jsonencode(G,'PrettyPrint',true),'char');fclose(fid);
 fprintf('CG_JSON encoded=%s bitwise=%d maxdiff=%g\n',G.jsonPrecision.encoded,G.jsonPrecision.roundTripBitwise,G.jsonPrecision.roundTripMaxAbsDiff);
 fprintf('CG_RESULT pass=%d init=%d generateMesh=%d decsg=%d geometryFromEdges=%d\n',G.pass,Ini.pass,G.calls.generateMesh,G.calls.decsg,G.calls.geometryFromEdges);
catch ME
 fprintf(2,'CG_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
