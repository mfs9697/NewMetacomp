% LP2-B2.1-WP3-PREP session 1 (authorization 7302904926): analytic reproduction of the four S12 candidates (g2_lp2b2w3_reproduce: pins,
% bitwise forecast, D01-D19, pre-CAD seeding v2 and v2d) and static call graphs of the WP3 sources and of every evalc-invoked function.
% NO decsg, NO CAD, NO generateMesh, NO solver: the whole session runs under the profiler and the counts are recorded.
ex='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_a0_exec';HEAD='__HEAD__';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');
for d={'lp2b1s11/campaign','lp2b2','lp2b2v2','lp2b2v2b','lp2b2v2c','lp2b2v2d','lp2b2w3'},addpath(fullfile(g2d,strrep(d{1},'/',filesep)));end
od=fullfile(ex,'outputs','g2_lp2b2_1_w3','prep1');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'W3P:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'W3P:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);
 pf=fullfile(g2d,'lp2b2v2','G2_LP2B2_1_V2_READINESS.json');sf=fullfile(g2d,'lp2b2w3','G2_LP2B2_1_W3_PREP_SPEC.json');
 fprintf('V2_READINESS_SHA256=%s\nW3_SPEC_SHA256=%s\n',lower(g2_sha256_file(pf)),lower(g2_sha256_file(sf)));
 pr=jsondecode(fileread(pf));W=jsondecode(fileread(sf));
 [~,m0]=memory;profile clear;profile('on','-nohistory');t0=tic;
 A=g2_lp2b2w3_reproduce(C,pr,W,fullfile(od,'analysis'));
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh', ...
  'g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 E={'g2_lp2b2w3_pilot','g2_lp2b2w3_reproduce','s_lp2b2w3_template','g2_lp2b2v2d_join','g2_lp2b2v2d_exterior_mesh','g2_lp2b2v2_exterior_mesh','g2_lp2b2v2d_checks', ...
  'g2_lp2b2v2d_hole_check','g2_lp2b2v2d_circle_subdivide','g2_lp2b2v2c_interface_check_v2','g2_material_phase_map','g2_lp2b2v2_seedcheck','g2_lp2b2v2_design', ...
  'g2_lp2_forecast','g2_mts_direction','g2_trajectory_record','g2_lp2b1eq_canon','g2_lp2b2v2b_init'};
 G=struct('solverList',{solver});
 for e=E
  [f2,pl]=matlab.codetools.requiredFilesAndProducts(e{1});[~,nm]=cellfun(@fileparts,f2,'UniformOutput',false);
  G.(e{1})=struct('files',numel(f2),'names',{nm},'solverReachable',{intersect(nm,solver)},'products',{{pl.Name}});
  fprintf('CG %s files=%d solver=[%s]\n',e{1},numel(f2),strjoin(intersect(nm,solver),','));
 end
 % dynamic (evalc / string) invocations inside the WP3 sources: every evalc target must be in E
 dyn={};for s={'g2_lp2b2w3_pilot','g2_lp2b2w3_reproduce'}
  tx=fileread(which(s{1}));tk=regexp(tx,'evalc\(''(\w+)\(','tokens');dyn=[dyn,cellfun(@(q)q{1},tk,'UniformOutput',false)]; %#ok<AGROW>
 end
 G.evalcTargets=unique(dyn);G.evalcTargetsGraphed=all(ismember(G.evalcTargets,E));
 G.wall_s=toc(t0);profile off;p=profile('info');[~,m1]=memory;
 fn={p.FunctionTable.FunctionName};ff={p.FunctionTable.FileName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 sv=0;for s=solver,sv=sv+cnt(['^' s{1} '$']);end
 G.calls=struct('generateMesh',cnt('generateMesh'),'generateMeshFileRows',nnz(~cellfun(@isempty,regexp(ff,'generateMesh','once'))),'decsg',cnt('(^|\W)decsg$'), ...
  'geometryFromEdges',cnt('geometryFromEdges'),'createpde',cnt('createpde'),'solver',sv,'exteriorMeshV2d',cnt('^g2_lp2b2v2d_exterior_mesh$'),'exteriorMeshV2',cnt('^g2_lp2b2v2_exterior_mesh$'), ...
  'pilot',cnt('^g2_lp2b2w3_pilot$'),'join',cnt('_join$'));
 G.memory=struct('before_GiB',m0.PhysicalMemory.Available/2^30,'after_GiB',m1.PhysicalMemory.Available/2^30);
 G.pass=all(cellfun(@(f)isempty(G.(f).solverReachable),E))&&G.evalcTargetsGraphed&&G.calls.generateMesh==0&&G.calls.generateMeshFileRows==0&&G.calls.decsg==0&& ...
  G.calls.geometryFromEdges==0&&G.calls.createpde==0&&G.calls.solver==0&&G.calls.pilot==0&&G.calls.join==0;
 fid=fopen(fullfile(od,'W3_PREP1_CALLGRAPH.json'),'w');fwrite(fid,jsonencode(G,'PrettyPrint',true),'char');fclose(fid);
 fprintf('W3P_RESULT analysis=%s callgraph=%d generateMesh=%d decsg=%d geometryFromEdges=%d createpde=%d solver=%d seedOnly v2d=%d v2=%d wall=%.1fs\n',A.outcome,G.pass, ...
  G.calls.generateMesh,G.calls.decsg,G.calls.geometryFromEdges,G.calls.createpde,G.calls.solver,G.calls.exteriorMeshV2d,G.calls.exteriorMeshV2,G.wall_s);
catch ME
 fprintf(2,'W3P_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
