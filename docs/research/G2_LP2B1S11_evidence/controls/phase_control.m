% LP2-B1-S11 control of g2_lp2b1s11_phase on the accepted S10 MESH/PHASE and the A3 soft1 S9 MESH/PHASE (read-only)
R='<repo>';W='<worktree>';
out='<scratch>\lp2b1s11\pre\PHASE_CONTROL.json';
assert(~isfile(out));addpath(fullfile(R,'matlab','g2'));addpath(fullfile(W,'matlab','g2','lp2b1s11'));
geo=struct('centres_mm',[152.4 69.85;152.4 120.65;152.4 171.45],'holeR_mm',6.35,'ringR_mm',19.05,'plate_mm',[508 203.2]);
d10=fullfile(R,'outputs','g2_lp2b1_s10_v1','run_lp2b1_s10_v1','soft1','S10');d9=fullfile(R,'outputs','g2_lp2a3_paths_v1','run_lp2a3_s9_s11_v1','soft1','S9');
O=struct();
for c={{'S10',d10},{'S9',d9}}
 dd=c{1}{2};M=load(fullfile(dd,'MESH.mat'));[Ph,~,ok]=g2_trajectory_record('read',fullfile(dd,'PHASE.mat'));assert(ok);
 disp(fieldnames(Ph).');
 A=g2_lp2b1s11_phase(M,Ph.owner,[1 0 0],geo,1e-10);O.(c{1}{1})=A;
 fprintf('%s pass=%d failed=%s total=%.12f exp=%.12f active=%.12f labelsMatch=%d\n',c{1}{1},A.pass,strjoin(A.failed,','),A.info.totalArea_mm2,A.info.expectedTotalArea_mm2,A.info.activeArea_mm2, ...
  isequal(Ph.labels(:),1+double(ismember(Ph.owner(:),1))));
 disp(A.info.ringArea_mm2-(A.info.ringPolygonArea_mm2-A.info.holePolygonArea_mm2));disp(A.info.counts);
end
N=load(fullfile(d10,'MESH.mat'));[Ph,~,~]=g2_trajectory_record('read',fullfile(d10,'PHASE.mat'));ow=Ph.owner;k=find(ow==1,1);ow(k)=0;
O.neg_ownerFlip=g2_lp2b1s11_phase(N,ow,[1 0 0],geo,1e-10);fprintf('neg_ownerFlip pass=%d failed=%s\n',O.neg_ownerFlip.pass,strjoin(O.neg_ownerFlip.failed,','));
fid=fopen(out,'w');fwrite(fid,jsonencode(O,'PrettyPrint',true),'char');fclose(fid);
