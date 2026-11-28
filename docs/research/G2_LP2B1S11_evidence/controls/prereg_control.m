% LP2-B1-S11 pre-commit control (zero FEM, NO mesh generation): S10 context token, WP0 target qualification, and the
% 40-check pipeline g2_lp2b1s11_checks on the ACCEPTED S10 MESH (Ref = accepted LP2-A3 soft1 S9 MESH).
R='<repo>';W='<worktree>';
out='<scratch>\lp2b1s11\pre\PREREG_CONTROL.json';
assert(~isfile(out));
addpath(fullfile(R,'matlab','g2','lp2b1s10'));C10=g2_lp2b1s10_context('Preflight',false);addpath(fullfile(W,'matlab','g2','lp2b1s11'));
pr=jsondecode(fileread(fullfile(W,'matlab','g2','lp2b1s11','G2_LP2B1S11_PREREG_v1.json')));
O=struct();O.tokenEqual=strcmp(C10.token,pr.parent.s10Token);fprintf('TOKEN_EQUAL=%d\n',O.tokenEqual);
Tq=g2_lp2b1s11_target(struct('repo',R,'policy',pr,'a3',C10.a3));
O.target=struct('pass',Tq.pass,'checks',Tq.checks,'failed',{Tq.failed},'info',Tq.info);
fprintf('TARGET pass=%d failed=%s\n',Tq.pass,strjoin(Tq.failed,','));disp(Tq.checks);disp(Tq.info.forecast);disp(Tq.info.nominal);disp(Tq.info.mts);
d10=fullfile(R,'outputs','g2_lp2b1_s10_v1','run_lp2b1_s10_v1','soft1','S10');d9=fullfile(R,'outputs','g2_lp2a3_paths_v1','run_lp2a3_s9_s11_v1','soft1','S9');
M10=load(fullfile(d10,'MESH.mat'));M9=load(fullfile(d9,'MESH.mat'));
[S10,~,o1]=g2_trajectory_record('read',fullfile(d10,'STATE.mat'));[S9,~,o2]=g2_trajectory_record('read',fullfile(d9,'STATE.mat'));assert(o1&&o2);
addpath(fullfile(R,'matlab','g2','vendor_p010_a14d8872'),'-begin');
[ck,Rc]=g2_lp2b1s11_checks(M10,S10.polyline_mm,S10.tangent,10,[1 0 0],S9.clearanceGeometry,M9,C10.a3,pr);
v=cellfun(@(x)isequal(x,true),struct2cell(ck));fn=fieldnames(ck);
O.s10Checks=struct('passed',nnz(v),'total',numel(v),'failed',{fn(~v).'},'namesEqualPrereg',isequal(sort(fn),sort(cellstr(pr.wp1.checkNames))),'checks',ck, ...
 'independent',Rc.independent,'block',Rc.block,'phase',Rc.phase,'audit',Rc.audit);
fprintf('S10_CHECKS %d/%d names=%d failed=%s\n',nnz(v),numel(v),O.s10Checks.namesEqualPrereg,strjoin(fn(~v),','));
% the phase owner from the checks must equal the accepted S10 PHASE record owner
[Ph,~,o3]=g2_trajectory_record('read',fullfile(d10,'PHASE.mat'));O.ownerEqualsS10Phase=o3&&isequal(Rc.ownerRing(:),Ph.owner(:));fprintf('OWNER_EQUAL=%d\n',O.ownerEqualsS10Phase);
fid=fopen(out,'w');fwrite(fid,jsonencode(O,'PrettyPrint',true),'char');fclose(fid);
