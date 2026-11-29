function E=g2_lp2b2v2_envelope(T,rT,bT,c,rR,bR)
%G2_LP2B2V2_ENVELOPE  ASYMMETRIC common refinement envelope of LP2-B2.1 v2 (pure analytic geometry; no CAD, no mesh).
%  E = g2_lp2b2v2_envelope(T, rT, bT, c, rR, bR)
% E = conv(D(T, r1) U D(c, r2)) with r1 = rT + bT (tip side) and r2 = rR + bR (ring side): the exact convex hull of two unequal disks.
% v2 parameters (review 6102059572, Issue #87): rT = 15 mm (original tip guide), bT = 0 (no extra tip buffer: the tip-guide circle is not
% an internal CAD partition), rR = 19.05 mm (ring outer contour), bR = 1 mm (the ring contour IS an internal partition) -> r1 = 15, r2 = 20.05.
% This is NOT a uniform Minkowski buffer of the two original disks. Validation (fail closed, E.ok = false, E.reason = 'HOLD_INPUT'): finite
% scalars, rT > 0, rR > 0, bT >= 0, bR > 0. The hull, tangents, arcs and the containment HOLD are those of the v1 construction
% g2_lp2b2_envelope (unchanged), evaluated with radii r1, r2: it is called with (rT + bT - bR, bR) for the tip and (rR, bR) for the ring,
% whose sums are r1 and r2; the result radii are asserted equal to r1, r2 (|difference| <= 4 eps r).
sc=@(v)isnumeric(v)&&isscalar(v)&&isfinite(v);
if ~(sc(rT)&&sc(bT)&&sc(rR)&&sc(bR)&&rT>0&&rR>0&&bT>=0&&bR>0&&isnumeric(T)&&numel(T)==2&&isnumeric(c)&&numel(c)==2&&all(isfinite([T(:);c(:)])))
 E=struct('ok',false,'reason','HOLD_INPUT','construction','asymmetric');return
end
r1=rT+bT;r2=rR+bR;
if rT+bT-bR<=0,E=struct('ok',false,'reason','HOLD_INPUT','construction','asymmetric');return,end
E=g2_lp2b2_envelope(T,rT+bT-bR,c,rR,bR);
if E.ok
 assert(abs(E.r1-r1)<=4*eps(r1)&&abs(E.r2-r2)<=4*eps(r2),'G2LP2B2:HOLD_ENVELOPE','Asymmetric radii not reproduced.');
end
E.rT=rT;E.rR=rR;E.bT=bT;E.bR=bR;E.b=[bT,bR];E.construction='asymmetric';E.radiiRequested=[r1,r2];
end
