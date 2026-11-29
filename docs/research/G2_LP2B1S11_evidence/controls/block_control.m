% LP2-B1-S11 pre-registration control of g2_lp2b1s11_block on ACCEPTED meshes (read-only, zero FEM, no mesh generation)
R='<repo>';W='<worktree>';
out='<scratch>\lp2b1s11\pre\BLOCK_CONTROL.json';
assert(~isfile(out));
addpath(fullfile(R,'matlab','g2'));addpath(fullfile(R,'matlab','g2','lp2b1eq'));addpath(fullfile(W,'matlab','g2','lp2b1s11'));
f10=fullfile(R,'outputs','g2_lp2b1_s10_v1','run_lp2b1_s10_v1','soft1','S10','MESH.mat');
f9=fullfile(R,'outputs','g2_lp2a3_paths_v1','run_lp2a3_s9_s11_v1','soft1','S9','MESH.mat');
h10=lower(g2_sha256_file(f10));h9=lower(g2_sha256_file(f9));
assert(strcmp(h10,'25de8c89aa60f0e6845540abfccf9e5e537accf0c7d7022404d401564264e481')&&strcmp(h9,'5afd6e8199ca797ced1a73ba7584c29334abdad7d2413d1bc39a2e0385d1eae0'));
M10=load(f10);M9=load(f9);
disp(fieldnames(M10).');disp(fieldnames(M9).');
if isfield(M10,'mesh'),M10=M10.mesh;end;if isfield(M9,'mesh'),M9=M9.mesh;end
tol=struct('rigid_mm',1e-9,'analytic_mm',1e-12,'innerRing_mm',1e-8,'q_abs',1e-14,'node_mm',1e-9,'nearTip_mm',3.3);
O=struct();
O.pos_S10_vs_S9=g2_lp2b1s11_block(M10,M9,tol);
O.pos_S9_vs_S10=g2_lp2b1s11_block(M9,M10,tol);
% rigid motion of S10 (rotation 17 deg about (100,50) + translation): must pass against S10 itself
th=17*pi/180;Rm=[cos(th) -sin(th);sin(th) cos(th)];o=[100 50];rot=@(X)(X-o)*Rm.'+o+[3 -2];
Mr=M10;Mr.X3=rot(M10.X3);Mr.X6=rot(M10.X6);Mr.crackPolyline=rot(M10.crackPolyline);
if isfield(Mr,'tipTangent'),Mr.tipTangent=M10.tipTangent*Rm.';end
O.pos_rotatedS10_vs_S10=g2_lp2b1s11_block(Mr,M10,tol);
% negative controls (each must fail the named check)
N=M10;k=200;N.X3(k,:)=N.X3(k,:)+1e-7;N.X6(k,:)=N.X6(k,:)+1e-7;O.neg_kernelNodeMoved=g2_lp2b1s11_block(N,M9,tol);
N=M10;N.T3([10 11],:)=N.T3([11 10],:);N.T6([10 11],:)=N.T6([11 10],:);O.neg_blockRowsSwapped=g2_lp2b1s11_block(N,M9,tol);
N=M10;iq=find(N.nodalQ>0&N.nodalQ<1,1);N.nodalQ(iq)=N.nodalQ(iq)+1e-12;O.neg_nodalQ=g2_lp2b1s11_block(N,M9,tol);
N=M10;N.qActiveT6Rows=N.qActiveT6Rows(1:end-1);O.neg_qRows=g2_lp2b1s11_block(N,M9,tol);
N=M10;j=find(N.lowerBankT6~=N.physicalTipNode,1);ju=N.lowerBankT6(j);B0=g2_lp2b1eq_banks(M10,1e-9);
jj=find(B0.lo==ju);N.lowerBankT6(j)=B0.up(jj);O.neg_bankPairMerged=g2_lp2b1s11_block(N,M9,tol);
nU=O.pos_S10_vs_S9.info.kernelNodes;N=M10;N.X3(nU+5,:)=N.X3(nU+5,:)+[1e-10 0];N.X6(nU+5,:)=N.X3(nU+5,:);O.neg_collarOuter=g2_lp2b1s11_block(N,M9,tol);
S=struct();fn=fieldnames(O);
for i=1:numel(fn),S.(fn{i})=struct('pass',O.(fn{i}).pass,'passed',O.(fn{i}).passed,'total',O.(fn{i}).total,'failed',{O.(fn{i}).failed},'info',O.(fn{i}).info);
 fprintf('%-28s pass=%d %d/%d failed=%s\n',fn{i},O.(fn{i}).pass,O.(fn{i}).passed,O.(fn{i}).total,strjoin(O.(fn{i}).failed,','));end
S.inputs=struct('S10MESH',h10,'S9MESH',h9,'tol',tol);
fid=fopen(out,'w');fwrite(fid,jsonencode(S,'PrettyPrint',true),'char');fclose(fid);
disp(O.pos_S10_vs_S9.info);
