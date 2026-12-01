% LP2-B2.1-WP2 pilot PREFLIGHT (no S12 CAD, NO generateMesh, NO FEM). Read-only on records; writes only the fresh folder below.
% 1 exact head and clean clone; 2 readiness / prereg v2a pins; 3 replay of the four-candidate analysis (76 design gates + 36 seed checks)
% and equality with the committed analysis; 4 replay of the 19 controls and equality; 5 static call graph of g2_lp2b2v2_pilot: no
% physical-solver function reachable; 6 software dry run of g2_lp2b2v2_checks on the ACCEPTED soft1 S11 MESH (existing mesh; exercises the
% check code paths; outcomes not interpreted as S12 evidence).
ex='<repo>';HEAD='db70da238df32287614f6ce8ce64c6f2899bb9ca';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','pilot_preflight_v1');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'PF:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'PF:Exists','Preflight folder exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);
 pin=struct('readiness',lower(g2_sha256_file(fullfile(g2d,'lp2b2v2','G2_LP2B2_1_V2_READINESS.json'))), ...
  'prereg_v2a',lower(g2_sha256_file(fullfile(g2d,'lp2b2v2','G2_LP2B2_1_PREREG_v2a.json'))),'analysis',lower(g2_sha256_file(fullfile(ex,'outputs','g2_lp2b2_1_v2','analysis_v2','V2_ANALYSIS.json'))), ...
  'independent',lower(g2_sha256_file(fullfile(ex,'outputs','g2_lp2b2_1_v2','independent_v1','LP2B2V2_INDEPENDENT.json'))), ...
  'controls',lower(g2_sha256_file(fullfile(ex,'outputs','g2_lp2b2_1_v2','controls_v2','LP2B2V2_TESTS.json'))));
 R=struct('head',c,'pins',pin);
 R.pinsOK=strcmp(pin.prereg_v2a,'4030c82abbc9e8e8c66f8243d99f73e3c60d84582136c508dfd286966ada9c37')&&strcmp(pin.analysis,'d3e45e5beb02b4449752ab34d1e2b11bcd0e2982edfead7d1937f9e302d22d64')&& ...
  strcmp(pin.independent,'882bb7aab763193e6a1022102b348e93755bff0c915a8c34e390c385a58187fb')&&strcmp(pin.controls,'cd24c132f111693c69d7df0e2e184420ad8fb83eacdf48350b03c92182872ca3');
 pr=jsondecode(fileread(fullfile(g2d,'lp2b2v2','G2_LP2B2_1_V2_READINESS.json')));R.readinessStatus=pr.status;R.pilotReleasedFieldInRecord=pr.pilot.released;
 % ---- 3 analysis replay
 pa=jsondecode(fileread(fullfile(g2d,'lp2b2v2','G2_LP2B2_1_PREREG_v2a.json')));
 [~,Ar]=evalc('g2_lp2b2v2_analysis(C,pa,fullfile(od,''analysis_replay''))');
 A0=jsondecode(fileread(fullfile(ex,'outputs','g2_lp2b2_1_v2','analysis_v2','V2_ANALYSIS.json')));
 nd=0;ns=0;eqA=true;
 for id={'H','stiff13','soft2','soft1'}
  a=Ar.cases.(id{1});b=A0.cases.(id{1});g=cell2mat(struct2cell(a.design.gates));nd=nd+nnz(g);sc=cell2mat(struct2cell(a.seed.checks));ns=ns+nnz(sc);
  eqA=eqA&&isequal(a.design.gates,b.design.gates)&&isequal(a.seed.checks,b.seed.checks)&&a.design.info.envelopeArea_mm2==b.design.info.envelopeArea_mm2&& ...
   a.design.info.crossingToPolylineVertex_mm==b.design.info.crossingToPolylineVertex_mm&&a.seed.minSpacingUpper_mm==b.seed.minSpacingUpper_mm&& ...
   a.seed.minSpacingLower_mm==b.seed.minSpacingLower_mm&&isequal(a.seed.forcedSeeds.upper(:),b.seed.forcedSeeds.upper(:));
 end
 R.analysisReplay=struct('designGatesPassed',nd,'seedChecksPassed',ns,'equalToCommitted',eqA,'outcome',Ar.outcome);
 fprintf('PF_ANALYSIS design %d/76 seed %d/36 equal=%d outcome=%s\n',nd,ns,eqA,Ar.outcome);
 % ---- 4 controls replay
 prm=pa.wp1.parameters;op=pa.pilot.controls;
 [~,Tr]=evalc('g2_lp2b2v2_tests(C,prm,op,fullfile(od,''controls_replay''))');T0=jsondecode(fileread(fullfile(ex,'outputs','g2_lp2b2_1_v2','controls_v2','LP2B2V2_TESTS.json')));
 R.controlsReplay=struct('passed',Tr.passed,'total',Tr.total,'sameVerdicts',isequal([Tr.tests.pass],[T0.tests.pass]));
 fprintf('PF_CONTROLS %d/%d same=%d\n',Tr.passed,Tr.total,R.controlsReplay.sameVerdicts);
 % ---- 5 static call graph of the pilot
 [fl,pl]=matlab.codetools.requiredFilesAndProducts('g2_lp2b2v2_pilot');[~,nm]=cellfun(@fileparts,fl,'UniformOutput',false);
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state', ...
  'g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 R.callGraph=struct('files',numel(fl),'solverFunctionsReachable',{intersect(nm,solver)},'products',{{pl.Name}});
 R.callGraph.noSolver=isempty(R.callGraph.solverFunctionsReachable);
 fprintf('PF_CALLGRAPH files=%d solverReachable=[%s]\n',numel(fl),strjoin(R.callGraph.solverFunctionsReachable,','));
 % ---- 6 software dry run of the v2 checks on the accepted soft1 S11 MESH (existing mesh)
 D=load(fullfile(ex,'outputs','g2_lp2b1_s11_v1','run_lp2b1_s11_v1','soft1','S11','MESH.mat'));P=D.crackPolyline;t=D.tipTangent;
 St=g2_trajectory_record('read',fullfile(ex,'outputs','g2_lp2b1_s11_v1','run_lp2b1_s11_v1','soft1','S11','STATE.mat'));
 E2=g2_lp2b2v2_envelope(P(end,:),15,0,C.a3.policy.geometry.centres_mm(1,:),19.05,1);
 [~,X5]=evalc('g2_lp2b2v2_exterior_mesh(P,''ExpectedVertices'',13,''ExpectedTangent'',t,''BottomVertices_mm'',[25.4 482.6],''TopVertices_mm'',254,''SeedSpacing_mm'',0.4,''Envelope'',E2,''CADOnly'',true)');
 X5.summary.channelHalfWidth_mm=0.02;D.exterior=rmfield(X5,intersect(fieldnames(X5),{'geometryModel'}));   % CAD-only exterior record grafted (harness)
 Dz=g2_lp2b2v2_design(P,[1 0 0],C.a3.policy,prm,St.clearanceGeometry.ringPolygons);
 F=jsondecode(fileread(fullfile(ex,'outputs','g2_lp2b2_1_v1','wp0_freeze_v1','S12_CANDIDATES.json')));cs=F.cases.soft1;cs.ring1Parent=St.clearanceGeometry.ringPolygons{1};
 dry=struct('ran',false);
 try
  [~,ck,Rc]=evalc('g2_lp2b2v2_checks(D,P,t,11,[1 0 0],cs,D,C,pr,Dz)');
  fn=fieldnames(ck);v=cellfun(@(x)isequal(x,true),struct2cell(ck));
  dry=struct('ran',true,'checks',numel(fn),'namesEqualReadiness',isequal(sort(fn),sort(cellstr(pr.pilot.checkNames))),'trueCount',nnz(v),'falseChecks',{fn(~v).'}, ...
   'auditError',isfield(Rc,'auditError'),'contractError',isfield(Rc,'contractError'));
  if isfield(Rc,'auditError'),dry.auditErrorText=Rc.auditError;end
  if isfield(Rc,'contractError'),dry.contractErrorText=Rc.contractError;end
 catch ME
  dry.error=[ME.identifier ': ' ME.message];dry.stack=getReport(ME,'basic');
 end
 R.dryRun=dry;fprintf('PF_DRYRUN ran=%d checks=%d names=%d errors=%d/%d\n',dry.ran,getf(dry,'checks'),getf(dry,'namesEqualReadiness'),getf(dry,'auditError'),getf(dry,'contractError'));
 if isfield(dry,'falseChecks'),fprintf('PF_DRYRUN false (S11 harness, not S12 evidence): %s\n',strjoin(dry.falseChecks,', '));end
 % ---- 7 raw export of the accepted soft1 S11 MESH in the pilot-export format (software control of the independent audit script)
 xd=fullfile(od,'s11_export_control');mkdir(xd);IX=struct('file',{},'shape',{},'class',{});
 for f={'X3','T3','X6','T6','upperBankT6','lowerBankT6','qActiveT6Rows','crackPolyline','nodalQ'},IX=ex64(IX,xd,f{1},D.(f{1}));end
 pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
 [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
 IX=ex64(IX,xd,'owner',PM.annulusOf);IX=ex64(IX,xd,'coreLast',D.elementRows.core(end));
 Ms=load(fullfile(ex,'outputs','g2_lp2b1_s11_v1','run_lp2b1_s11_v1','soft1','S11','MESH.mat'));IX=ex64(IX,xd,'seedStationsUL',Ms.exterior.seedStationsUL);
 nB=max(max(D.T3(1:2916,:)));IX=ex64(IX,xd,'refBlockX3',D.X3(1:nB,:));IX=ex64(IX,xd,'refBlockT3',D.T3(1:2916,:));IX=ex64(IX,xd,'refPolyline',D.crackPolyline);
 fid=fopen(fullfile(xd,'RAW_INDEX.json'),'w');fwrite(fid,jsonencode(IX,'PrettyPrint',true),'char');fclose(fid);
 R.meshesGenerated=0;R.physicalSolves=0;
 R.pass=R.pinsOK&&strcmp(R.readinessStatus,'V2_DESIGN_READY_PILOT_NOT_RELEASED')&&nd==76&&ns==36&&eqA&&Tr.passed==19&&R.controlsReplay.sameVerdicts&&R.callGraph.noSolver&& ...
  dry.ran&&dry.namesEqualReadiness&&~dry.auditError&&~dry.contractError;
 fid=fopen(fullfile(od,'PILOT_PREFLIGHT.json'),'w');fwrite(fid,jsonencode(R,'PrettyPrint',true),'char');fclose(fid);
 fprintf('PF_RESULT pass=%d\n',R.pass);
catch ME
 fprintf(2,'PF_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function v=getf(S,f),if isfield(S,f),v=S.(f);else,v=-1;end,end
function IX=ex64(IX,d,name,x)
fid=fopen(fullfile(d,[name '.f64']),'w','l');fwrite(fid,double(x(:)),'float64');fclose(fid);IX(end+1)=struct('file',[name '.f64'],'shape',size(x),'class',class(x));
end
