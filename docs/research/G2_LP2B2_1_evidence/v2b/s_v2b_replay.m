% LP2-B2.1-WP2-R1 readiness replay in a clean MATLAB session (no S12 CAD, NO generateMesh, NO FEM): analysis 76/76 + 36/36 and controls
% 19/19 equal to the committed records; the 64 check names; the four frozen polylines; the static call graph of g2_lp2b2v2b_pilot.
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','recovery_v2b','readiness_replay');
try
 assert(isempty(strtrim(st)),'RP:Clean','Clone not clean.');assert(~isfolder(od));mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);
 pa=jsondecode(fileread(fullfile(g2d,'lp2b2v2','G2_LP2B2_1_PREREG_v2a.json')));pv2=jsondecode(fileread(fullfile(g2d,'lp2b2v2','G2_LP2B2_1_V2_READINESS.json')));
 [~,Ar]=evalc('g2_lp2b2v2_analysis(C,pa,fullfile(od,''analysis''))');A0=jsondecode(fileread(fullfile(ex,'outputs','g2_lp2b2_1_v2','analysis_v2','V2_ANALYSIS.json')));
 nd=0;ns=0;eqA=true;fz=pa.wp0.freeze;polyOK=true;
 for id={'H','stiff13','soft2','soft1'}
  a=Ar.cases.(id{1});b=A0.cases.(id{1});nd=nd+nnz(cell2mat(struct2cell(a.design.gates)));ns=ns+nnz(cell2mat(struct2cell(a.seed.checks)));
  eqA=eqA&&isequal(a.design.gates,b.design.gates)&&isequal(a.seed.checks,b.seed.checks)&&a.design.info.envelopeArea_mm2==b.design.info.envelopeArea_mm2&& ...
   a.seed.minSpacingUpper_mm==b.seed.minSpacingUpper_mm&&a.seed.minSpacingLower_mm==b.seed.minSpacingLower_mm&&isequal(a.seed.forcedSeeds.upper(:),b.seed.forcedSeeds.upper(:));
  polyOK=polyOK&&strcmpi(g2_sha256_file(fullfile(ex,strrep(fz.polylines.(id{1}).path,'/',filesep))),fz.polylines.(id{1}).sha256);
 end
 [~,Tr]=evalc('g2_lp2b2v2_tests(C,pa.wp1.parameters,pa.pilot.controls,fullfile(od,''controls''))');T0=jsondecode(fileread(fullfile(ex,'outputs','g2_lp2b2_1_v2','controls_v2','LP2B2V2_TESTS.json')));
 [fl,pl]=matlab.codetools.requiredFilesAndProducts('g2_lp2b2v2b_pilot');[~,nm]=cellfun(@fileparts,fl,'UniformOutput',false);
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 R=struct('head',c,'analysis',struct('designGatesPassed',nd,'seedChecksPassed',ns,'equalToCommitted',eqA,'outcome',Ar.outcome),'controls',struct('passed',Tr.passed,'total',Tr.total,'sameVerdicts',isequal([Tr.tests.pass],[T0.tests.pass])), ...
  'frozenPolylinesUnchanged',polyOK,'checkNames',numel(pv2.pilot.checkNames),'callGraph',struct('files',numel(fl),'solverReachable',{intersect(nm,solver)},'includesInit',any(strcmp(nm,'g2_lp2b2v2b_init')),'includesVendor',any(strcmp(nm,'main_m1i_increment_ring_geometry_only'))), ...
  'meshesGenerated',0,'physicalSolves',0);
 R.pass=nd==76&&ns==36&&eqA&&Tr.passed==19&&R.controls.sameVerdicts&&polyOK&&R.checkNames==64&&isempty(R.callGraph.solverReachable)&&R.callGraph.includesInit;
 fid=fopen(fullfile(od,'READINESS_REPLAY.json'),'w');fwrite(fid,jsonencode(R,'PrettyPrint',true),'char');fclose(fid);
 fprintf('V2B_REPLAY design %d/76 seed %d/36 equal=%d controls %d/%d same=%d polylines=%d checks=%d callgraph files=%d solver=[%s] init=%d vendor=%d pass=%d\n',nd,ns,eqA,Tr.passed,Tr.total, ...
  R.controls.sameVerdicts,polyOK,R.checkNames,numel(fl),strjoin(R.callGraph.solverReachable,','),R.callGraph.includesInit,R.callGraph.includesVendor,R.pass);
catch ME
 fprintf(2,'V2B_REPLAY_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
