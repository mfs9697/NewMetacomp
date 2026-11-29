% LP2-B2.1-WP2-R3A software controls of the PROSPECTIVE v2c modules on EXISTING records and a hand-built decomposed geometry
% (no decsg, no geometryFromEdges, NO generateMesh, no FEM; profiled). Not the preregistered mesh experiment.
ex='<repo>';HEAD='8f65d0d214ba777256a4fff47dfd7df58cce62fb';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2c'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','interface_v2c_software_controls');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'SC:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'SC:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;cen=g.centres_mm;R=19.05;r=6.35;
 profile clear;profile('on','-nohistory');
 a3='outputs/g2_lp2a3_paths_v1/run_lp2a3_s9_s11_v1/';b1='outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/';fp=@(x)fullfile(ex,strrep(x,'/',filesep));
 src={'S11_H',[a3 'H/S11/MESH.mat'],[a3 'H/S11/STATE.mat'];'S11_stiff13',[a3 'stiff13/S11/MESH.mat'],[a3 'stiff13/S11/STATE.mat'];
      'S11_soft2',[a3 'soft2/S11/MESH.mat'],[a3 'soft2/S11/STATE.mat'];'S11_soft1',[b1 'soft1/S11/MESH.mat'],[b1 'soft1/S11/STATE.mat']};
 par=struct();for i=1:4,St=g2_trajectory_record('read',fp(src{i,3}));par.(src{i,1})=St.clearanceGeometry.ringPolygons;end
 pmap=@(X6,T6)g2_material_phase_map(X6,T6,cen,r*ones(3,1),R*ones(3,1),struct('onCircleTol_mm',pm.phaseMap.onCircleTolerance_mm,'minGap_mm',pm.phaseMap.minGapToNextT3Vertex_mm,'midsideTol_mm',pm.phaseMap.midsideOnChordTolerance_mm));
 % ---------------- part 1: ring subdivision on a hand-built dl (square plate, ring 1 contour and hole 1 as four quadrant arcs each)
 c1=cen(1,:);q=[0 pi/2 pi 3*pi/2 2*pi];sq=[c1(1)-40 c1(1)+40 c1(2)-40 c1(2)+40];dl=zeros(10,0);
 L=[sq(1) sq(2) sq(3) sq(3);sq(2) sq(2) sq(3) sq(4);sq(2) sq(1) sq(4) sq(4);sq(1) sq(1) sq(4) sq(3)];
 for e=1:4,dl(:,end+1)=[2;L(e,1);L(e,2);L(e,3);L(e,4);1;0;0;0;0];end %#ok<SAGROW>
 for e=1:4,dl(:,end+1)=[1;c1(1)+R*cos(q(e));c1(1)+R*cos(q(e+1));c1(2)+R*sin(q(e));c1(2)+R*sin(q(e+1));2;1;c1(1);c1(2);R];end %#ok<SAGROW>
 for e=1:4,dl(:,end+1)=[1;c1(1)+r*cos(q(e));c1(1)+r*cos(q(e+1));c1(2)+r*sin(q(e));c1(2)+r*sin(q(e+1));0;2;c1(1);c1(2);r];end %#ok<SAGROW>
 P1=par.S11_H{1};Hm=load(fp('outputs/g2_lp2b2_1_v2/pilot_v2b/H/ATTEMPT_ARRAYS.mat'));PMh=pmap(Hm.X6,Hm.T6);P78=Hm.X6(PMh.interfaces(1).vertexNodes,:);
 a=mod(atan2(P1(:,2)-c1(2),P1(:,1)-c1(1)),2*pi);P75=P1(abs(a)>1e-9,:);Rot=@(Q,t)c1+(Q-c1)*[cos(t) sin(t);-sin(t) cos(t)];P76rot=Rot(P1,0.5*pi/180);
 tests={'T1_parentPolygon',P1,true;'T2_H78',P78,false;'T3_missingQuadrantVertex75',P75,false;'T4_rotated76',P76rot,false};
 S1=struct();
 for i=1:size(tests,1)
  try,[dl2,I]=g2_lp2b2v2c_ring_subdivide(dl,c1,R,{tests{i,2}});res=struct('ran',true,'pass',I.pass,'subArcs',I.subArcs,'mismatch_mm',I.decsgBreakpointMismatch_mm,'checks',I.checks,'faceAreas',I.faceAreas_mm2,'columns',size(dl2,2));
  catch ME,res=struct('ran',false,'pass',false,'error',[ME.identifier ': ' ME.message]);end
  res.expectedPass=tests{i,3};res.asExpected=isequal(res.pass,tests{i,3});S1.(tests{i,1})=res;
  fprintf('SC_SUBDIVIDE %s pass=%d expected=%d\n',tests{i,1},res.pass,tests{i,3});
 end
 A2=S1.T1_parentPolygon.faceAreas;S1.T1_parentPolygon.ringFaceVsAnalyticRel=abs(A2(A2(:,1)==2,2)-pi*(R^2-r^2))/(pi*(R^2-r^2));
 % ---------------- part 2: interface check on the four parents, the failed H mesh and synthetic negatives
 S2=struct();
 for i=1:4
  D=load(fp(src{i,2}));PM=pmap(D.X6,D.T6);K=g2_lp2b2v2c_interface_check(D.X6,D.T6,PM,cen,R,par.(src{i,1}));
  S2.(['P_' src{i,1}])=struct('pass',K.pass,'failed',{K.failed},'info',K.info,'expectedPass',true,'asExpected',K.pass);fprintf('SC_CHECK P_%s pass=%d [%s]\n',src{i,1},K.pass,strjoin(K.failed,','));
 end
 K=g2_lp2b2v2c_interface_check(Hm.X6,Hm.T6,PMh,cen,R,par.S11_H);S2.N1_H_S12_78=struct('pass',K.pass,'failed',{K.failed},'info',K.info,'expectedPass',false,'asExpected',~K.pass);
 fprintf('SC_CHECK N1_H_S12_78 pass=%d [%s]\n',K.pass,strjoin(K.failed,','));
 D=load(fp(src{4,2}));PM0=pmap(D.X6,D.T6);v=PM0.interfaces(1).vertexNodes(:);
 for kind={'N2_rotated76_0p5deg','N3_oneVertex1em9mm'}
  X6=D.X6;
  if strcmp(kind{1},'N2_rotated76_0p5deg'),X6(v,:)=Rot(X6(v,:),0.5*pi/180);
  else,j=v(1);t=X6(j,:)-c1;tn=[-t(2),t(1)]/norm(t);X6(j,:)=c1+R*((t+1e-9*tn)/norm(t+1e-9*tn));end
  for e=[1 2 4;2 3 5;3 1 6].',X6(D.T6(:,e(3)),:)=.5*(X6(D.T6(:,e(1)),:)+X6(D.T6(:,e(2)),:));end   % straight T6 midsides
  T3=D.T6(:,1:3);X3=X6(1:max(T3(:)),:);ar=.5*((X3(T3(:,2),1)-X3(T3(:,1),1)).*(X3(T3(:,3),2)-X3(T3(:,1),2))-(X3(T3(:,3),1)-X3(T3(:,1),1)).*(X3(T3(:,2),2)-X3(T3(:,1),2)));
  PM=pmap(X6,D.T6);K=g2_lp2b2v2c_interface_check(X6,D.T6,PM,cen,R,par.S11_soft1);
  inh=struct('phaseMapPass',PM.pass,'chordsPerRing',arrayfun(@(s)size(s.chords,1),PM.interfaces),'ring1CentroidOffset_mm',K.info.centroidOffset_mm(1),'minSignedArea_mm2',min(ar), ...
   'A06_wouldPass',isequal(arrayfun(@(s)size(s.chords,1),PM.interfaces),[76 76 76]),'centroidCriterionWouldPass',K.info.centroidOffset_mm(1)<=1e-6);
  S2.(kind{1})=struct('pass',K.pass,'failed',{K.failed},'info',K.info,'inheritedCriteria',inh,'expectedPass',false,'expectedFailedExactly',{{'I2_parentCoordinates'}}, ...
   'asExpected',~K.pass&&isequal(K.failed,{'I2_parentCoordinates'}));
  fprintf('SC_CHECK %s pass=%d [%s] A06=%d centroid=%d\n',kind{1},K.pass,strjoin(K.failed,','),inh.A06_wouldPass,inh.centroidCriterionWouldPass);
 end
 profile off;p=profile('info');fn={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 calls=struct('generateMesh',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'));
 f1=fieldnames(S1);f2=fieldnames(S2);ae=all(cellfun(@(f)S1.(f).asExpected,f1))&&all(cellfun(@(f)S2.(f).asExpected,f2));
 Rr=struct('head',c,'subdivide',S1,'interfaceCheck',S2,'calls',calls,'allAsExpected',ae,'meshesGenerated',0,'physicalSolves',0,'s12CAD',false);
 Rr.pass=ae&&calls.generateMesh==0&&calls.decsg==0&&calls.geometryFromEdges==0;
 fid=fopen(fullfile(od,'V2C_SOFTWARE_CONTROLS.json'),'w');fwrite(fid,jsonencode(Rr,'PrettyPrint',true),'char');fclose(fid);
 fprintf('SC_RESULT pass=%d allAsExpected=%d generateMesh=%d decsg=%d geometryFromEdges=%d\n',Rr.pass,ae,calls.generateMesh,calls.decsg,calls.geometryFromEdges);
catch ME
 fprintf(2,'SC_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
