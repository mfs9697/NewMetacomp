% LP2-B2.1-WP2-R2 PREFLIGHT reproduction of the v2b initialization control C1_missingPath in a CLEAN MATLAB session (no S12 geometry, no exterior CAD, no generateMesh, no FEM).
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);fprintf('SOURCE_COMMIT=%s\n',strtrim(c));
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));addpath(fullfile(g2d,'lp2b2v2b'));
try
 assert(strcmp(strtrim(c),'d22b0ec7eced1fb9fdd6697de8c50baafa268694')&&isempty(strtrim(st)),'PF:Head','Not at the reviewed head or not clean.');
 C=g2_lp2b1s11_context('Preflight',false);
 K=g2_lp2b2v2b_control('C1_missingPath',C,fullfile(ex,'outputs','g2_lp2b2_1_v2','pilot_v2b_preflight','init_C1_missingPath'));
catch ME
 fprintf(2,'V2B_CONTROL_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
