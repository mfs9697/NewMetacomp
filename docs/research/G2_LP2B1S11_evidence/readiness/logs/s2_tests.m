% LP2-B1-S11 readiness stage 2 (zero FEM): focused tests of the prospective controller (fresh MATLAB for the real-preflight A0)
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);fprintf('SOURCE_COMMIT=%s\n',strtrim(c));
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;addpath(fullfile(ex,'matlab','g2','lp2b1s11','campaign'));
od=fullfile(ex,'outputs','g2_lp2b1s11_readiness_v1','tests_v2');
try
 assert(~isfolder(od),'S2:Exists','tests_v2 exists');mkdir(od);
 T=g2_lp2b1s11_tests('OutFile',fullfile(od,'LP2B1S11_TESTS.json'));
 fprintf('S2_RESULT %d/%d failed=[%s]\n',T.passed,T.total,strjoin(T.failedTests,','));
catch ME
 fprintf(2,'S2_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
