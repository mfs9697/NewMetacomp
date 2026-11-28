% LP2-B1-S11 WP1 stage 'target' (geometry only, zero FEM) in the execution clone at the preregistration commit
R='<repo>';
addpath(fullfile(R,'matlab','g2','lp2b1s11'));
O=g2_lp2b1s11_wp1('target');
disp(O.outcome);if ~isempty(O.attempts),disp(O.attempts{1});end
