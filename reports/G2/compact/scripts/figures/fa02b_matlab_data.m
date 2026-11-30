function fa02b_matlab_data(execRepo,g1Dir,outDir)
%FA02B_MATLAB_DATA  Plotting tables for figures 5 and 9 from SAVED meshes and SAVED displacement fields only.
%
%  fa02b_matlab_data(execRepo,g1Dir,outDir)
%   execRepo  folder that contains matlab/g2 of PR #72 (923ef406...) and the execution-clone outputs/ folder
%   g1Dir     folder of scripts/g2/m5/g1 at PR #72 (g1_field_analysis.m, unchanged)
%   outDir    new folder for the tables (must not exist)
% No boundary-value problem is solved and no mesh is generated:
%  fig 5  loads outputs/g2_lp1_matrix_paths_v1/run_20261122_lp1_v1/H/S4/MESH.mat (m = 0, the archived A0 S4
%         baseline) and outputs/g2_a1_geometry_v1/H/B{3,6,9}/MESH.mat, exactly as g2_a1_report_figures.m (F1):
%         local tip frame, triangles whose centroid lies within 1.05*0.6 mm, the tip-fan first edge h1 and T3.
%  fig 9  runs g1_field_analysis.m of PR #72 (post-processing of the saved M4.B CASE_none displacements with the
%         solver's T6 kinematics) into outDir/g1 and exports the glyphs, trajectories and crack of G1-1 with the
%         selection and the 3-mm half-length of g1_figures.m.
assert(~isfolder(outDir),'FA02B:Out','Output folder exists.');mkdir(outDir);
info=struct('schema','NewMetacomp.G2.FA02B.MatlabData.v1','boundaryValueProblemsSolved',0,'meshesGenerated',0);
% ------------------------------------------------------------------ fig 5
base=fullfile(execRepo,'outputs','g2_lp1_matrix_paths_v1','run_20261122_lp1_v1','H','S4','MESH.mat');
D0=load(base);tip=D0.crackPolyline(end,:);t=D0.tipTangent(:).';n=[-t(2),t(1)];
lv=[0 3 6 9];files={base};for k=2:4,files{k}=fullfile(execRepo,'outputs','g2_a1_geometry_v1','H',sprintf('B%d',lv(k)),'MESH.mat');end
W=0.6;loc=@(X)[(X-tip)*t(:),(X-tip)*n(:)];
for k=1:4
 M=load(files{k});
 assert(isequal(M.crackPolyline,D0.crackPolyline),'FA02B:Crack','level %d crack differs from the baseline',lv(k));
 X=loc(M.X3);T=M.T3;c=(X(T(:,1),:)+X(T(:,2),:)+X(T(:,3),:))/3;keep=all(abs(c)<W*1.05,2);
 E=unique(sort([T(keep,[1 2]);T(keep,[2 3]);T(keep,[3 1])],2),'rows');
 fan=find(any(M.T3==M.physicalTipNode,2));Ef=unique(sort([M.T3(fan,[1 2]);M.T3(fan,[2 3]);M.T3(fan,[3 1])],2),'rows');
 e=Ef(any(Ef==M.physicalTipNode,2),:);h1=min(vecnorm(M.X3(e(:,1),:)-M.X3(e(:,2),:),2,2));
 segs(fullfile(outDir,sprintf('a1_mesh_m%d.csv',lv(k))),X(E(:,1),:),X(E(:,2),:));
 info.fig5(k)=struct('m',lv(k),'file',strrep(files{k},execRepo,'<exec>'),'fileSHA256',lower(sha(files{k})), ...
  'T3',size(M.T3,1),'h1_mm',h1,'keptT3',nnz(keep),'edges',size(E,1),'tipNode',M.physicalTipNode);
end
% ------------------------------------------------------------------ fig 9
addpath(g1Dir,'-begin');
g1out=fullfile(outDir,'g1');R=g1_field_analysis(execRepo,g1out); %#ok<NASGU>
F=load(fullfile(g1out,'G1_FIGDATA.mat'));M=F.M4B;g=M.glyph;
ok=~isnan(g.th2);cd=ok&g.s2<0&abs(g.s2)>abs(g.s1);td=ok&~cd;h=3;
for j=1:2
 s={cd,td};s=s{j};x=g.P(s,1);y=g.P(s,2);dx=h*cos(g.th2(s));dy=h*sin(g.th2(s));
 nm={'g1_glyph_compression.csv','g1_glyph_tension.csv'};segs(fullfile(outDir,nm{j}),[x-dx y-dy],[x+dx y+dy]);
end
fid=fopen(fullfile(outDir,'g1_trajectories.csv'),'w');fprintf(fid,'x,y\n');
for k=1:numel(M.traj),p=M.traj{k};fprintf(fid,'%.17g,%.17g\n',p.');fprintf(fid,'nan,nan\n');end;fclose(fid);
fid=fopen(fullfile(outDir,'g1_crack.csv'),'w');fprintf(fid,'x,y\n%s',sprintf('%.17g,%.17g\n',M.crack.'));fclose(fid);
info.fig9=struct('glyphs',nnz(ok),'compressionDominated',nnz(cd),'tensionDominated',nnz(td),'halfLength_mm',h, ...
 'trajectories',numel(M.traj),'cen',F.cen,'line',F.line);
fid=fopen(fullfile(outDir,'MATLAB_DATA_INFO.json'),'w');fwrite(fid,jsonencode(info,'PrettyPrint',true),'char');fclose(fid);
fprintf('FA02B_MATLAB_DATA done: %s\n',outDir);
end

function segs(file,A,B)
% segments A(i,:)-B(i,:) as an x,y table with nan rows between segments (pgfplots: unbounded coords=jump)
fid=fopen(file,'w');fprintf(fid,'x,y\n');
fprintf(fid,'%.10g,%.10g\n%.10g,%.10g\nnan,nan\n',[A B].');fclose(fid);
end

function h=sha(f)
md=java.security.MessageDigest.getInstance('SHA-256');fid=fopen(f,'r');b=fread(fid,inf,'*uint8');fclose(fid);
md.update(b);h=reshape(dec2hex(typecast(md.digest(),'uint8')).',1,[]);
end
