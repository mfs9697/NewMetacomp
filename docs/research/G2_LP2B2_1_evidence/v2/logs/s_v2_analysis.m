% LP2-B2.1-A1 four-candidate analytic verification (AFTER preregistration v2 is committed). No S12 CAD, no mesh, no FEM.
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);fprintf('SOURCE_COMMIT=%s\n',strtrim(c));
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));addpath(fullfile(g2d,'lp2b2v2'));
try
 C=g2_lp2b1s11_context('Preflight',false);pf=fullfile(g2d,'lp2b2v2','G2_LP2B2_1_PREREG_v2a.json');fprintf('PREREG_V2A_SHA256=%s\n',lower(g2_sha256_file(pf)));
 pr=jsondecode(fileread(pf));assert(strcmp(pr.status,'PREREGISTERED_V2A_ANALYSIS_PENDING'));
 A=g2_lp2b2v2_analysis(C,pr,fullfile(ex,'outputs','g2_lp2b2_1_v2','analysis_v2'));
catch ME
 fprintf(2,'V2_ANALYSIS_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
