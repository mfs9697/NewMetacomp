% LP2-B2.1-WP2-R3C PREFLIGHT static call graphs of the evalc-invoked v2c functions (the pilot / experiment graphs cannot follow evalc strings):
% g2_lp2b2v2c_join, g2_lp2b2v2c_exterior_mesh, g2_lp2b2v2c_ring_subdivide_v2. Static analysis only: no CAD, no mesh, no FEM.
ex='<repo>';HEAD='e3569259efc0a8836b94a1ff61e1ced41b360ba8';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));addpath(fullfile(g2d,'lp2b2v2c'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','experiment_v2c_preflight','callgraph');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'CG:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'CG:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false); %#ok<NASGU>
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 G=struct();
 for e={'g2_lp2b2v2c_join','g2_lp2b2v2c_exterior_mesh','g2_lp2b2v2c_ring_subdivide_v2','g2_lp2b2v2_join','g2_lp2b2v2c_experiment','g2_lp2b2v2_exterior_mesh','g2_lp2b2v2c_checks'}
  [f2,pl]=matlab.codetools.requiredFilesAndProducts(e{1});[~,nm]=cellfun(@fileparts,f2,'UniformOutput',false);
  G.(e{1})=struct('files',numel(f2),'names',{nm},'solverReachable',{intersect(nm,solver)},'products',{{pl.Name}});
  fprintf('CG %s files=%d solver=[%s]\n',e{1},numel(f2),strjoin(intersect(nm,solver),','));
 end
 d=setdiff(G.g2_lp2b2v2c_join.names,G.g2_lp2b2v2_join.names);G.v2cJoinMinusV2Join=d;fprintf('CG v2c-join minus v2-join: %s\n',strjoin(d,', '));
 G.pass=all(cellfun(@(f)isempty(G.(f).solverReachable),{'g2_lp2b2v2c_join','g2_lp2b2v2c_exterior_mesh','g2_lp2b2v2c_ring_subdivide_v2','g2_lp2b2v2_join','g2_lp2b2v2c_experiment','g2_lp2b2v2_exterior_mesh','g2_lp2b2v2c_checks'}));
 fid=fopen(fullfile(od,'V2C_R3B_CALLGRAPH.json'),'w');fwrite(fid,jsonencode(G,'PrettyPrint',true),'char');fclose(fid);fprintf('CG_RESULT pass=%d\n',G.pass);
catch ME
 fprintf(2,'CG_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
