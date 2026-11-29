function [dl2,I]=g2_lp2b2_cad(dl,ctx)
%G2_LP2B2_CAD  Insert the exact common refinement envelope into a decsg decomposed geometry (pure; no mesh).
%  [dl2, I] = g2_lp2b2_cad(dl, ctx)
% dl   decsg output of the UNCHANGED base geometry of the exterior engine WITHOUT the tip-guide circle: the CAD polygon (plate, crack
%      channel with all paired seeds as vertices, 64-gon rim), the three true holes and the three ring contours (3R guides)
% ctx  struct: outer (Np-by-2 CAD polygon, counter-clockwise), holeC (3x2), holeR (3x1), ringR (3x1), E (g2_lp2b2_envelope),
%      cross (2x2: the two bank crossing seeds, EXACT polygon vertex coordinates), eps_mm (side-probe offset, 1e-7), maxArc (pi/2)
% Construction:
%  1 breakpoints of the closed envelope loop (counter-clockwise: ring arc, tangent+, tip arc, tangent-): the four component joins
%    (analytic tangent points) and the two crossing seeds (each on its component, located by its polar angle or segment parameter);
%  2 the loop is cut at the breakpoints; the piece whose midpoint lies outside the solid (inside the crack channel) is dropped (exactly
%    one piece is required); every remaining arc piece is split into ceil(span/maxArc) equal arcs; crossing endpoints are the seed
%    coordinates bitwise, joins the analytic tangent points, split points centre + r(cos, sin);
%  3 the new edges are appended and EVERY edge (old and new) is relabelled from the geometry: left/right face = class of the points
%    at +/- eps_mm along the left normal of its midpoint, with classes 0 void (outside the polygon or inside a hole), 2..4 ring k
%    (inside contour k), 5 envelope (inside the envelope, outside every ring contour), 1 exterior matrix;
%  4 checks: every crossing seed is an existing dl vertex (<= 1e-12 mm); exactly one dropped piece; no edge with equal labels; all six
%    classes present as expected (0..5); every face area (exact Green integral over its oriented boundary, arcs in closed form)
%    positive; the sum of the five face areas equals area(polygon) - sum(pi holeR^2) (relative 1e-12); each ring face area equals
%    pi (ringR^2 - holeR^2) (relative 1e-12); the envelope face area lies in (A_E - S - pi 3.4^2 - 1, A_E - S), S = the areas of the ring
%    disks wholly inside the envelope (the crack rim and channel are the only voids inside). I.pass is the conjunction; nothing is meshed.
% Faces get the labels 1 exterior, 2..4 rings, 5 envelope; geometryFromEdges may renumber them (identify by probes).
outer=ctx.outer;E=ctx.E;cen=ctx.holeC;hr=ctx.holeR(:);rr=ctx.ringR(:);ep=ctx.eps_mm;mA=ctx.maxArc;
I=struct('pass',false,'checks',struct(),'pieces',[],'droppedPieces',0,'faceArea_mm2',zeros(1,5),'minNewEdge_mm',NaN);
V=[dl(2,:).',dl(4,:).';dl(3,:).',dl(5,:).'];
dv=zeros(2,1);for j=1:2,dv(j)=min(vecnorm(V-ctx.cross(j,:),2,2));end
I.crossingVertexDeviation_mm=dv.';
% ---- 1 breakpoints on the loop: (component, local parameter)
cm=E.components;bp=zeros(0,3);   % [component, parameter, kind(0 join,1 crossing j)]
for k=1:4,bp(end+1,:)=[k,lo(cm(k)),0];end %#ok<AGROW>
for j=1:2
 [k,pp]=locate(cm,ctx.cross(j,:));bp(end+1,:)=[k,pp,j]; %#ok<AGROW>
end
bp=sortrows(bp,[1 2]);
% ---- 2 pieces between consecutive breakpoints (cyclic)
nb=size(bp,1);P=struct('component',{},'type',{},'a',{},'z',{},'p0',{},'p1',{},'length',{});
for i=1:nb
 a=bp(i,:);z=bp(mod(i,nb)+1,:);
 if z(1)~=a(1),z=[a(1),hi(cm(a(1))),0];end   % the piece ends at the end of its component (the next join starts the next)
 if z(2)-a(2)<=0,continue,end
 q=cm(a(1));p0=pointAt(q,a(2),a(3),ctx.cross);p1=pointAt(q,z(2),z(3),ctx.cross);
 if strcmp(q.type,'arc'),L=q.radius*(z(2)-a(2));else,L=norm(q.P1-q.P0)*(z(2)-a(2));end
 P(end+1)=struct('component',a(1),'type',q.type,'a',a(2),'z',z(2),'p0',p0,'p1',p1,'length',L); %#ok<AGROW>
end
mid=zeros(numel(P),2);for i=1:numel(P),mid(i,:)=pointAt(cm(P(i).component),.5*(P(i).a+P(i).z),0,[]);end
keep=arrayfun(@(i)solid(mid(i,:),outer,cen,hr),1:numel(P));
I.droppedPieces=nnz(~keep);I.droppedLength_mm=sum([P(~keep).length]);P=P(keep);
% ---- arc subdivision and new dl columns
cols=zeros(10,0);pieces=struct('component',{},'type',{},'length',{},'p0',{},'p1',{});
for i=1:numel(P)
 q=cm(P(i).component);
 if strcmp(q.type,'seg')
  cols(:,end+1)=[2;P(i).p0(1);P(i).p1(1);P(i).p0(2);P(i).p1(2);0;0;0;0;0]; %#ok<AGROW>
  pieces(end+1)=struct('component',P(i).component,'type','seg','length',P(i).length,'p0',P(i).p0,'p1',P(i).p1); %#ok<AGROW>
 else
  m=ceil((P(i).z-P(i).a)/mA-1e-12);t=linspace(P(i).a,P(i).z,m+1);
  for s=1:m
   x0=q.centre+q.radius*[cos(t(s)),sin(t(s))];x1=q.centre+q.radius*[cos(t(s+1)),sin(t(s+1))];
   if s==1,x0=P(i).p0;end
   if s==m,x1=P(i).p1;end
   cols(:,end+1)=[1;x0(1);x1(1);x0(2);x1(2);0;0;q.centre(1);q.centre(2);q.radius]; %#ok<AGROW>
   pieces(end+1)=struct('component',P(i).component,'type','arc','length',q.radius*(t(s+1)-t(s)),'p0',x0,'p1',x1); %#ok<AGROW>
  end
 end
end
I.pieces=pieces;I.minNewEdge_mm=min([pieces.length]);
dl2=[dl,cols];
% ---- 3 relabel every edge from the geometry
nE=size(dl2,2);for e=1:nE,[pl,pr]=sides(dl2(:,e),ep);dl2(6,e)=cls(pl,outer,cen,hr,rr,E);dl2(7,e)=cls(pr,outer,cen,hr,rr,E);end
% ---- 4 checks: areas by Green's theorem over oriented edges
A=zeros(1,5);for e=1:nE,g=green(dl2(:,e));L=dl2(6,e);R=dl2(7,e);if L>0,A(L)=A(L)+g;end;if R>0,A(R)=A(R)-g;end,end
polyA=.5*sum(outer(:,1).*outer([2:end,1],2)-outer([2:end,1],1).*outer(:,2));solidA=polyA-sum(pi*hr.^2);ringA=pi*(rr.^2-hr.^2);
I.faceArea_mm2=A;I.solidArea_mm2=solidA;I.ringAnalyticArea_mm2=ringA.';
inR=arrayfun(@(k)g2_lp2b2_envq(E,'inside',cen(k,:))&&g2_lp2b2_envq(E,'dist',cen(k,:))>=rr(k),1:numel(rr));   % ring disks wholly inside the envelope
I.envelopeFaceArea_mm2=A(5);I.ringDisksInsideEnvelope=inR;I.envelopeMinusRingDisk_mm2=E.area-sum(pi*rr(inR).^2);
labs=unique(dl2(6:7,:));
I.checks=struct('crossingSeedsAreVertices',all(dv<=1e-12),'exactlyOneDroppedPiece',I.droppedPieces==1, ...
 'noEdgeWithEqualLabels',all(dl2(6,:)~=dl2(7,:)),'labelsExactly0to5',isequal(labs(:).',0:5), ...
 'allFaceAreasPositive',all(A>0),'partitionAreaIdentity',abs(sum(A)-solidA)<=1e-12*solidA, ...
 'ringFaceAreasExact',all(abs(A(2:4)-ringA.')<=1e-12*ringA.'), ...
 'envelopeFaceBelowEnvelopeMinusRing',A(5)<I.envelopeMinusRingDisk_mm2&&A(5)>I.envelopeMinusRingDisk_mm2-pi*3.4^2-1);
v=cell2mat(struct2cell(I.checks));I.pass=all(v);f=fieldnames(I.checks);I.failed=f(~v).';
end

function v=lo(q),if strcmp(q.type,'arc'),v=q.theta0;else,v=0;end,end
function v=hi(q),if strcmp(q.type,'arc'),v=q.theta1;else,v=1;end,end
function [k,pp]=locate(cm,x)
best=inf;k=0;pp=NaN;
for j=1:4
 q=cm(j);
 if strcmp(q.type,'arc')
  a=q.theta0+mod(atan2(x(2)-q.centre(2),x(1)-q.centre(1))-q.theta0,2*pi);d=abs(norm(x-q.centre)-q.radius);
  if a>q.theta1,d=inf;end
 else
  w=q.P1-q.P0;a=((x-q.P0)*w.')/(w*w.');d=norm(x-(q.P0+a*w));if a<0||a>1,d=inf;end
 end
 if d<best,best=d;k=j;pp=a;end
end
assert(best<=1e-9,'G2LP2B2:HOLD_CAD_CROSSING','Crossing seed is not on the envelope boundary (%.3g mm).',best);
end
function x=pointAt(q,p,kind,cross)
if kind>0,x=cross(kind,:);return,end
if strcmp(q.type,'arc')
 if p==q.theta0,x=q.P0;elseif p==q.theta1,x=q.P1;else,x=q.centre+q.radius*[cos(p),sin(p)];end
else
 if p==0,x=q.P0;elseif p==1,x=q.P1;else,x=q.P0+p*(q.P1-q.P0);end
end
end
function ok=solid(p,outer,cen,hr)
ok=inpolygon(p(1),p(2),outer(:,1),outer(:,2))&&all(vecnorm(cen-p,2,2)>hr);
end
function c=cls(p,outer,cen,hr,rr,E)
if ~inpolygon(p(1),p(2),outer(:,1),outer(:,2))||any(vecnorm(cen-p,2,2)<hr),c=0;return,end
d=vecnorm(cen-p,2,2);k=find(d<rr,1);
if ~isempty(k),c=1+k;return,end
if g2_lp2b2_envq(E,'inside',p),c=5;else,c=1;end
end
function [pl,pr]=sides(col,ep)
x0=[col(2),col(4)];x1=[col(3),col(5)];
if col(1)==2
 d=(x1-x0)/norm(x1-x0);nl=[-d(2),d(1)];m=.5*(x0+x1);
else
 c=[col(8),col(9)];a0=atan2(x0(2)-c(2),x0(1)-c(1));a1=a0+mod(atan2(x1(2)-c(2),x1(1)-c(1))-a0,2*pi);
 am=.5*(a0+a1);m=c+col(10)*[cos(am),sin(am)];nl=-[cos(am),sin(am)];   % counter-clockwise arc: left = towards the centre
end
pl=m+ep*nl;pr=m-ep*nl;
end
function g=green(col)
% integral of x dy along the edge in its direction (lines exact; counter-clockwise arcs in closed form)
x0=[col(2),col(4)];x1=[col(3),col(5)];
if col(1)==2,g=.5*(x0(1)+x1(1))*(x1(2)-x0(2));return,end
c=[col(8),col(9)];r=col(10);a=atan2(x0(2)-c(2),x0(1)-c(1));z=a+mod(atan2(x1(2)-c(2),x1(1)-c(1))-a,2*pi);
g=c(1)*r*(sin(z)-sin(a))+r^2/2*((z-a)+(sin(2*z)-sin(2*a))/2);
end
