function K=g2_lp2b2v2d_hole_check(X6,T6,own,centres,holeR,parentPolys,nExpected)
%G2_LP2B2V2D_HOLE_CHECK  ADDITIONAL v2d hole-boundary preservation checks H1-H5 of one mesh (LP2-B2.1-WP2-R5A, review 6103386026), proposed
% IN ADDITION to the unchanged 64 checks and I1-I5 (pure; no mesh generation, no write; no rotation, fitting, node deletion, movement or
% repair). Independent of the phase map: the hole loop is built from the T6 connectivity alone. PROSPECTIVE.
%  K = g2_lp2b2v2d_hole_check(X6, T6, own, centres, holeR, parentPolys, nExpected)
% X6, T6       T6 mesh (corner nodes first: 1..max(T6(:,1:3)))     own  element owner (0 matrix, k = ring-k annulus; phase-map annulusOf)
% centres      3-by-2 hole centres; holeR = 6.35 mm; parentPolys = 1-by-3 cell of the ACTUAL parent hole polygons (absolute coordinates);
% nExpected    152 (the inherited controlled-comparison count; never relaxed)
% Hole loop of hole k: the element edges that belong to EXACTLY ONE T6 (domain boundary) and whose two corner nodes lie on the circle
% (|r - R| <= 1e-9 mm), ordered by connectivity into one closed cycle (every vertex of degree 2), oriented counter-clockwise.
% Hard criteria (tolerances frozen, the I-check values):
%  H1_count152            nExpected boundary chords, a single closed cycle of nExpected vertices, exactly nExpected CORNER nodes on the circle
%  H2_parentCoordinates   same count as the parent; cyclic correspondence anchored at the loop vertex nearest to the first parent vertex
%                         (distance <= 1e-12 mm), same counter-clockwise orientation; max component |dx| <= 1e-12 mm over all pairs
%                         (bitwise equality recorded in info.bitwise, NOT a criterion)
%  H3_noUncontrolledNodes every node (corner or midside) within 1e-9 mm of the circle is a loop vertex; every chord is an edge of exactly ONE
%                         T6 whose midside lies at the chord midpoint (<= 1e-9 mm); no element edge joins two non-consecutive loop vertices
%  H4_voidSideOwnership   for chord a->b of the counter-clockwise loop the hole centre lies on the LEFT of a->b (void side) and the single
%                         adjacent element on the RIGHT (solid side) with the centre on the RIGHT of that element's own counter-clockwise
%                         edge; the adjacent element is owned by ring k; no element centroid inside the hole (|g - c| < R); loop vertex
%                         centroid within 1e-6 mm of the centre
%  H5_equalCountsAllHoles equal chord counts on all holes
TOLC=1e-12;TOLON=1e-9;nH=size(centres,1);
ck=struct('H1_count152',true,'H2_parentCoordinates',true,'H3_noUncontrolledNodes',true,'H4_voidSideOwnership',true,'H5_equalCountsAllHoles',true);
info=struct('chords',zeros(1,nH),'cornerNodesOnCircle',zeros(1,nH),'allNodesOnCircle',zeros(1,nH),'singleCycle',false(1,nH),'anchorDistance_mm',nan(1,nH), ...
 'maxComponentDiff_mm',nan(1,nH),'bitwise',false(1,nH),'unassociatedOnCircle',zeros(1,nH),'nonConsecutiveEdges',zeros(1,nH),'midsideMax_mm',nan(1,nH), ...
 'voidSideDefects',zeros(1,nH),'ownerDefects',zeros(1,nH),'centroidsInside',zeros(1,nH),'centroidOffset_mm',nan(1,nH));
n3=max(max(T6(:,1:3)));own=own(:);
E=[T6(:,[1 2 4]);T6(:,[2 3 5]);T6(:,[3 1 6])];el=repmat((1:size(T6,1)).',3,1);key=sort(E(:,1:2),2);
[uk,~,ic]=unique(key,'rows');mult=accumarray(ic,1);G=zeros(size(T6,1),2);
for e=1:size(T6,1),G(e,:)=mean(X6(T6(e,1:3),:),1);end
for k=1:nH
 c=centres(k,:);r=abs(vecnorm(X6-c,2,2)-holeR);onAll=find(r<=TOLON);onC=onAll(onAll<=n3);
 info.cornerNodesOnCircle(k)=numel(onC);info.allNodesOnCircle(k)=numel(onAll);
 isOn=false(size(X6,1),1);isOn(onC)=true;
 bnd=find(mult==1&isOn(uk(:,1))&isOn(uk(:,2)));ch=uk(bnd,:);info.chords(k)=size(ch,1);
 info.centroidsInside(k)=nnz(vecnorm(G-c,2,2)<holeR);
 if isempty(ch)
  ck.H1_count152=false;ck.H2_parentCoordinates=false;ck.H3_noUncontrolledNodes=false;ck.H4_voidSideOwnership=false;continue
 end
 [L,ok1]=loopOrder(ch);info.singleCycle(k)=ok1;
 if ok1&&polyA(X6(L,:))<0,L=flipud(L);end
 ck.H1_count152=ck.H1_count152&&ok1&&size(ch,1)==nExpected&&numel(L)==nExpected&&numel(onC)==nExpected;
 % H2: cyclic correspondence with the actual parent (no fitting)
 P=parentPolys{k};okH2=false;
 if ok1&&size(P,1)==numel(L)&&size(P,2)==2
  [~,op]=sort(mod(atan2(P(:,2)-c(2),P(:,1)-c(1)),2*pi));P=P(op,:);if polyA(P)<0,P=flipud(P);end
  [da,a]=min(vecnorm(X6(L,:)-P(1,:),2,2));info.anchorDistance_mm(k)=da;
  Lc=L([a:end,1:a-1]);Dx=abs(X6(Lc,:)-P);info.maxComponentDiff_mm(k)=max(Dx(:));info.bitwise(k)=isequal(X6(Lc,:),P);
  okH2=da<=TOLC&&info.maxComponentDiff_mm(k)<=TOLC;
 end
 ck.H2_parentCoordinates=ck.H2_parentCoordinates&&okH2;
 % H3: no unassociated on-circle node; boundary chords with midsides at the chord midpoints; no edge between non-consecutive loop vertices
 un=setdiff(onAll,L);info.unassociatedOnCircle(k)=numel(un);okE=isempty(un)&&ok1;mx=0;
 for i=1:size(ch,1)
  m=find(key(:,1)==ch(i,1)&key(:,2)==ch(i,2));
  if numel(m)~=1,okE=false;continue,end
  d=norm(X6(E(m,3),:)-.5*(X6(ch(i,1),:)+X6(ch(i,2),:)));mx=max(mx,d);okE=okE&&d<=TOLON;
 end
 inL=find(isOn(uk(:,1))&isOn(uk(:,2)));nc=0;
 if ok1
  pos=zeros(size(X6,1),1);pos(L)=1:numel(L);
  for i=inL.',dp=abs(pos(uk(i,1))-pos(uk(i,2)));if ~(dp==1||dp==numel(L)-1),nc=nc+1;end,end
 end
 info.nonConsecutiveEdges(k)=nc;info.midsideMax_mm(k)=mx;
 ck.H3_noUncontrolledNodes=ck.H3_noUncontrolledNodes&&okE&&nc==0;
 % H4: void side and ownership along the counter-clockwise loop
 vb=0;ob=0;
 if ok1
  for i=1:numel(L)
   a0=L(i);b0=L(mod(i,numel(L))+1);m=find(key(:,1)==min(a0,b0)&key(:,2)==max(a0,b0));
   if numel(m)~=1,vb=vb+1;continue,end
   e=el(m);ab=X6(b0,:)-X6(a0,:);sd=@(x)ab(1)*(x(2)-X6(a0,2))-ab(2)*(x(1)-X6(a0,1));
   if ~(sd(c)>0&&sd(G(e,:))<0),vb=vb+1;end
   t=T6(e,1:3);ia=find(t==a0);ib=find(t==b0);
   if mod(ib-ia,3)==1,p0=X6(a0,:);p1=X6(b0,:);else,p0=X6(b0,:);p1=X6(a0,:);end
   if polyA(X6(t,:))<=0||(p1(1)-p0(1))*(c(2)-p0(2))-(p1(2)-p0(2))*(c(1)-p0(1))>=0,vb=vb+1;end
   ob=ob+(own(e)~=k);
  end
 else
  vb=1;
 end
 info.voidSideDefects(k)=vb;info.ownerDefects(k)=ob;info.centroidOffset_mm(k)=norm(mean(X6(L,:),1)-c);
 ck.H4_voidSideOwnership=ck.H4_voidSideOwnership&&vb==0&&ob==0&&info.centroidsInside(k)==0&&info.centroidOffset_mm(k)<=1e-6;
end
ck.H5_equalCountsAllHoles=numel(unique(info.chords))==1&&all(info.chords>0);
v=cell2mat(struct2cell(ck));f=fieldnames(ck);
K=struct('schema','NewMetacomp.G2.LP2B2_1.HoleCheck.v2d.r1','checks',ck,'info',info,'pass',all(v),'failed',{f(~v).'},'nExpected',nExpected, ...
 'tolerances',struct('H2_hard_mm',TOLC,'onCircle_mm',TOLON,'centroid_mm',1e-6),'bitwiseIsCriterion',false);
end

function [L,ok]=loopOrder(ch)
% order chord endpoints into one closed cycle; ok = every vertex has degree 2 and one cycle covers all chords
v=unique(ch(:));ok=false;L=[];
if isempty(v),return,end
deg=accumarray(arrayfun(@(x)find(v==x),ch(:)),1);if any(deg~=2),return,end
L=ch(1,1);cur=ch(1,1);used=false(size(ch,1),1);
for s=1:size(ch,1)
 i=find(~used&any(ch==cur,2),1);if isempty(i),return,end
 used(i)=true;nx=ch(i,ch(i,:)~=cur);if isempty(nx),return,end
 cur=nx(1);if s<size(ch,1),L(end+1,1)=cur;end %#ok<AGROW>
end
ok=all(used)&&cur==L(1)&&numel(L)==numel(v);
end
function a=polyA(Q)
a=.5*sum(Q(:,1).*Q([2:end,1],2)-Q([2:end,1],1).*Q(:,2));
end
