% LP2-B2.1 WP0 freeze (zero FEM, no mesh): source-locked context, then g2_lp2b2_freeze into a fresh B2 root.
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);fprintf('SOURCE_COMMIT=%s\n',strtrim(c));
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));
try
 C=g2_lp2b1s11_context('Preflight',false);fprintf('S11_CONTEXT token ok=%d\n',startsWith(C.token,'G2LP2B1S11|'));
 od=fullfile(ex,'outputs','g2_lp2b2_1_v1','wp0_freeze_v1');if ~isfolder(fileparts(od)),mkdir(fileparts(od));end
 F=g2_lp2b2_freeze(C,od);
catch ME
 fprintf(2,'WP0_FREEZE_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
