% LP2-B2.1-WP2-R3B software qualification of the v2c implementation (NO decsg, NO geometryFromEdges, NO generateMesh, NO FEM; profiled).
% 0 static analysis (checkcode) of every v2c source; static call graphs of g2_lp2b2v2c_pilot and g2_lp2b2v2c_experiment (no solver reachable)
% 1 g2_lp2b2v2c_ring_subdivide_v2 on a hand-built decomposed geometry: positive, wrap-around and perturbed-breakpoint positives within
%   1e-12 mm, out-of-tolerance breakpoint, 78 / 75 vertices, rotated 76-gon, duplicate parent vertex, nonunique correspondence; the R3A v1
%   function on the wrap-around case (documents the corrected defect)
% 2 g2_lp2b2v2c_interface_check_v2 on the four S11 parents, the failed H S12 mesh and synthetic meshes: within-tolerance wrap-around
%   positive, displaced (2e-12 mm), rotated 76-gon, wrong owner, missing chord, extra on-circle node; the R3A v1 check on the wrap-around case
ex='<repo>';HEAD='6f4dbb4863ee314ada464052d2235ea2c93a95df';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));addpath(fullfile(g2d,'lp2b2v2c'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','v2c_r3b_software_controls_run2');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'SC:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'SC:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;cen=g.centres_mm;R=19.05;r=6.35;
 profile clear;profile('on','-nohistory');
 % ---------------- 0 static analysis and call graphs
 fl=dir(fullfile(g2d,'lp2b2v2c','*.m'));S0=struct('checkcode',struct());
 for i=1:numel(fl),m=checkcode(fullfile(fl(i).folder,fl(i).name),'-id');S0.checkcode.(strrep(fl(i).name,'.m',''))=struct('messages',numel(m),'ids',{unique({m.id})},'text',{{m.message}});end
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 for e={'g2_lp2b2v2c_pilot','g2_lp2b2v2c_experiment'}
  [f2,~]=matlab.codetools.requiredFilesAndProducts(e{1});[~,nm]=cellfun(@fileparts,f2,'UniformOutput',false);
  S0.callGraph.(e{1})=struct('files',numel(f2),'solverReachable',{intersect(nm,solver)},'includes',{nm(startsWith(nm,'g2_lp2b2v2c'))});
 end
 a3='outputs/g2_lp2a3_paths_v1/run_lp2a3_s9_s11_v1/';b1='outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/';fp=@(x)fullfile(ex,strrep(x,'/',filesep));
 src={'S11_H',[a3 'H/S11/MESH.mat'],[a3 'H/S11/STATE.mat'];'S11_stiff13',[a3 'stiff13/S11/MESH.mat'],[a3 'stiff13/S11/STATE.mat'];
      'S11_soft2',[a3 'soft2/S11/MESH.mat'],[a3 'soft2/S11/STATE.mat'];'S11_soft1',[b1 'soft1/S11/MESH.mat'],[b1 'soft1/S11/STATE.mat']};
 par=struct();for i=1:4,St=g2_trajectory_record('read',fp(src{i,3}));par.(src{i,1})=St.clearanceGeometry.ringPolygons;end
 pmap=@(X6,T6)g2_material_phase_map(X6,T6,cen,r*ones(3,1),R*ones(3,1),struct('onCircleTol_mm',pm.phaseMap.onCircleTolerance_mm,'minGap_mm',pm.phaseMap.minGapToNextT3Vertex_mm,'midsideTol_mm',pm.phaseMap.midsideOnChordTolerance_mm));
 % ---------------- 1 subdivision
 c1=cen(1,:);q=[0 pi/2 pi 3*pi/2 2*pi];sq=[c1(1)-40 c1(1)+40 c1(2)-40 c1(2)+40];dl=zeros(10,0);
 L=[sq(1) sq(2) sq(3) sq(3);sq(2) sq(2) sq(3) sq(4);sq(2) sq(1) sq(4) sq(4);sq(1) sq(1) sq(4) sq(3)];
 for e=1:4,dl(:,end+1)=[2;L(e,1);L(e,2);L(e,3);L(e,4);1;0;0;0;0];end %#ok<SAGROW>
 for e=1:4,dl(:,end+1)=[1;c1(1)+R*cos(q(e));c1(1)+R*cos(q(e+1));c1(2)+R*sin(q(e));c1(2)+R*sin(q(e+1));2;1;c1(1);c1(2);R];end %#ok<SAGROW>
 for e=1:4,dl(:,end+1)=[1;c1(1)+r*cos(q(e));c1(1)+r*cos(q(e+1));c1(2)+r*sin(q(e));c1(2)+r*sin(q(e+1));0;2;c1(1);c1(2);r];end %#ok<SAGROW>
 P1=par.S11_soft1{1};Hm=load(fp('outputs/g2_lp2b2_1_v2/pilot_v2b/H/ATTEMPT_ARRAYS.mat'));PMh=pmap(Hm.X6,Hm.T6);P78=Hm.X6(PMh.interfaces(1).vertexNodes,:);
 a=mod(atan2(P1(:,2)-c1(2),P1(:,1)-c1(1)),2*pi);[~,i0]=min(min(a,2*pi-a));[~,i90]=min(abs(a-pi/2));P75=P1(setdiff(1:76,i0),:);
 Rot=@(Q,t)c1+(Q-c1)*[cos(t) sin(t);-sin(t) cos(t)];P76rot=Rot(P1,0.5*pi/180);
 dlW=dl;dlW(4,5)=dlW(4,5)-5e-13;dlW(5,8)=dlW(5,8)-5e-13;   % 0-deg breakpoint (start of arc 0-90, end of arc 270-360) y - 5e-13 mm
 dlP=dl;pert=[3e-13 -2e-13;-3e-13 1e-13;2e-13 2e-13;-1e-13 -3e-13];
 for e=1:4,j=4+e;jn=4+mod(e,4)+1;dlP([2 4],j)=dlP([2 4],j)+pert(e,:).';dlP([3 5],jn-0)=dlP([3 5],jn-0);end
 for e=1:4,j=4+e;jp=4+mod(e-2,4)+1;dlP([3 5],jp)=dlP([2 4],j);end   % keep the loop closed at the perturbed breakpoints
 dlO=dl;tn=[0 1];dlO(2,6)=dlO(2,6)+2e-12*tn(1);dlO(4,6)=dlO(4,6)+2e-12*tn(2);dlO(3,5)=dlO(2,6);dlO(5,5)=dlO(4,6);   % 90-deg breakpoint 2e-12 mm off
 Pdup=P1;Pdup(mod(i0,76)+1,:)=P1(i0,:);Pnu=P1;j=mod(i90,76)+1;Pnu(j,:)=P1(i90,:)+[5e-13 0];
 W1=P1;W1(i0,2)=W1(i0,2)-5e-13;   % parent whose 0-deg vertex itself lies just below the cut (wrap of the parent order)
 T={'S1_parent',dl,P1,true;'S2_H78',dl,P78,false;'S3_missingVertex75',dl,P75,false;'S4_rotated76',dl,P76rot,false; ...
    'S5_wrapBreakpointWithinTol',dlW,P1,true;'S6_perturbedBreakpointsWithinTol',dlP,P1,true;'S7_breakpointOutOfTol2em12',dlO,P1,false; ...
    'S8_duplicateParentVertex',dl,Pdup,false;'S9_nonuniqueCorrespondence',dl,Pnu,false;'S10_parentWrapBelowCut',dlW,W1,true};
 S1=struct();
 for i=1:size(T,1)
  try,[dl2,I]=g2_lp2b2v2c_ring_subdivide_v2(T{i,2},c1,R,{T{i,3}});res=struct('ran',true,'pass',I.pass,'failed',{I.failed},'subArcs',I.subArcs,'mismatch_mm',I.breakpointMismatch_mm,'columns',size(dl2,2),'faceAreas',I.faceAreas_mm2);
  catch ME,res=struct('ran',false,'pass',false,'error',[ME.identifier ': ' ME.message]);end
  res.expectedPass=T{i,4};res.asExpected=isequal(res.pass,T{i,4});S1.(T{i,1})=res;fprintf('SC_SUBDIVIDE_V2 %s pass=%d expected=%d [%s]\n',T{i,1},res.pass,T{i,4},strjoin(getf(res,'failed',{}),','));
 end
 try,[dlv1,Iv1]=g2_lp2b2v2c_ring_subdivide(dlW,c1,R,{P1});E0=[dlv1(2,:);dlv1(4,:)].';E1=[dlv1(3,:);dlv1(5,:)].';ring=dlv1(1,:)==1&dlv1(10,:)==R;
  S1.R3A_v1_onWrapBreakpoint=struct('pass',Iv1.pass,'subArcs',Iv1.subArcs,'minSubArcChord_mm',min(vecnorm(E1(ring,:)-E0(ring,:),2,2)),'note','informative: documents the corrected angular-inclusion defect');
 catch ME,S1.R3A_v1_onWrapBreakpoint=struct('error',[ME.identifier ': ' ME.message]);end
 % ---------------- 2 interface check v2
 S2=struct();
 for i=1:4
  D=load(fp(src{i,2}));K=g2_lp2b2v2c_interface_check_v2(D.X6,D.T6,pmap(D.X6,D.T6),cen,R,par.(src{i,1}));S2.(['P_' src{i,1}])=pack(K,true,{});
 end
 K=g2_lp2b2v2c_interface_check_v2(Hm.X6,Hm.T6,PMh,cen,R,par.S11_H);S2.N1_H_S12_78=pack(K,false,{'I1_count76','I2_parentCoordinates'},'contains');
 D=load(fp(src{4,2}));PM0=pmap(D.X6,D.T6);v=PM0.interfaces(1).vertexNodes(:);av=mod(atan2(D.X6(v,2)-c1(2),D.X6(v,1)-c1(1)),2*pi);[~,ii]=min(min(av,2*pi-av));j0=v(ii);
 mids=@(X6)fixmid(X6,D.T6);
 X6=D.X6;X6(j0,2)=X6(j0,2)-5e-13;X6=mids(X6);K=g2_lp2b2v2c_interface_check_v2(X6,D.T6,pmap(X6,D.T6),cen,R,par.S11_soft1);S2.P_wrapAroundWithinTolerance_5e13=pack(K,true,{});
 Kv1=g2_lp2b2v2c_interface_check(X6,D.T6,pmap(X6,D.T6),cen,R,par.S11_soft1);S2.R3A_v1_onWrapAround=struct('pass',Kv1.pass,'failed',{Kv1.failed},'note','informative: documents the corrected angle-sort defect');
 X6=D.X6;tq=X6(j0,:)-c1;tn=[-tq(2),tq(1)]/norm(tq);q2=tq+2e-12*tn;X6(j0,:)=c1+R*q2/norm(q2);X6=mids(X6);
 K=g2_lp2b2v2c_interface_check_v2(X6,D.T6,pmap(X6,D.T6),cen,R,par.S11_soft1);S2.N_displaced_2e12=pack(K,false,{'I2_parentCoordinates'});
 X6=D.X6;X6(v,:)=Rot(X6(v,:),0.5*pi/180);X6=mids(X6);K=g2_lp2b2v2c_interface_check_v2(X6,D.T6,pmap(X6,D.T6),cen,R,par.S11_soft1);S2.N_rotated76=pack(K,false,{'I2_parentCoordinates'});
 PMw=PM0;PMw.annulusOf(PM0.interfaces(1).innerOwner(1))=0;K=g2_lp2b2v2c_interface_check_v2(D.X6,D.T6,PMw,cen,R,par.S11_soft1);S2.N_wrongOwner=pack(K,false,{'I4_ownershipSides'});
 X6=D.X6;jm=v(6);X6(jm,:)=c1+(X6(jm,:)-c1)*(1-1e-6/R);X6=mids(X6);
 try,K=g2_lp2b2v2c_interface_check_v2(X6,D.T6,pmap(X6,D.T6),cen,R,par.S11_soft1);S2.N_missingChord=pack(K,false,{'I1_count76'},'contains');
 catch ME,S2.N_missingChord=struct('pass',false,'error',[ME.identifier ': ' ME.message],'asExpected',false);end
 E3=[D.T6(:,[1 2 4]);D.T6(:,[2 3 5]);D.T6(:,[3 1 6])];vs=ismember(E3(:,1),v)~=ismember(E3(:,2),v);mx=E3(find(vs,1),3);
 X6=D.X6;tq=X6(mx,:)-c1;X6(mx,:)=c1+R*tq/norm(tq);K=g2_lp2b2v2c_interface_check_v2(X6,D.T6,PM0,cen,R,par.S11_soft1);S2.N_extraOnCircleNode=pack(K,false,{'I3_noUncontrolledNodes'});
 profile off;p=profile('info');fn={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 calls=struct('generateMesh',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'),'exteriorEngines',cnt('exterior_mesh$'),'joins',cnt('_join$'));
 f1=fieldnames(S1);f1=f1(startsWith(f1,'S'));f2=fieldnames(S2);f2=f2(startsWith(f2,{'P_','N'}));
 ae=all(cellfun(@(f)S1.(f).asExpected,f1))&&all(cellfun(@(f)S2.(f).asExpected,f2));
 cc=struct2cell(S0.checkcode);ccMsgs=sum(cellfun(@(s)s.messages,cc));
 noSolver=all(cellfun(@(e)isempty(S0.callGraph.(e).solverReachable),fieldnames(S0.callGraph)));
 Rr=struct('head',c,'static',S0,'subdivideV2',S1,'interfaceCheckV2',S2,'calls',calls,'allAsExpected',ae,'checkcodeMessages',ccMsgs,'callGraphNoSolver',noSolver, ...
  'meshesGenerated',0,'cadBuilds',0,'physicalSolves',0);
 Rr.pass=ae&&noSolver&&calls.generateMesh==0&&calls.decsg==0&&calls.geometryFromEdges==0&&calls.exteriorEngines==0&&calls.joins==0;
 fid=fopen(fullfile(od,'V2C_R3B_SOFTWARE_CONTROLS.json'),'w');fwrite(fid,jsonencode(Rr,'PrettyPrint',true),'char');fclose(fid);
 fprintf('SC_RESULT pass=%d allAsExpected=%d checkcodeMessages=%d noSolver=%d generateMesh=%d decsg=%d geometryFromEdges=%d exterior=%d join=%d\n',Rr.pass,ae,ccMsgs,noSolver, ...
  calls.generateMesh,calls.decsg,calls.geometryFromEdges,calls.exteriorEngines,calls.joins);
 for f=f2.',fprintf('SC_CHECK_V2 %s pass=%d [%s] asExpected=%d\n',f{1},S2.(f{1}).pass,strjoin(getf(S2.(f{1}),'failed',{}),','),S2.(f{1}).asExpected);end
catch ME
 fprintf(2,'SC_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function X6=fixmid(X6,T6),for e=[1 2 4;2 3 5;3 1 6].',X6(T6(:,e(3)),:)=.5*(X6(T6(:,e(1)),:)+X6(T6(:,e(2)),:));end,end
function v=getf(S,f,d),if isfield(S,f),v=S.(f);else,v=d;end,end
function s=pack(K,expPass,expFailed,mode)
if nargin<4,mode='exact';end
s=struct('pass',K.pass,'failed',{K.failed},'info',K.info,'expectedPass',expPass,'expectedFailed',{expFailed},'mode',mode);
if strcmp(mode,'exact'),s.asExpected=K.pass==expPass&&isequal(sort(K.failed),sort(expFailed));else,s.asExpected=K.pass==expPass&&all(ismember(expFailed,K.failed));end
end
