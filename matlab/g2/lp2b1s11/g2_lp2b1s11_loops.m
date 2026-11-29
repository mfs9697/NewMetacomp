function n=g2_lp2b1s11_loops(E)
%G2_LP2B1S11_LOOPS  Number of connected components of a boundary-edge graph (pure).
%  n = g2_lp2b1s11_loops(E)      E: B-by-2 node IDs of the one-owner edges
% For the Cornell plate with an edge crack and three holes: one outer loop (plate boundary with the crack slit; the
% two crack banks are distinct node chains joined only at the tip) + one loop per hole = 4.
if isempty(E),n=0;return,end
[u,~,j]=unique(E(:));j=reshape(j,[],2);G=graph(j(:,1),j(:,2),[],numel(u));n=max(conncomp(G));
end
