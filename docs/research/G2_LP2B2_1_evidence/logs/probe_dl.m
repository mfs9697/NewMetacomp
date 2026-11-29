% LP2-B2.1 design probe (CAD only; NO generateMesh, NO FEM): conventions of the decsg decomposed-geometry matrix.
% 1 a rectangle minus a circle hole, with an internal circle face (as the ring guides of the exterior engine);
% 2 geometryFromEdges on a hand-built dl with a CCW arc and lines; face count, edge count, vertex coordinates.
out='<scratch>\lp2b2\wp1';
R1=[3;4;0;10;10;0;0;0;8;8];C1=[1;5;4;1;0;0;0;0;0;0];G1=[1;5;4;3;0;0;0;0;0;0];
gd=[R1,C1,G1];ns=char('R1','C1','G1').';sf='((R1-C1)-G1)+((R1-C1)*G1)';
[dl,bt]=decsg(gd,sf,ns);
fprintf('DL1 size %dx%d\n',size(dl));disp(dl.');
model=createpde(1);g=geometryFromEdges(model,dl);fprintf('DL1 faces=%d edges=%d vertices=%d\n',g.NumFaces,g.NumEdges,g.NumVertices);
% hand-built: unit square [0,2]x[0,2] with the top replaced by a CCW arc? -> use a face bounded by a line chord and an arc
% half disk centre (1,0) r 1, upper half: arc from (2,0) to (0,0) CCW about (1,0); chord from (0,0) to (2,0)
dl2=[1 2; 2 0; 0 2; 0 0; 0 0; 1 1; 0 0; 1 0; 0 0; 1 0];   % columns: arc, line
% arc: start (2,0) end (0,0), left=1 (inside), right=0; line: (0,0)->(2,0), left=1 (above), right=0
try
 m2=createpde(1);g2=geometryFromEdges(m2,dl2);fprintf('DL2 faces=%d edges=%d vertices=%d\n',g2.NumFaces,g2.NumEdges,g2.NumVertices);
catch ME, fprintf('DL2_ERROR %s %s\n',ME.identifier,ME.message);end
% same with an arc > 180 deg in one column (3/4 circle) closed by two radii
dl3=[1 2 2; 1 0 1; 1 1 1; 0 1 0; -1 0 -1; 1 1 1; 0 0 0; 1 0 0; 0 0 0; 1 0 0];
% arc from (1,0)? -> define: centre (1,0) r 1; arc start (1,-1)?? keep simple: start (2,0) to (1,-1) CCW = 270 deg
dl3=[1 2 2; 2 1 1; 1 1 2; 0 -1 0; -1 0 0; 1 1 1; 0 0 0; 1 0 0; 0 0 0; 1 0 0];
try
 m3=createpde(1);g3=geometryFromEdges(m3,dl3);fprintf('DL3 faces=%d edges=%d vertices=%d\n',g3.NumFaces,g3.NumEdges,g3.NumVertices);
catch ME, fprintf('DL3_ERROR %s %s\n',ME.identifier,ME.message);end
save(fullfile(out,'probe_dl.mat'),'dl','bt');
fprintf('PROBE_DONE\n');
