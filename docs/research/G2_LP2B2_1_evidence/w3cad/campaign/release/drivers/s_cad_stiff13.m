% LP2-B2.1-WP3 amendment W3A PROSPECTIVE driver template of ONE arm (supersedes s_lp2b2w3_template.m for execution; the original is preserved).
% A future release fills exactly eight placeholders (b1ba7377019c10049b7b44e5f54d851b97ca43dd, 9d87784336b026cc8f2a9affa014c9504559e27803faeb4c3a060615f4ef4f88, <repo>\outputs\g2_lp2b2_1_w3\campaign\release\W3A_RELEASE_CAD.json, d1c099df7c2fb594756c83b4e7fccade38a8d0ad2eed8275f17758122a460cc4, <repo>\outputs\g2_lp2b2_1_w3\campaign\gates\CAD_stiff13.json, 637a12cb67605e4bfa8c820f20d4735586ed62be04e5126bf23624b631c6f282, CAD, stiff13).
% Before EACH session: inherited pre-start check (>= 8.2 GiB, removable D:), the W3A campaign guard, then lp2b2w3a_gates.py launch writing the
% case-specific gate whose path and SHA-256 are the two gate placeholders. The driver creates NO folder itself: g2_lp2b2w3a_launch runs the
% complete preflight (release, gate re-hash, order, attempts, budget, sources, design) and only then starts the attempt. NO FEM.
ex='<repo>';root=fullfile(ex,'outputs','g2_lp2b2_1_w3','campaign');
try
 addpath(fullfile(ex,'matlab','g2','lp2b2w3'));
 K=g2_lp2b2w3a_launch('CAD','stiff13',ex,'b1ba7377019c10049b7b44e5f54d851b97ca43dd','9d87784336b026cc8f2a9affa014c9504559e27803faeb4c3a060615f4ef4f88','<repo>\outputs\g2_lp2b2_1_w3\campaign\release\W3A_RELEASE_CAD.json','d1c099df7c2fb594756c83b4e7fccade38a8d0ad2eed8275f17758122a460cc4','<repo>\outputs\g2_lp2b2_1_w3\campaign\gates\CAD_stiff13.json','637a12cb67605e4bfa8c820f20d4735586ed62be04e5126bf23624b631c6f282',root);
catch ME
 fprintf(2,'ARM_DRIVER_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
