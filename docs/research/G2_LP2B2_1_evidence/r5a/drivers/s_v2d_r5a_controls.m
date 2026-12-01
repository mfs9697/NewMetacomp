% LP2-B2.1-WP2-R5A software qualification of the v2d hole-boundary implementation (NO decsg, NO geometryFromEdges, NO generateMesh, NO FEM;
% profiled). Existing records only.
% 0 static analysis (checkcode) of every v2d source; static call graphs of g2_lp2b2v2d_experiment_e4 and of the evalc-invoked join, exterior,
%   subdivision, checks and hole check (no solver reachable); v2d join graph minus v2c join graph
% 1 g2_lp2b2v2d_circle_subdivide on a hand-built decomposed geometry (one ring 19.05 + one hole 6.35, decsg-style quadrant arcs; hole arcs
%   left face 0 = void, right face 2 = ring face): ring then hole positive; ring equivalence with g2_lp2b2v2c_ring_subdivide_v2 (identical
%   dl); void labels swapped; the E3 156-gon as parent; rotated 152-gon; 151 vertices; duplicate vertex; breakpoint within / outside 1e-12 mm;
%   wrong expected count; hole columns treated as 'ring'; unknown kind
% 2 g2_lp2b2v2d_hole_check on the four S11 parents, the failed H S12 mesh, E1, E2 (positives), E3 (156-gon, negative) and synthetic meshes
%   (same names as the Python controls)
ex='<repo>';HEAD='4f50307eee1216cdb63f217d56041ffe0509e57f';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);c=strtrim(c);fprintf('SOURCE_COMMIT=%s\n',c);
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));addpath(fullfile(g2d,'lp2b2v2c'));addpath(fullfile(g2d,'lp2b2v2d'));
od=fullfile(ex,'outputs','g2_lp2b2_1_v2','v2d_r5a_software_controls');
try
 assert(strcmp(c,HEAD)&&isempty(strtrim(st)),'SC:Head','Not at the authorized head or not clean.');assert(~isfolder(od),'SC:Exists','Output exists.');mkdir(od);
 C=g2_lp2b1s11_context('Preflight',false);pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;cen=g.centres_mm;R=19.05;r=6.35;
 profile clear;profile('on','-nohistory');
 % ---------------- 0 static analysis and call graphs
 fl=dir(fullfile(g2d,'lp2b2v2d','*.m'));S0=struct('checkcode',struct());
 for i=1:numel(fl),m=checkcode(fullfile(fl(i).folder,fl(i).name),'-id');S0.checkcode.(strrep(fl(i).name,'.m',''))=struct('messages',numel(m),'ids',{unique({m.id})},'text',{{m.message}});end
 solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh','g2_wp3_sif_on_mesh','g2_trajectory_run','g2_wp3_one_step','g2_lp1_run','g2_lp2b1s11_run'};
 for e={'g2_lp2b2v2d_experiment_e4','g2_lp2b2v2d_join','g2_lp2b2v2d_exterior_mesh','g2_lp2b2v2d_circle_subdivide','g2_lp2b2v2d_checks','g2_lp2b2v2d_hole_check','g2_lp2b2v2c_join'}
  [f2,~]=matlab.codetools.requiredFilesAndProducts(e{1});[~,nm]=cellfun(@fileparts,f2,'UniformOutput',false);
  S0.callGraph.(e{1})=struct('files',numel(f2),'names',{nm},'solverReachable',{intersect(nm,solver)});
 end
 S0.v2dJoinMinusV2cJoin=setdiff(S0.callGraph.g2_lp2b2v2d_join.names,S0.callGraph.g2_lp2b2v2c_join.names);
 a3='outputs/g2_lp2a3_paths_v1/run_lp2a3_s9_s11_v1/';b1='outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/';fp=@(x)fullfile(ex,strrep(x,'/',filesep));
 src={'S11_H',[a3 'H/S11/MESH.mat'],[a3 'H/S11/STATE.mat'];'S11_stiff13',[a3 'stiff13/S11/MESH.mat'],[a3 'stiff13/S11/STATE.mat'];
      'S11_soft2',[a3 'soft2/S11/MESH.mat'],[a3 'soft2/S11/STATE.mat'];'S11_soft1',[b1 'soft1/S11/MESH.mat'],[b1 'soft1/S11/STATE.mat']};
 par=struct();hpar=struct();for i=1:4,St=g2_trajectory_record('read',fp(src{i,3}));par.(src{i,1})=St.clearanceGeometry.ringPolygons;hpar.(src{i,1})=St.clearanceGeometry.holePolygons;end
 pmap=@(X6,T6)g2_material_phase_map(X6,T6,cen,r*ones(3,1),R*ones(3,1),struct('onCircleTol_mm',pm.phaseMap.onCircleTolerance_mm,'minGap_mm',pm.phaseMap.minGapToNextT3Vertex_mm,'midsideTol_mm',pm.phaseMap.midsideOnChordTolerance_mm));
 % ---------------- 1 subdivision (rings then holes)
 c1=cen(1,:);q=[0 pi/2 pi 3*pi/2 2*pi];sq=[c1(1)-40 c1(1)+40 c1(2)-40 c1(2)+40];dl=zeros(10,0);
 L=[sq(1) sq(2) sq(3) sq(3);sq(2) sq(2) sq(3) sq(4);sq(2) sq(1) sq(4) sq(4);sq(1) sq(1) sq(4) sq(3)];
 for e=1:4,dl(:,end+1)=[2;L(e,1);L(e,2);L(e,3);L(e,4);1;0;0;0;0];end %#ok<SAGROW>
 for e=1:4,dl(:,end+1)=[1;c1(1)+R*cos(q(e));c1(1)+R*cos(q(e+1));c1(2)+R*sin(q(e));c1(2)+R*sin(q(e+1));2;1;c1(1);c1(2);R];end %#ok<SAGROW>
 for e=1:4,dl(:,end+1)=[1;c1(1)+r*cos(q(e));c1(1)+r*cos(q(e+1));c1(2)+r*sin(q(e));c1(2)+r*sin(q(e+1));0;2;c1(1);c1(2);r];end %#ok<SAGROW>
 P1=par.S11_soft1{1};H1=hpar.S11_soft1{1};
 E3a=load(fp('outputs/g2_lp2b2_1_v2/experiment_v2c_e3/E3/ARM_ARRAYS.mat'),'X6','T6');n3e=max(max(E3a.T6(:,1:3)));
 H156=E3a.X6(find(abs(vecnorm(E3a.X6(1:n3e,:)-c1,2,2)-r)<=1e-9),:);
 Rot=@(Q,t)c1+(Q-c1)*[cos(t) sin(t);-sin(t) cos(t)];Hrot=Rot(H1,0.5*pi/180);
 ah=mod(atan2(H1(:,2)-c1(2),H1(:,1)-c1(1)),2*pi);[~,i0]=min(min(ah,2*pi-ah));H151=H1(setdiff(1:152,i0+1),:);Hdup=H1;Hdup(mod(i0,152)+1,:)=H1(i0,:);
 dlW=dl;dlW(4,9)=dlW(4,9)-5e-13;dlW(5,12)=dlW(5,12)-5e-13;   % hole 0-deg breakpoint (start of arc 0-90, end of arc 270-360) y - 5e-13 mm
 dlO=dl;dlO(4,10)=dlO(4,10)+2e-12;dlO(5,9)=dlO(4,10);          % hole 90-deg breakpoint y + 2e-12 mm (loop kept closed)
 dlS=dl;dlS(6:7,9:12)=repmat([2;0],1,4);                        % hole arcs with the void on the wrong side
 T={'S1_ringThenHole',dl,H1,152,'hole',true,{};'S3_holeVoidSwapped',dlS,H1,152,'hole',false,{'sideLabels'};'S4_hole156E3',dl,H156,152,'hole',false,{'parentValid','countExpected'};
    'S5_holeRotated0p5deg',dl,Hrot,152,'hole',false,{'uniqueMatches','countExpected'};'S6_holeMissingVertex151',dl,H151,152,'hole',false,{'parentValid','countExpected'};
    'S7_holeDuplicateVertex',dl,Hdup,152,'hole',false,{'parentValid','countExpected'};'S8_holeBreakpointWithinTol5em13',dlW,H1,152,'hole',true,{};
    'S9_holeBreakpointOutOfTol2em12',dlO,H1,152,'hole',false,{'uniqueMatches','coverageExactlyOnce','countExpected'};'S10_wrongExpectedCount76',dl,H1,76,'hole',false,{'parentValid','countExpected'};
    'S11_holeColumnsAsRingKind',dl,H1,152,'ring',false,{'sideLabels'}};
 S1=struct();
 for i=1:size(T,1)
  try
   [dlr,Ir]=g2_lp2b2v2d_circle_subdivide(T{i,2},c1,R,{P1},76,'ring');
   [dl2,I]=g2_lp2b2v2d_circle_subdivide(dlr,c1,r,{T{i,3}},T{i,4},T{i,5});
   res=struct('ran',true,'ringPass',Ir.pass,'pass',I.pass,'failed',{I.failed},'subArcs',I.subArcs,'mismatch_mm',I.breakpointMismatch_mm,'columns',size(dl2,2),'faceAreas',I.faceAreas_mm2);
   res.asExpected=Ir.pass&&isequal(I.pass,T{i,6})&&(T{i,6}||all(ismember(T{i,7},I.failed)));
   if T{i,6},res.asExpected=res.asExpected&&isempty(I.failed)&&size(dl2,2)==4+76+152&&isequal(I.subArcs,152);end
  catch ME,res=struct('ran',false,'pass',false,'error',[ME.identifier ': ' ME.message],'asExpected',false);end
  res.expectedPass=T{i,6};res.expectedFailedContains=T{i,7};S1.(T{i,1})=res;fprintf('SC_SUBDIVIDE %s pass=%d expected=%d [%s] asExpected=%d\n',T{i,1},res.pass,T{i,6},strjoin(getf(res,'failed',{}),','),res.asExpected);
 end
 [dA,IA]=g2_lp2b2v2c_ring_subdivide_v2(dl,c1,R,{P1});[dB,IB]=g2_lp2b2v2d_circle_subdivide(dl,c1,R,{P1},76,'ring');
 S1.S2_ringEquivalenceWithV2c=struct('pass',IA.pass&&IB.pass,'dlIdentical',isequal(dA,dB),'subArcs',[IA.subArcs IB.subArcs],'asExpected',IA.pass&&IB.pass&&isequal(dA,dB));
 fprintf('SC_SUBDIVIDE S2_ringEquivalenceWithV2c identical=%d\n',isequal(dA,dB));
 try,g2_lp2b2v2d_circle_subdivide(dl,c1,r,{H1},152,'x');S1.S12_unknownKind=struct('ran',true,'asExpected',false);
 catch ME,S1.S12_unknownKind=struct('ran',false,'error',[ME.identifier ': ' ME.message],'asExpected',strcmp(ME.identifier,'G2LP2B2V2D:HOLD_INPUT'));end
 % ---------------- 2 hole check
 S2=struct();
 for i=1:4
  D=load(fp(src{i,2}));PMi=pmap(D.X6,D.T6);K=g2_lp2b2v2d_hole_check(D.X6,D.T6,PMi.annulusOf,cen,r,hpar.(src{i,1}),152);S2.(['P_' src{i,1}])=pack(K,true,{});
 end
 Hm=load(fp('outputs/g2_lp2b2_1_v2/pilot_v2b/H/ATTEMPT_ARRAYS.mat'));PMh=pmap(Hm.X6,Hm.T6);
 S2.P_H_S12_pilot_holes=pack(g2_lp2b2v2d_hole_check(Hm.X6,Hm.T6,PMh.annulusOf,cen,r,hpar.S11_H,152),true,{});
 for a={'E1','E2'}
  Ea=load(fp(['outputs/g2_lp2b2_1_v2/experiment_v2c/' a{1} '/ARM_ARRAYS.mat']),'X6','T6');PMa=pmap(Ea.X6,Ea.T6);
  S2.(['P_' a{1}])=pack(g2_lp2b2v2d_hole_check(Ea.X6,Ea.T6,PMa.annulusOf,cen,r,hpar.S11_soft1,152),true,{});
 end
 PMe=pmap(E3a.X6,E3a.T6);S2.N_E3_156=pack(g2_lp2b2v2d_hole_check(E3a.X6,E3a.T6,PMe.annulusOf,cen,r,hpar.S11_soft1,152),false,{'H1_count152','H2_parentCoordinates'});
 D=load(fp(src{4,2}));PM0=pmap(D.X6,D.T6);own=PM0.annulusOf;HP=hpar.S11_soft1;n3=max(max(D.T6(:,1:3)));
 HPs=HP;HPs{1}=flipud(circshift(HP{1},37,1));S2.P_parentCyclicShiftAndReversed=pack(g2_lp2b2v2d_hole_check(D.X6,D.T6,own,cen,r,HPs,152),true,{});
 v=find(abs(vecnorm(D.X6(1:n3,:)-c1,2,2)-r)<=1e-9);av=mod(atan2(D.X6(v,2)-c1(2),D.X6(v,1)-c1(1)),2*pi);[~,ii]=min(min(av,2*pi-av));j0=v(ii);mids=@(X6)fixmid(X6,D.T6);
 X6=D.X6;X6(j0,2)=X6(j0,2)-5e-13;X6=mids(X6);S2.P_wrapAroundWithinTolerance_5e13=pack(g2_lp2b2v2d_hole_check(X6,D.T6,own,cen,r,HP,152),true,{});
 X6=D.X6;tq=X6(j0,:)-c1;tn=[-tq(2),tq(1)]/norm(tq);q2=tq+2e-12*tn;X6(j0,:)=c1+r*q2/norm(q2);X6=mids(X6);
 S2.N_displaced_2e12=pack(g2_lp2b2v2d_hole_check(X6,D.T6,own,cen,r,HP,152),false,{'H2_parentCoordinates'});
 X6=D.X6;X6(v,:)=Rot(X6(v,:),0.5*pi/180);X6=mids(X6);S2.N_rotated152_0p5deg=pack(g2_lp2b2v2d_hole_check(X6,D.T6,own,cen,r,HP,152),false,{'H2_parentCoordinates'});
 X6=D.X6;X6(v,1)=X6(v,1)+5e-10;X6=mids(X6);S2.N_translated_5e10=pack(g2_lp2b2v2d_hole_check(X6,D.T6,own,cen,r,HP,152),false,{'H2_parentCoordinates'},'contains');
 E=[D.T6(:,[1 2]);D.T6(:,[2 3]);D.T6(:,[3 1])];el=repmat((1:size(D.T6,1)).',3,1);adj=unique(el(ismember(E(:,1),v)&ismember(E(:,2),v)));
 o2=own;o2(adj(1))=0;S2.N_wrongOwner=pack(g2_lp2b2v2d_hole_check(D.X6,D.T6,o2,cen,r,HP,152),false,{'H4_voidSideOwnership'});
 T2=D.T6;e=adj(1);T2(e,[2 3])=D.T6(e,[3 2]);T2(e,[4 6])=D.T6(e,[6 4]);S2.N_wrongOrientationAdjacent=pack(g2_lp2b2v2d_hole_check(D.X6,T2,own,cen,r,HP,152),false,{'H4_voidSideOwnership'});
 X6=D.X6;jm=v(6);X6(jm,:)=c1+(X6(jm,:)-c1)*(1-1e-6/r);X6=mids(X6);S2.N_missingChord=pack(g2_lp2b2v2d_hole_check(X6,D.T6,own,cen,r,HP,152),false,{'H1_count152'},'contains');
 keep=true(size(D.T6,1),1);keep(adj(2))=false;S2.N_deletedAdjacentElement=pack(g2_lp2b2v2d_hole_check(D.X6,D.T6(keep,:),own(keep),cen,r,HP,152),false,{'H1_count152'},'contains');
 E6=[D.T6(adj,[1 2 4]);D.T6(adj,[2 3 5]);D.T6(adj,[3 1 6])];vs=ismember(E6(:,1),v)~=ismember(E6(:,2),v);mx=E6(find(vs,1),3);
 X6=D.X6;tq=X6(mx,:)-c1;X6(mx,:)=c1+r*tq/norm(tq);S2.N_extraOnCircleNode=pack(g2_lp2b2v2d_hole_check(X6,D.T6,own,cen,r,HP,152),false,{'H3_noUncontrolledNodes'});
 [~,o]=sort(av);Ls=v(o);ia=Ls(1);ib=Ls(51);ic=Ls(101);nn=size(D.X6,1);X6=[D.X6;.5*(D.X6(ia,:)+D.X6(ib,:));.5*(D.X6(ib,:)+D.X6(ic,:));.5*(D.X6(ic,:)+D.X6(ia,:))];
 S2.N_elementInsideHole=pack(g2_lp2b2v2d_hole_check(X6,[D.T6;ia ib ic nn+1 nn+2 nn+3],[own(:);1],cen,r,HP,152),false,{'H3_noUncontrolledNodes','H4_voidSideOwnership'},'contains');
 profile off;p=profile('info');fn={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 calls=struct('generateMesh',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'),'exteriorEngines',cnt('exterior_mesh$'),'joins',cnt('_join$'));
 f1=fieldnames(S1);f2=fieldnames(S2);
 ae=all(cellfun(@(f)S1.(f).asExpected,f1))&&all(cellfun(@(f)S2.(f).asExpected,f2));
 cc=struct2cell(S0.checkcode);ccMsgs=sum(cellfun(@(s)s.messages,cc));
 noSolver=all(cellfun(@(e)isempty(S0.callGraph.(e).solverReachable),fieldnames(S0.callGraph)));
 Rr=struct('head',c,'static',S0,'subdivide',S1,'holeCheck',S2,'calls',calls,'allAsExpected',ae,'checkcodeMessages',ccMsgs,'callGraphNoSolver',noSolver, ...
  'meshesGenerated',0,'cadBuilds',0,'physicalSolves',0);
 Rr.pass=ae&&noSolver&&calls.generateMesh==0&&calls.decsg==0&&calls.geometryFromEdges==0&&calls.exteriorEngines==0&&calls.joins==0;
 fid=fopen(fullfile(od,'V2D_R5A_SOFTWARE_CONTROLS.json'),'w');fwrite(fid,jsonencode(Rr,'PrettyPrint',true),'char');fclose(fid);
 fprintf('SC_RESULT pass=%d allAsExpected=%d checkcodeMessages=%d noSolver=%d generateMesh=%d decsg=%d geometryFromEdges=%d exterior=%d join=%d\n',Rr.pass,ae,ccMsgs,noSolver, ...
  calls.generateMesh,calls.decsg,calls.geometryFromEdges,calls.exteriorEngines,calls.joins);
 fprintf('SC_V2D_JOIN_MINUS_V2C_JOIN %s\n',strjoin(S0.v2dJoinMinusV2cJoin,', '));
 for f=f2.',fprintf('SC_HOLECHECK %s pass=%d [%s] asExpected=%d\n',f{1},S2.(f{1}).pass,strjoin(getf(S2.(f{1}),'failed',{}),','),S2.(f{1}).asExpected);end
catch ME
 fprintf(2,'SC_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function X6=fixmid(X6,T6),for e=[1 2 4;2 3 5;3 1 6].',X6(T6(:,e(3)),:)=.5*(X6(T6(:,e(1)),:)+X6(T6(:,e(2)),:));end,end
function v=getf(S,f,d),if isfield(S,f),v=S.(f);else,v=d;end,end
function s=pack(K,expPass,expFailed,mode)
if nargin<4,mode='exact';end
s=struct('pass',K.pass,'failed',{K.failed},'info',K.info,'expectedPass',expPass,'expectedFailed',{expFailed},'mode',mode);
if strcmp(mode,'exact'),s.asExpected=K.pass==expPass&&isempty(setxor(K.failed,expFailed));else,s.asExpected=K.pass==expPass&&all(ismember(expFailed,K.failed));end
end
