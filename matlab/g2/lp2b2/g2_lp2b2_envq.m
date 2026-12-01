function out=g2_lp2b2_envq(E,op,varargin)
%G2_LP2B2_ENVQ  Pure queries on a g2_lp2b2_envelope result (no CAD, no mesh).
%  in = g2_lp2b2_envq(E,'inside',p)        closed envelope membership (two disks U tangent quadrilateral), p: M-by-2
%  d  = g2_lp2b2_envq(E,'dist',p)          Euclidean distance from p to the envelope boundary
%  d  = g2_lp2b2_envq(E,'distSet',p)       distance from p to the closed envelope (0 inside)
%  X  = g2_lp2b2_envq(E,'crossings',Q)     crossings of the open path segments of polyline Q (K-by-2) with the boundary:
%        struct array with fields segment (path segment), xi (0<xi<1 on that segment), component (1..4), point, angle_deg
%        (acute angle between the path segment and the boundary tangent), joinDistance_mm (distance along the boundary to the
%        nearest component endpoint), param (arc angle or segment parameter on the component). Rows sorted by segment, xi.
%        Segment-arc: real roots of |p + s v - c| = r with 0 < s < 1 and the polar angle inside [theta0, theta1];
%        segment-segment: the 2x2 linear system with 0 < s < 1 and 0 <= lambda <= 1. A crossing with an endpoint of a component
%        is found once per adjacent component; such duplicates (|point difference| <= 1e-9 mm) are reported in X(1).atJoin.
%  B  = g2_lp2b2_envq(E,'bbox')            [xmin xmax ymin ymax] of the envelope (arc extreme points included)
switch op
 case 'inside'
  p=reshape(varargin{1},[],2);
  out=vecnorm(p-E.T,2,2)<=E.r1|vecnorm(p-E.c,2,2)<=E.r2|inpolygon(p(:,1),p(:,2),E.quad(:,1),E.quad(:,2));
 case 'dist'
  out=distB(reshape(varargin{1},[],2),E.components);
 case 'distSet'
  p=reshape(varargin{1},[],2);out=distB(p,E.components);out(g2_lp2b2_envq(E,'inside',p))=0;
 case 'crossings'
  out=crossings(varargin{1},E.components);
 case 'bbox'
  out=bbox(E.components);
 otherwise
  error('G2LP2B2:HOLD_INPUT','Unknown query %s.',op);
end
end

function d=distB(p,cmp)
d=inf(size(p,1),1);
for k=1:numel(cmp)
 q=cmp(k);
 if strcmp(q.type,'arc')
  v=p-q.centre;ang=mod(atan2(v(:,2),v(:,1))-q.theta0,2*pi);inA=ang<=q.theta1-q.theta0;
  dk=min(vecnorm(p-q.P0,2,2),vecnorm(p-q.P1,2,2));dk(inA)=abs(vecnorm(v(inA,:),2,2)-q.radius);
 else
  w=q.P1-q.P0;l=max(0,min(1,((p-q.P0)*w.')/(w*w.')));dk=vecnorm(p-(q.P0+l.*w),2,2);
 end
 d=min(d,dk);
end
end

function X=crossings(Q,cmp)
X=struct('segment',{},'xi',{},'component',{},'point',{},'angle_deg',{},'joinDistance_mm',{},'param',{},'atJoin',{});
for s=1:size(Q,1)-1
 p=Q(s,:);v=Q(s+1,:)-p;vn=v/norm(v);
 for k=1:numel(cmp)
  q=cmp(k);
  if strcmp(q.type,'arc')
   dd=p-q.centre;A=v*v.';B=2*(dd*v.');C=dd*dd.'-q.radius^2;D=B^2-4*A*C;
   if D<=0,continue,end
   for x=[(-B-sqrt(D))/(2*A),(-B+sqrt(D))/(2*A)]
    if x<=0||x>=1,continue,end
    pt=p+x*v;a=mod(atan2(pt(2)-q.centre(2),pt(1)-q.centre(1))-q.theta0,2*pi);
    if a>q.theta1-q.theta0,continue,end
    tau=[-(pt(2)-q.centre(2)),pt(1)-q.centre(1)]/q.radius;
    jd=q.radius*min(a,q.theta1-q.theta0-a);
    X(end+1)=struct('segment',s,'xi',x,'component',k,'point',pt,'angle_deg',acosd(min(1,abs(vn*tau.'))), ...
     'joinDistance_mm',jd,'param',q.theta0+a,'atJoin',false); %#ok<AGROW>
   end
  else
   w=q.P1-q.P0;M=[v(:),-w(:)];if abs(det(M))<=eps*norm(v)*norm(w),continue,end
   sl=M\(q.P0-p).';x=sl(1);lam=sl(2);
   if x<=0||x>=1||lam<0||lam>1,continue,end
   pt=p+x*v;L=norm(w);
   X(end+1)=struct('segment',s,'xi',x,'component',k,'point',pt,'angle_deg',acosd(min(1,abs(vn*(w/L).'))), ...
    'joinDistance_mm',L*min(lam,1-lam),'param',lam,'atJoin',false); %#ok<AGROW>
  end
 end
end
if isempty(X),return,end
[~,o]=sortrows([[X.segment].',[X.xi].']);X=X(o);
for i=2:numel(X)
 if norm(X(i).point-X(i-1).point)<=1e-9,X(i).atJoin=true;X(i-1).atJoin=true;end
end
end

function B=bbox(cmp)
P=[];
for k=1:numel(cmp)
 q=cmp(k);P=[P;q.P0;q.P1]; %#ok<AGROW>
 if strcmp(q.type,'arc')
  for a=0:pi/2:3*pi/2
   if mod(a-q.theta0,2*pi)<=q.theta1-q.theta0,P=[P;q.centre+q.radius*[cos(a),sin(a)]];end %#ok<AGROW>
  end
 end
end
B=[min(P(:,1)),max(P(:,1)),min(P(:,2)),max(P(:,2))];
end
