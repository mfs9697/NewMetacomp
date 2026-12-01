% LP2-B2.1-WP3 amendment W3A PROSPECTIVE driver template of ONE arm (supersedes s_lp2b2w3_template.m for execution; the original is preserved).
% A future release fills exactly eight placeholders (__HEAD__, __RSHA__, __RELPATH__, __RELSHA__, __GATEPATH__, __GATESHA__, __ARMKIND__, __CASE__).
% Before EACH session: inherited pre-start check (>= 8.2 GiB, removable D:), the W3A campaign guard, then lp2b2w3a_gates.py launch writing the
% case-specific gate whose path and SHA-256 are the two gate placeholders. The driver creates NO folder itself: g2_lp2b2w3a_launch runs the
% complete preflight (release, gate re-hash, order, attempts, budget, sources, design) and only then starts the attempt. NO FEM.
ex='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_a0_exec';root=fullfile(ex,'outputs','g2_lp2b2_1_w3','campaign');
try
 addpath(fullfile(ex,'matlab','g2','lp2b2w3'));
 K=g2_lp2b2w3a_launch('__ARMKIND__','__CASE__',ex,'__HEAD__','__RSHA__','__RELPATH__','__RELSHA__','__GATEPATH__','__GATESHA__',root);
catch ME
 fprintf(2,'ARM_DRIVER_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
