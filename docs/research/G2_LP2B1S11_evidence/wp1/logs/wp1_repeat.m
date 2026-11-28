% LP2-B1-S11 WP1 stage 'repeat' (one deterministic geometry-only repeat, zero FEM) in the execution clone
R='<repo>';
addpath(fullfile(R,'matlab','g2','lp2b1s11'));
O=g2_lp2b1s11_wp1('repeat');
disp(O.outcome);disp(O.determinism);disp(O.determinism.arraysEqual);
