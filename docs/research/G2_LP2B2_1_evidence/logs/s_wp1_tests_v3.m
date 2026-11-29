% LP2-B2.1 WP1 controls v3 (zero FEM, NO generateMesh). v1 (inside s_wp1_design_tests) crashed in the harness (cadInfo assumed a CAD
% result; the b = 1 mm envelope HOLDs before CAD on the S11 geometry) before writing; its empty folder wp1_tests_v1 is preserved.
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);fprintf('SOURCE_COMMIT=%s\n',strtrim(c));
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));
prm=struct('tipGuideRadius_mm',15,'buffer_mm',1,'minGap_mm',1,'minCadEdge_mm',1.5,'channelHalfWidth_mm',0.02,'rimRadius_mm',3.3, ...
 'Hmin_mm',0.12,'maxArcSpan_rad',pi/2,'plateMargin_mm',1,'otherRingMargin_mm',1);
try
 C=g2_lp2b1s11_context('Preflight',false);
 T=g2_lp2b2_tests(C,prm,fullfile(ex,'outputs','g2_lp2b2_1_v1','wp1_tests_v3'));
catch ME
 fprintf(2,'WP1_TESTS_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
