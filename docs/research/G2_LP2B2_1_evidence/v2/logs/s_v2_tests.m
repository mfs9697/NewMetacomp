% LP2-B2.1 v2 controls (no S12 geometry, NO generateMesh, NO FEM). Run BEFORE preregistration v2 is committed (controls only).
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);fprintf('SOURCE_COMMIT=%s\n',strtrim(c));
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));
prm=struct('tipGuideRadius_mm',15,'tipBuffer_mm',0,'ringBuffer_mm',1,'collarMargin_mm',1,'minGap_mm',1,'minCadEdge_mm',1.5,'channelHalfWidth_mm',0.02, ...
 'rimRadius_mm',3.3,'Hmin_mm',0.12,'maxArcSpan_rad',pi/2,'plateMargin_mm',1,'otherRingMargin_mm',1);
op=struct('SeedSpacing_mm',0.40,'Hmin_mm',0.12,'Hedge_mm',0.45,'ChannelHalfWidth_mm',0.02,'BottomVertices_mm',[25.4 482.6],'TopVertices_mm',254);
try
 C=g2_lp2b1s11_context('Preflight',false);
 T=g2_lp2b2v2_tests(C,prm,op,fullfile(ex,'outputs','g2_lp2b2_1_v2','controls_v2'));
catch ME
 fprintf(2,'V2_TESTS_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
