% LP2-B2.1-WP2-R3A interface-discretization audit: READ-ONLY export of EXISTING records (no CAD, NO generateMesh, NO FEM).
% For the four accepted S11 parent meshes (H, stiff13, soft2 from LP2-A3; soft1 from LP2-B1-S11) and the failed pilot_v2b/H S12 mesh:
% T3/T6 arrays, the material phase map (interfaces: vertex nodes, chords, inner/outer owners; annulusOf), the parent STATE clearance polygons,
% and the decomposed CAD (dl) where a record holds it. Writes only the fresh folder outputs/g2_lp2b2_1_v2/interface_audit_v2c.
ex='<repo>';HEAD='0b96a51cc36a28367b59945bc2a35e4d7f485a4e';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','interface_audit_v2c');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'IA:Head','Not at the starting commit or not clean.');assert(~isfolder(od),'IA:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
 a3='outputs/g2_lp2a3_paths_v1/run_lp2a3_s9_s11_v1/';b1='outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/';
 src={'S11_H',[a3 'H/S11/MESH.mat'],[a3 'H/S11/STATE.mat'];'S11_stiff13',[a3 'stiff13/S11/MESH.mat'],[a3 'stiff13/S11/STATE.mat'];
      'S11_soft2',[a3 'soft2/S11/MESH.mat'],[a3 'soft2/S11/STATE.mat'];'S11_soft1',[b1 'soft1/S11/MESH.mat'],[b1 'soft1/S11/STATE.mat'];
      'S12_H_pilot','outputs/g2_lp2b2_1_v2/pilot_v2b/H/ATTEMPT_ARRAYS.mat',''};
 fp=@(r)fullfile(ex,strrep(r,'/',filesep));IDX=struct();
 for i=1:size(src,1)
  tag=src{i,1};D=load(fp(src{i,2}));xd=fullfile(od,tag);mkdir(xd);IX=struct('file',{},'shape',{},'class',{});
  for f={'X3','T3','X6','T6','crackPolyline'},IX=ex64(IX,xd,f{1},D.(f{1}));end
  [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
  IX=ex64(IX,xd,'annulusOf',PM.annulusOf);IX=ex64(IX,xd,'phase',PM.phase);
  for h=1:numel(PM.interfaces)
   q=PM.interfaces(h);IX=ex64(IX,xd,sprintf('ring%d_vertexNodes',h),q.vertexNodes);IX=ex64(IX,xd,sprintf('ring%d_chords',h),q.chords);
   IX=ex64(IX,xd,sprintf('ring%d_innerOwner',h),q.innerOwner);IX=ex64(IX,xd,sprintf('ring%d_outerOwner',h),q.outerOwner);IX=ex64(IX,xd,sprintf('ring%d_midside',h),q.midsideNodes);
  end
  info=struct('tag',tag,'mesh',src{i,2},'meshSHA256',lower(g2_sha256_file(fp(src{i,2}))),'phaseMapPass',PM.pass,'phaseMapStage',PM.stage,'phaseMapMessage',PM.message);
  if ~isempty(src{i,3})
   [St,sh]=g2_trajectory_record('read',fp(src{i,3}));info.state=src{i,3};info.stateSHA256=sh;cg=St.clearanceGeometry;
   for h=1:3,IX=ex64(IX,xd,sprintf('stateRing%d',h),cg.ringPolygons{h});IX=ex64(IX,xd,sprintf('stateHole%d',h),cg.holePolygons{h});end
  end
  if isfield(D,'exterior')&&isstruct(D.exterior)&&isfield(D.exterior,'dl'),IX=ex64(IX,xd,'dl',D.exterior.dl);info.dlSource='MESH.exterior.dl';end
  if strcmp(tag,'S12_H_pilot')
   Cd=load(fp('outputs/g2_lp2b2_1_v2/pilot_v2b/H/ATTEMPT_CAD.mat'));if isfield(Cd,'dl'),IX=ex64(IX,xd,'dl',Cd.dl);info.dlSource='ATTEMPT_CAD.mat dl';end
  end
  info.files=IX;IDX.(tag)=info;
  fprintf('IA_EXPORT %s phaseMap=%d %s dl=%d\n',tag,PM.pass,PM.message,isfield(info,'dlSource'));
 end
 IDX.head=c;IDX.meshesGenerated=0;IDX.physicalSolves=0;IDX.cadBuilt=false;
 fid=fopen(fullfile(od,'INTERFACE_EXPORT_INDEX.json'),'w');fwrite(fid,jsonencode(IDX,'PrettyPrint',true),'char');fclose(fid);
 fprintf('IA_DONE\n');
catch ME
 fprintf(2,'IA_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function IX=ex64(IX,d,name,x)
fid=fopen(fullfile(d,[name '.f64']),'w','l');fwrite(fid,double(x(:)),'float64');fclose(fid);IX(end+1)=struct('file',[name '.f64'],'shape',size(x),'class',class(x));
end
