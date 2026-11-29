function [dl2,I]=g2_lp2b2v2c_ring_subdivide(dl,centres,ringR,parentPolys)
%G2_LP2B2V2C_RING_SUBDIVIDE  Prescribe the accepted parent interface vertices on the EXACT ring circles of a decomposed geometry (pure; no CAD
% build, no mesh). PROSPECTIVE v2c design module (LP2-B2.1-WP2-R3A); not used by any released pilot.
%  [dl2, I] = g2_lp2b2v2c_ring_subdivide(dl, centres, ringR, parentPolys)
% dl           decsg decomposed geometry (rows 1 type, 2-3 x0 x1, 4-5 y0 y1, 6-7 left/right face, 8-9 centre, 10 radius); circle arcs run
%              counter-clockwise from (x0,y0) to (x1,y1)
% centres      3x2 ring centres; ringR scalar ring radius (19.05)
% parentPolys  1x3 cell: the accepted parent clearance polygons (STATE.clearanceGeometry.ringPolygons), 76 vertices each, absolute coordinates
% Every dl arc column of ring k (type 1, centre = centres(k,:) within 1e-12 mm, radius = ringR within 1e-12 mm) is replaced by the sub-arcs between
% consecutive parent vertices that lie strictly inside its angular span: same centre, radius and face labels (the ring contour stays the exact
% circle; only its edge partition changes). Breakpoints are the parent vertex coordinates bitwise. The original decsg breakpoints must coincide
% with parent vertices (<= 1e-12 mm), otherwise HOLD. Checks (I.checks): exactly 76 sub-arcs per ring; every sub-arc endpoint on the circle
% (<= 1e-12 mm); sub-arcs of each ring chain into one closed counter-clockwise loop; the breakpoints of each ring equal its parent polygon
% (cyclic, bitwise); labels preserved; non-ring columns unchanged; the signed Green area of every face unchanged (relative 1e-12).
assert(size(dl,1)>=10&&iscell(parentPolys)&&numel(parentPolys)==size(centres,1),'G2LP2B2V2C:HOLD_INPUT','Bad input.');
nR=size(centres,1);isRing=zeros(1,size(dl,2));
for j=1:size(dl,2)
 if dl(1,j)==1&&abs(dl(10,j)-ringR)<=1e-12
  k=find(vecnorm(centres-dl(8:9,j).',2,2)<=1e-12);if isscalar(k),isRing(j)=k;end
 end
end
dl2=dl(:,isRing==0);I=struct('subArcs',zeros(1,nR),'decsgBreakpointMismatch_mm',zeros(1,nR),'checks',struct());ok=struct('count',true,'onCircle',true,'loop',true,'parentEqual',true,'labels',true);
for k=1:nR
 Q=parentPolys{k};c=centres(k,:);assert(size(Q,2)==2&&size(Q,1)>=3,'G2LP2B2V2C:HOLD_INPUT','Parent polygon %d.',k);
 aQ=mod(atan2(Q(:,2)-c(2),Q(:,1)-c(1)),2*pi);[aQ,o]=sort(aQ);Q=Q(o,:);
 cols=find(isRing==k);new=zeros(size(dl,1),0);mis=0;
 for j=cols
  p0=dl([2 4],j).';p1=dl([3 5],j).';a0=mod(atan2(p0(2)-c(2),p0(1)-c(1)),2*pi);a1=mod(atan2(p1(2)-c(2),p1(1)-c(1)),2*pi);
  span=mod(a1-a0,2*pi);if span==0,span=2*pi;end
  [d0,i0]=min(vecnorm(Q-p0,2,2));[d1,i1]=min(vecnorm(Q-p1,2,2));mis=max([mis,d0,d1]);
  rel=mod(aQ-a0,2*pi);in=find(rel>0&rel<span);[~,oo]=sort(rel(in));in=in(oo);
  pts=[Q(i0,:);Q(in,:);Q(i1,:)];   % parent coordinates bitwise (decsg breakpoints replaced by the coincident parent vertices)
  for s=1:size(pts,1)-1
   col=dl(:,j);col(2)=pts(s,1);col(3)=pts(s+1,1);col(4)=pts(s,2);col(5)=pts(s+1,2);new(:,end+1)=col; %#ok<AGROW>
  end
 end
 I.subArcs(k)=size(new,2);I.decsgBreakpointMismatch_mm(k)=mis;
 ok.count=ok.count&&size(new,2)==size(Q,1)&&size(Q,1)==76&&mis<=1e-12;
 E0=[new(2,:);new(4,:)].';E1=[new(3,:);new(5,:)].';
 ok.onCircle=ok.onCircle&&all(abs(vecnorm([E0;E1]-c,2,2)-ringR)<=1e-12);
 [~,ord]=sort(mod(atan2(E0(:,2)-c(2),E0(:,1)-c(1)),2*pi));E0=E0(ord,:);E1=E1(ord,:);
 ok.loop=ok.loop&&isequal(E1(1:end-1,:),E0(2:end,:))&&isequal(E1(end,:),E0(1,:));
 ok.parentEqual=ok.parentEqual&&isequal(E0,Q);
 ok.labels=ok.labels&&all(ismember(new(6:7,:).',unique(dl(6:7,cols).','rows'),'rows'));
 dl2=[dl2,new]; %#ok<AGROW>
end
A0=faceAreas(dl);A1=faceAreas(dl2);ok.nonRingUnchanged=isequal(dl2(:,1:nnz(isRing==0)),dl(:,isRing==0));
ok.faceAreasUnchanged=isequal(A0(:,1),A1(:,1))&&all(abs(A1(:,2)-A0(:,2))<=1e-12*max(abs(A0(:,2)),1));
I.checks=ok;I.faceAreas_mm2=A1;I.pass=all(cell2mat(struct2cell(ok)));
end

function A=faceAreas(dl)
% signed area of every face label from the closed-form integral of x dy along each edge (left face +, right face -)
lab=unique(dl(6:7,:));lab=lab(lab>0);A=[lab,zeros(numel(lab),1)];
for j=1:size(dl,2)
 if dl(1,j)==2
  x0=dl(2,j);x1=dl(3,j);y0=dl(4,j);y1=dl(5,j);g=.5*(x0+x1)*(y1-y0);
 else
  c=dl(8:9,j).';r=dl(10,j);a0=atan2(dl(4,j)-c(2),dl(2,j)-c(1));a1=atan2(dl(5,j)-c(2),dl(3,j)-c(1));a1=a0+mod(a1-a0,2*pi);if a1==a0,a1=a0+2*pi;end
  g=c(1)*r*(sin(a1)-sin(a0))+r^2*((a1-a0)/2+(sin(2*a1)-sin(2*a0))/4);   % integral of x dy along the counter-clockwise arc
 end
 i=find(A(:,1)==dl(6,j));if ~isempty(i),A(i,2)=A(i,2)+g;end
 i=find(A(:,1)==dl(7,j));if ~isempty(i),A(i,2)=A(i,2)-g;end
end
end
