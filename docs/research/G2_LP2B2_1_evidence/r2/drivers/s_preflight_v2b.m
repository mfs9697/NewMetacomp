% LP2-B2.1-WP2-R2 renewed pilot PREFLIGHT (no S12 CAD, NO generateMesh, NO FEM). Read-only on records; writes only the fresh folder below.
% 1 reviewed head d22b0ec and clean clone; 2 v2b readiness SHA-256 + status + lp2b2v2b source pins; 3 budget: pilot_v2b absent, pilot_v1/H
% present and empty, historical H used 0 generateMesh; 4 replay of the four-candidate analysis (76 design gates + 36 seed checks) and
% equality with the committed analysis, frozen polylines; 5 replay of the 19 controls; 6 static call graph of g2_lp2b2v2b_pilot: no
% physical-solver function reachable; 7 software dry run of g2_lp2b2v2_checks with the v2b readiness on the ACCEPTED soft1 S11 MESH
% (existing mesh; outcomes not S12 evidence); 8 raw S11 export for the software control of the independent audit.
ex='<repo>';HEAD='d22b0ec7eced1fb9fdd6697de8c50baafa268694';
RSHA='8187614a69a35eab6dcdcc4ebd9d982ca5addf82720e5da517ae40525d079ef1';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));
o2=fullfile(ex,'outputs','g2_lp2b2_1_v2');od=fullfile(o2,'pilot_v2b_preflight','main');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'PF:Head','Not at the reviewed head or not clean.');assert(~isfolder(od),'PF:Exists','Preflight folder exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);
 rf=fullfile(g2d,'lp2b2v2b','G2_LP2B2_1_V2B_READINESS.json');pr=jsondecode(fileread(rf));
 R=struct('head',c,'readinessSHA256',lower(g2_sha256_file(rf)));R.readinessOK=strcmp(R.readinessSHA256,RSHA)&&strcmp(pr.status,'V2B_RECOVERY_READY_PILOT_NOT_RELEASED');
 sp=pr.sourcePins.lp2b2v2bFiles;fn=fieldnames(sp);ok=true;
 for k=1:numel(fn),ok=ok&&strcmpi(g2_sha256_file(fullfile(ex,strrep(sp.(fn{k}).path,'/',filesep))),sp.(fn{k}).sha256);end
 R.lp2b2v2bPins=struct('files',numel(fn),'unchanged',ok);
 hc=jsondecode(fileread(fullfile(o2,'pilot_v1','H_driver','PILOT_CALLS.json')));hd=dir(fullfile(o2,'pilot_v1','H'));
 R.budget=struct('cumulativeMaximum',pr.pilot.meshGenerationBudget.cumulativeMaximum,'consumedInRecord',pr.pilot.meshGenerationBudget.consumed, ...
  'historicalHgenerateMesh',hc.calls.generateMesh,'pilotV2bAbsent',~isfolder(fullfile(o2,'pilot_v2b')),'hGuardPresentEmpty',isfolder(fullfile(o2,'pilot_v1','H'))&&numel(hd)==2);
 R.budget.ok=R.budget.cumulativeMaximum==4&&R.budget.consumedInRecord==0&&R.budget.historicalHgenerateMesh==0&&R.budget.pilotV2bAbsent&&R.budget.hGuardPresentEmpty;
 fprintf('PF_PINS readiness=%d lp2b2v2b %d files unchanged=%d budget ok=%d\n',R.readinessOK,numel(fn),ok,R.budget.ok);
 % ---- 4 analysis replay + frozen polylines
 pa=jsondecode(fileread(fullfile(g2d,'lp2b2v2','G2_LP2B2_1_PREREG_v2a.json')));fz=pr.wp0.freeze;
 [~,Ar]=evalc('g2_lp2b2v2_analysis(C,pa,fullfile(od,''analysis_replay''))');
 A0=jsondecode(fileread(fullfile(o2,'analysis_v2','V2_ANALYSIS.json')));
 nd=0;ns=0;eqA=true;polyOK=strcmpi(g2_sha256_file(fullfile(ex,strrep(fz.record.path,'/',filesep))),fz.record.sha256);
 for id={'H','stiff13','soft2','soft1'}
  a=Ar.cases.(id{1});b=A0.cases.(id{1});nd=nd+nnz(cell2mat(struct2cell(a.design.gates)));ns=ns+nnz(cell2mat(struct2cell(a.seed.checks)));
  eqA=eqA&&isequal(a.design.gates,b.design.gates)&&isequal(a.seed.checks,b.seed.checks)&&a.design.info.envelopeArea_mm2==b.design.info.envelopeArea_mm2&& ...
   a.design.info.crossingToPolylineVertex_mm==b.design.info.crossingToPolylineVertex_mm&&a.seed.minSpacingUpper_mm==b.seed.minSpacingUpper_mm&& ...
   a.seed.minSpacingLower_mm==b.seed.minSpacingLower_mm&&isequal(a.seed.forcedSeeds.upper(:),b.seed.forcedSeeds.upper(:));
  polyOK=polyOK&&strcmpi(g2_sha256_file(fullfile(ex,strrep(fz.polylines.(id{1}).path,'/',filesep))),fz.polylines.(id{1}).sha256);
 end
 R.analysisReplay=struct('designGatesPassed',nd,'seedChecksPassed',ns,'equalToCommitted',eqA,'outcome',Ar.outcome);R.frozenCandidatesUnchanged=polyOK;
 fprintf('PF_ANALYSIS design %d/76 seed %d/36 equal=%d outcome=%s frozen=%d\n',nd,ns,eqA,Ar.outcome,polyOK);
 % ---- 5 controls replay
 prm=pa.wp1.parameters;op=pa.pilot.controls;
 [~,Tr]=evalc('g2_lp2b2v2_tests(C,prm,op,fullfile(od,''controls_replay''))');T0=jsondecode(fileread(fullfile(o2,'controls_v2','LP2B2V2_TESTS.json')));
 R.controlsReplay=struct('passed',Tr.passed,'total',Tr.total,'sameVerdicts',isequal([Tr.tests.pass],[T0.tests.pass]));
 fprintf('PF_CONTROLS %d/%d same=%d\n',Tr.passed,Tr.total,R.controlsReplay.sameVerdicts);
 % ---- 6 static call graph of the v2b pilot
 [fl,pl]=matlab.codetools.requiredFilesAndProducts('g2_lp2b2v2b_pilot');[~,nm]=cellfun(@fileparts,fl,'UniformOutput',false);
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state', ...
  'g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 R.callGraph=struct('files',numel(fl),'solverFunctionsReachable',{intersect(nm,solver)},'includesInit',any(strcmp(nm,'g2_lp2b2v2b_init')),'products',{{pl.Name}});
 R.callGraph.noSolver=isempty(R.callGraph.solverFunctionsReachable);
 fprintf('PF_CALLGRAPH files=%d solverReachable=[%s] init=%d\n',numel(fl),strjoin(R.callGraph.solverFunctionsReachable,','),R.callGraph.includesInit);
 % ---- 7 software dry run of the checks with the v2b readiness on the accepted soft1 S11 MESH (existing mesh)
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
 % ---- 8 raw export of the accepted soft1 S11 MESH in the pilot-export format (software control of the independent audit)
 xd=fullfile(od,'s11_export_control');mkdir(xd);IX=struct('file',{},'shape',{},'class',{});
 for f={'X3','T3','X6','T6','upperBankT6','lowerBankT6','qActiveT6Rows','crackPolyline','nodalQ'},IX=ex64(IX,xd,f{1},D.(f{1}));end
 pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
 [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
 IX=ex64(IX,xd,'owner',PM.annulusOf);IX=ex64(IX,xd,'coreLast',D.elementRows.core(end));
 Ms=load(fullfile(ex,'outputs','g2_lp2b1_s11_v1','run_lp2b1_s11_v1','soft1','S11','MESH.mat'));IX=ex64(IX,xd,'seedStationsUL',Ms.exterior.seedStationsUL);
 nB=max(max(D.T3(1:2916,:)));IX=ex64(IX,xd,'refBlockX3',D.X3(1:nB,:));IX=ex64(IX,xd,'refBlockT3',D.T3(1:2916,:));IX=ex64(IX,xd,'refPolyline',D.crackPolyline);
 fid=fopen(fullfile(xd,'RAW_INDEX.json'),'w');fwrite(fid,jsonencode(IX,'PrettyPrint',true),'char');fclose(fid);
 R.meshesGenerated=0;R.physicalSolves=0;R.s12Geometry=false;
 R.pass=R.readinessOK&&ok&&R.budget.ok&&polyOK&&nd==76&&ns==36&&eqA&&Tr.passed==19&&R.controlsReplay.sameVerdicts&&R.callGraph.noSolver&&R.callGraph.includesInit&& ...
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
