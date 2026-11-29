function E=g2_lp2b2_envelope(T,rT,c,rR,b)
%G2_LP2B2_ENVELOPE  Common refinement envelope of LP2-B2.1 (pure analytic geometry; no CAD, no mesh).
%  E = g2_lp2b2_envelope(T, rT, c, rR, b)
% T   crack tip (1x2 mm), rT the ORIGINAL tip-guide radius (15 mm)
% c   ring centre (1x2 mm), rR the ring outer radius (19.05 mm; the ring contour stays a separate internal CAD edge)
% b   buffer (> 0, 1 mm)
% E is the convex hull of the two closed disks D(T,rT) and D(c,rR) Minkowski-summed with the disk D(0,b). Because the Minkowski sum
% commutes with the convex hull, E = conv(D(T,r1) U D(c,r2)) with r1 = rT + b, r2 = rR + b. Its boundary is, counter-clockwise,
%   arc of the ring disk   from phi_u - (pi/2+alpha) to phi_u + (pi/2+alpha)          (span pi + 2 alpha)
%   tangent segment B+ -> A+
%   arc of the tip disk    from phi_u + (pi/2+alpha) to phi_u + 3pi/2 - alpha          (span pi - 2 alpha)
%   tangent segment A- -> B-
% with u = (c - T)/d, d = |c - T|, phi_u = atan2(u), sin(alpha) = (r2 - r1)/d and the outward unit normals of the two external
% common tangents nu+- = -sin(alpha) u +- cos(alpha) u_perp (u_perp = rot90(u)); tangent points A+- = T + r1 nu+-, B+- = c + r2 nu+-.
% Derivation: a line {x : nu.x = h} touches both disks from outside with both disks on the side nu.x <= h iff h - nu.T = r1 and
% h - nu.c = r2, i.e. nu.(c - T) = r1 - r2 = -d sin(alpha); hence nu = -sin(alpha) u +- cos(alpha) u_perp. The hull equals
% D(T,r1) U D(c,r2) U conv{A+,B+,B-,A-} (the chords A+A- and B+B- lie inside the disks).
% Degenerate cases (fail closed, E.ok = false, E.reason): non-finite input or non-positive radii/buffer (HOLD_INPUT); one buffered disk
% contains the other, d <= |r2 - r1| (HOLD_ENVELOPE_CONTAINMENT: the hull is a single disk; unsupported in LP2-B2.1).
% Equal radii (alpha = 0) and disjoint disks are regular cases. Every angle is exact arithmetic of the inputs (no tolerance).
% Queries (inside, distance, crossings): g2_lp2b2_envq.
E=struct('ok',false,'reason','','T',[],'c',[],'rT',rT,'rR',rR,'b',b,'r1',[],'r2',[],'d',[],'alpha',[],'u',[],'components',[]);
if ~(isnumeric(T)&&numel(T)==2&&isnumeric(c)&&numel(c)==2&&all(isfinite([T(:);c(:)]))&&isscalar(rT)&&isscalar(rR)&&isscalar(b)&& ...
  all(isfinite([rT rR b]))&&rT>0&&rR>0&&b>0)
 E.reason='HOLD_INPUT';return
end
T=reshape(double(T),1,2);c=reshape(double(c),1,2);r1=rT+b;r2=rR+b;d=norm(c-T);
E.T=T;E.c=c;E.r1=r1;E.r2=r2;E.d=d;
if d<=abs(r2-r1),E.reason='HOLD_ENVELOPE_CONTAINMENT';return,end
u=(c-T)/d;up=[-u(2),u(1)];sa=(r2-r1)/d;ca=sqrt(1-sa^2);al=asin(sa);phi=atan2(u(2),u(1));
nuP=-sa*u+ca*up;nuM=-sa*u-ca*up;
Ap=T+r1*nuP;Am=T+r1*nuM;Bp=c+r2*nuP;Bm=c+r2*nuM;
th=pi/2+al;
cmp=struct('id',{1,2,3,4},'type',{'arc','seg','arc','seg'},'name',{'ringArc','tangentPlus','tipArc','tangentMinus'}, ...
 'centre',{c,[],T,[]},'radius',{r2,[],r1,[]},'theta0',{phi-th,[],phi+th,[]},'theta1',{phi+th,[],phi+2*pi-th,[]}, ...
 'P0',{Bm,Bp,Ap,Am},'P1',{Bp,Ap,Am,Bm});
for k=1:4
 if strcmp(cmp(k).type,'arc'),cmp(k).length=cmp(k).radius*(cmp(k).theta1-cmp(k).theta0);
 else,cmp(k).length=norm(cmp(k).P1-cmp(k).P0);end
end
E.ok=true;E.alpha=al;E.u=u;E.uPerp=up;E.phi=phi;E.nuPlus=nuP;E.nuMinus=nuM;E.tangentPoints=struct('Aplus',Ap,'Aminus',Am,'Bplus',Bp,'Bminus',Bm);
E.components=cmp;E.perimeter=sum([cmp.length]);E.area=greenArea(cmp);
E.tangentLength=d*ca;E.areaClosedForm=.5*r2^2*(pi+2*al)+.5*r1^2*(pi-2*al)+(r1+r2)*d*ca;
E.quad=[Ap;Bp;Bm;Am];   % conv of the four tangent points (the hull = two disks U this quadrilateral)
end

function A=greenArea(cmp)
A=0;
for k=1:numel(cmp)
 q=cmp(k);
 if strcmp(q.type,'arc')
  x0=q.centre(1);r=q.radius;a=q.theta0;z=q.theta1;
  A=A+x0*r*(sin(z)-sin(a))+r^2/2*((z-a)+(sin(2*z)-sin(2*a))/2);
 else
  A=A+.5*(q.P0(1)+q.P1(1))*(q.P1(2)-q.P0(2));
 end
end
end
