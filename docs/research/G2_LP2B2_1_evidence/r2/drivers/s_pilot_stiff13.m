% LP2-B2.1-WP2-R1 PROSPECTIVE retry driver (v2b) for ONE candidate (stiff13): NOT RUN; requires independent review of the exact v2b readiness commit and a fresh investigator release. NO FEM.
% Exact head and readiness pins are checked; ONE g2_lp2b2v2_pilot call under the MATLAB profiler (actual generateMesh / decsg /
% geometryFromEdges / solver call counts from the profiler, not a counter); then a READ-ONLY raw export for the independent audit.
ex='<repo>';HEAD='d22b0ec7eced1fb9fdd6697de8c50baafa268694';id='stiff13';
RSHA='8187614a69a35eab6dcdcc4ebd9d982ca5addf82720e5da517ae40525d079ef1';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));
outRoot=fullfile(ex,'outputs','g2_lp2b2_1_v2','pilot_v2b');drv=fullfile(outRoot,[id '_driver']);
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'PILOT:Head','Not at the authorized head or not clean.');
 C=g2_lp2b1s11_context('Preflight',false);   % also puts matlab/g2 (g2_sha256_file) on the path (amendment 1: the hash check followed it)
 rf=fullfile(g2d,'lp2b2v2b','G2_LP2B2_1_V2B_READINESS.json');assert(strcmpi(g2_sha256_file(rf),RSHA),'PILOT:Readiness','Readiness record changed.');
 assert(~isfolder(drv),'PILOT:Exists','Driver folder exists.');if ~isfolder(outRoot),mkdir(outRoot);end;mkdir(drv);
 pr=jsondecode(fileread(rf));
 [~,m0]=memory;profile clear;profile('on','-nohistory');t0=tic;err='';
 try
  R=g2_lp2b2v2b_pilot(id,C,pr,outRoot);
 catch ME
  err=[ME.identifier ': ' ME.message];R=struct('pass',false,'stage','EXCEPTION');
 end
 wall=toc(t0);profile off;p=profile('info');[~,m1]=memory;
 fn={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh'};
 sv=0;for s=solver,sv=sv+cnt(['^' s{1} '$']);end
 K=struct('caseId',id,'head',c,'readinessSHA256',lower(RSHA),'exception',err,'pilotPass',R.pass,'pilotStage',R.stage,'wall_s',wall, ...
  'memoryBefore_GiB',m0.PhysicalMemory.Available/2^30,'memoryAfter_GiB',m1.PhysicalMemory.Available/2^30, ...
  'calls',struct('generateMesh',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'),'g2_lp2b2v2_join',cnt('g2_lp2b2v2_join$'), ...
  'g2_lp2b2v2_exterior_mesh',cnt('g2_lp2b2v2_exterior_mesh$'),'solverFunctions',sv),'physicalSolves',sv);
 fid=fopen(fullfile(drv,'PILOT_CALLS.json'),'w');fwrite(fid,jsonencode(K,'PrettyPrint',true),'char');fclose(fid);
 fprintf('PILOT_CALLS %s generateMesh=%d decsg=%d geometryFromEdges=%d join=%d solver=%d wall=%.1fs pass=%d stage=%s %s\n',id,K.calls.generateMesh,K.calls.decsg, ...
  K.calls.geometryFromEdges,K.calls.g2_lp2b2v2_join,sv,wall,R.pass,R.stage,err);
 % ---- read-only raw export for the independent audit
 af=fullfile(outRoot,id,'ATTEMPT_ARRAYS.mat');
 if isfile(af)
  D=load(af);Cd=load(fullfile(outRoot,id,'ATTEMPT_CAD.mat'));xd=fullfile(outRoot,[id '_export']);mkdir(xd);IX=struct('file',{},'shape',{},'class',{});
  for f={'X3','T3','X6','T6','upperBankT6','lowerBankT6','qActiveT6Rows','crackPolyline','nodalQ'},IX=ex64(IX,xd,f{1},D.(f{1}));end
  pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
  [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
  IX=ex64(IX,xd,'owner',PM.annulusOf);IX=ex64(IX,xd,'coreLast',D.elementRows.core(end));
  for f={'upperSeed','lowerSeed','seedStationsUL'},if isfield(Cd,f{1}),IX=ex64(IX,xd,f{1},Cd.(f{1}));end,end
  Rf=load(fullfile(ex,strrep(pr.pilot.reference.path,'/',filesep)));nB=max(max(Rf.T3(1:2916,:)));
  IX=ex64(IX,xd,'refBlockX3',Rf.X3(1:nB,:));IX=ex64(IX,xd,'refBlockT3',Rf.T3(1:2916,:));IX=ex64(IX,xd,'refPolyline',Rf.crackPolyline);
  fid=fopen(fullfile(xd,'RAW_INDEX.json'),'w');fwrite(fid,jsonencode(IX,'PrettyPrint',true),'char');fclose(fid);
  fprintf('PILOT_EXPORT %s files=%d\n',id,numel(IX));
 end
catch ME
 fprintf(2,'PILOT_DRIVER_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function IX=ex64(IX,d,name,x)
fid=fopen(fullfile(d,[name '.f64']),'w','l');fwrite(fid,double(x(:)),'float64');fclose(fid);IX(end+1)=struct('file',[name '.f64'],'shape',size(x),'class',class(x));
end
