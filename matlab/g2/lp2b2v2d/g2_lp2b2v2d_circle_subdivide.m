function [dl2,I]=g2_lp2b2v2d_circle_subdivide(dl,centres,ringR,parentPolys,n0,kind)
%G2_LP2B2V2D_CIRCLE_SUBDIVIDE  v2d generalisation (LP2-B2.1-WP2-R5A, review 6103386026; derived by lp2b2v2d_derive.py) of
% g2_lp2b2v2c_ring_subdivide_v2, which is preserved unchanged: the same exact circular-arc subdivision at the ACTUAL parent vertices for
% rings (kind 'ring', n0 = 76, ringR = 19.05) and holes (kind 'hole', n0 = 152, ringR = 6.35 = the hole radius). Differences: n0 and kind
% are arguments; the 76-count check is named countExpected; new check sideLabels: every hole sub-arc keeps left face 0 (void, the circle interior
% of a counter-clockwise arc) and right face > 0 (solid); every ring sub-arc keeps two solid faces. No extra vertex, no node deletion,
% movement or repair. PROSPECTIVE. Inherited documentation (ring wording applies to either kind) follows.
%G2_LP2B2V2C_RING_SUBDIVIDE_V2  Versioned correction (LP2-B2.1-WP2-R3B, review 6102753972 item 2) of g2_lp2b2v2c_ring_subdivide, which is
% preserved unchanged. Prescribes the accepted parent interface vertices on the EXACT ring circles of a decomposed geometry (pure; no CAD
% build, no mesh). PROSPECTIVE v2c module.
%  [dl2, I] = g2_lp2b2v2c_ring_subdivide_v2(dl, centres, ringR, parentPolys)
% dl           decsg decomposed geometry (rows 1 type, 2-3 x0 x1, 4-5 y0 y1, 6-7 left/right face, 8-9 centre, 10 radius); circle arcs run
%              counter-clockwise from (x0,y0) to (x1,y1)
% centres      nR-by-2 ring centres; ringR scalar ring radius; parentPolys 1-by-nR cell of the ACTUAL parent clearance polygons (absolute
%              coordinates of each actual parent; no translation, rotation, fitting or node movement)
% Algorithm (no angular endpoint inclusion):
%  1 each parent polygon is validated: 76 finite rows, unique, on its circle (<= 1e-9 mm), strictly convex counter-clockwise cyclic order
%    (angular steps in (0, pi), total 2 pi), every chord longer than 1e-9 mm (no zero-length arc); its cyclic order is fixed ONCE
%  2 every endpoint of every ring arc column is matched to the parent vertices within TOL = 1e-12 mm (the frozen I2 tolerance): exactly one
%    vertex must match (no match = out-of-tolerance breakpoint; two = nonunique correspondence), the two endpoints of a column must differ
%  3 the column is replaced by the sub-arcs along the parent index sequence i0, i0+1, ..., i1 (cyclic); the endpoints are the parent
%    coordinates bitwise (a matched decsg breakpoint within TOL is replaced by its parent vertex)
%  4 every directed parent step (s -> s+1) must be covered exactly once over the columns of the ring (no overlap, no gap)
% Checks (I.checks): parentValid, uniqueMatches, endpointsDistinct, coverageExactlyOnce, countExpected, noZeroArcs, noDuplicateEndpoints,
% onCircle, labelsPreserved, nonRingUnchanged, faceAreasUnchanged (relative 1e-12). I.pass = all; I.failed lists the failed checks.
TOL=1e-12;assert(size(dl,1)>=10&&iscell(parentPolys)&&numel(parentPolys)==size(centres,1)&&isnumeric(n0)&&isscalar(n0)&&n0>=8&&n0==round(n0)&&any(strcmp(kind,{'ring','hole'})),'G2LP2B2V2D:HOLD_INPUT','Bad input.');
nR=size(centres,1);isRing=zeros(1,size(dl,2));
for j=1:size(dl,2)
 if dl(1,j)==1&&abs(dl(10,j)-ringR)<=1e-12
  k=find(vecnorm(centres-dl(8:9,j).',2,2)<=1e-12);if isscalar(k),isRing(j)=k;end
 end
end
ck=struct('parentValid',true,'uniqueMatches',true,'endpointsDistinct',true,'coverageExactlyOnce',true,'countExpected',true,'noZeroArcs',true, ...
 'noDuplicateEndpoints',true,'onCircle',true,'labelsPreserved',true,'sideLabels',true,'nonRingUnchanged',true,'faceAreasUnchanged',true);
I=struct('subArcs',zeros(1,nR),'breakpointMismatch_mm',zeros(1,nR),'matches',{cell(1,nR)},'parentOrdered',{cell(1,nR)});
dl2=dl(:,isRing==0);
for k=1:nR
 c=centres(k,:);Q=parentPolys{k};new=zeros(size(dl,1),0);
 okP=isnumeric(Q)&&isreal(Q)&&size(Q,2)==2&&size(Q,1)==n0&&all(isfinite(Q(:)));
 if okP
  [~,o]=sort(mod(atan2(Q(:,2)-c(2),Q(:,1)-c(1)),2*pi));Q=Q(o,:);
  da=mod(diff(atan2(Q([1:end,1],2)-c(2),Q([1:end,1],1)-c(1))),2*pi);ch=vecnorm(Q([2:end,1],:)-Q,2,2);
  okP=size(unique(Q,'rows'),1)==n0&&all(abs(vecnorm(Q-c,2,2)-ringR)<=1e-9)&&all(da>0&da<pi)&&abs(sum(da)-2*pi)<1e-10&&all(ch>1e-9);
 end
 ck.parentValid=ck.parentValid&&okP;I.parentOrdered{k}=Q;
 cols=find(isRing==k);
 if ~okP||isempty(cols),ck.countExpected=false;continue,end
 n=size(Q,1);cover=zeros(n,1);M=zeros(numel(cols),4);mis=0;
 for jj=1:numel(cols)
  j=cols(jj);p0=dl([2 4],j).';p1=dl([3 5],j).';d0=vecnorm(Q-p0,2,2);d1=vecnorm(Q-p1,2,2);m0=find(d0<=TOL);m1=find(d1<=TOL);
  if ~isscalar(m0)||~isscalar(m1),ck.uniqueMatches=false;continue,end
  if m0==m1,ck.endpointsDistinct=false;continue,end
  mis=max([mis,d0(m0),d1(m1)]);M(jj,:)=[m0,m1,d0(m0),d1(m1)];
  idx=m0;while idx(end)~=m1,idx(end+1)=mod(idx(end),n)+1;end %#ok<AGROW>   % cyclic parent-index traversal
  cover(idx(1:end-1))=cover(idx(1:end-1))+1;
  for s=1:numel(idx)-1
   col=dl(:,j);col(2)=Q(idx(s),1);col(3)=Q(idx(s+1),1);col(4)=Q(idx(s),2);col(5)=Q(idx(s+1),2);new(:,end+1)=col; %#ok<AGROW>
  end
 end
 I.matches{k}=M;I.breakpointMismatch_mm(k)=mis;I.subArcs(k)=size(new,2);
 ck.coverageExactlyOnce=ck.coverageExactlyOnce&&all(cover==1);ck.countExpected=ck.countExpected&&size(new,2)==n0;
 if ~isempty(new)
  E0=[new(2,:);new(4,:)].';E1=[new(3,:);new(5,:)].';
  ck.noZeroArcs=ck.noZeroArcs&&all(vecnorm(E1-E0,2,2)>1e-9);
  ck.noDuplicateEndpoints=ck.noDuplicateEndpoints&&size(unique(E0,'rows'),1)==size(E0,1)&&size(unique(E1,'rows'),1)==size(E1,1);
  ck.onCircle=ck.onCircle&&all(abs(vecnorm([E0;E1]-c,2,2)-ringR)<=1e-9);
  srcLab=dl(6:7,cols).';ck.labelsPreserved=ck.labelsPreserved&&all(ismember(new(6:7,:).',srcLab,'rows'))&&all(new(8,:)==c(1))&&all(new(9,:)==c(2))&&all(new(10,:)==ringR);
  ck.sideLabels=ck.sideLabels&&(strcmp(kind,'hole')&&all(new(6,:)==0&new(7,:)>0)||strcmp(kind,'ring')&&all(all(new(6:7,:)>0)));
 end
 dl2=[dl2,new]; %#ok<AGROW>
end
ck.nonRingUnchanged=isequal(dl2(:,1:nnz(isRing==0)),dl(:,isRing==0));
A0=faceAreas(dl);A1=faceAreas(dl2);ck.faceAreasUnchanged=isequal(A0(:,1),A1(:,1))&&all(abs(A1(:,2)-A0(:,2))<=1e-12*max(abs(A0(:,2)),1));
I.faceAreas_mm2=A1;I.checks=ck;v=cell2mat(struct2cell(ck));f=fieldnames(ck);I.failed=f(~v).';I.pass=all(v);I.tolerance_mm=TOL;I.kind=kind;I.nExpected=n0;
end

function A=faceAreas(dl)
% signed area of every face label from the closed-form integral of x dy along each edge (left face +, right face -)
lab=unique(dl(6:7,:));lab=lab(lab>0);A=[lab,zeros(numel(lab),1)];
for j=1:size(dl,2)
 if dl(1,j)==2
  x0=dl(2,j);x1=dl(3,j);y0=dl(4,j);y1=dl(5,j);g=.5*(x0+x1)*(y1-y0);
 else
  c=dl(8:9,j).';r=dl(10,j);a0=atan2(dl(4,j)-c(2),dl(2,j)-c(1));a1=atan2(dl(5,j)-c(2),dl(3,j)-c(1));a1=a0+mod(a1-a0,2*pi);if a1==a0,a1=a0+2*pi;end
  g=c(1)*r*(sin(a1)-sin(a0))+r^2*((a1-a0)/2+(sin(2*a1)-sin(2*a0))/4);
 end
 i=find(A(:,1)==dl(6,j));if ~isempty(i),A(i,2)=A(i,2)+g;end
 i=find(A(:,1)==dl(7,j));if ~isempty(i),A(i,2)=A(i,2)-g;end
end
end
