function B=g2_lp2b1s11_block(D,Ref,tol)
%G2_LP2B1S11_BLOCK  Prospective protected-block verification of ONE joined mesh without a same-geometry baseline (pure).
%  B = g2_lp2b1s11_block(D, Ref, tol)
%  D    joined mesh (g2_lp2a2_join output or MESH.mat): X3,T3,X6,T6,upperBankT6,lowerBankT6,nodalQ,qActiveT6Rows,
%       elementRows,crackPolyline,physicalTipNode
%  Ref  an ACCEPTED mesh of a DIFFERENT geometry (S11: the accepted soft1 S10 MESH). It is NOT a baseline: global
%       coordinates are never compared. Only quantities that are invariant under the rigid motion that carries the
%       protected p010 kernel + collar from one tip frame to another are compared (integer topology, coordinates in
%       the local tip frame, element-local q values, q-active rows, near-tip bank stations in the local frame).
%  tol  struct: rigid_mm (local-frame invariance, 1e-9), analytic_mm (collar/midside formula, 1e-12),
%       innerRing_mm (vendor inner-ring agreement, 1e-8), q_abs (nodal-q formula, 1e-14), node_mm (bank pairing,
%       1e-9), nearTip_mm (near-tip station radius, 3.3)
% Replaces the six baseline-dependent checks of g2_lp2b1_attempt (blockT3RowsIdentical, blockNodesIdentical,
% coreT6VertexRowsIdentical, coreT6NodeCoordinatesIdentical, qActive2443Identical, nodalQOnBlockIdentical) and the
% baseline parts of the B1EQ admission (protected topology, C8 stations) by:
%  DIRECT (on D alone)
%   A1 layout        core rows 1..2788, collar 2789..2916; block vertex IDs are exactly 1..nB, nB = kernel + 65
%   A2 frame         tip = last polyline vertex, t = unit last segment, n = rot90(t); D.tipTangent (if any) == t (1e-12)
%   A3 collarOuter   X3(nU+j) == tip + 3.3 (cos phi_j t + sin phi_j n), phi_j = (j-1) 2pi/64, j = 1..64 (analytic_mm);
%                    X3(nU+65) == X3(nU+33) bitwise (duplicated entry node)
%   A4 innerRing     the collar uses exactly 65 kernel vertices: 64 at tip + 3 (cos phi t + sin phi n) (innerRing_mm,
%                    one per angle) + one lower-entry vertex coincident with the phi = pi vertex, distinct ID
%   A5 collarTopology 128 collar rows, positive areas, each row has 1 or 2 outer vertices; 64 core|collar seam edges
%                    and 64 collar|exterior rim edges, each with exactly two owners; exactly 2 one-owner collar
%                    edges, both on the last segment (one +n, one -n side)
%   A6 kernel        all core vertices within 3 mm + innerRing_mm of the tip; positive areas; no core vertex in an
%                    exterior row (the kernel touches the exterior only through the collar)
%   A7 blockT6       T6 vertex columns == T3 for the block rows; X6(1:nX3) == X3; every block midside node is the
%                    midpoint of a distinct edge of its element (analytic_mm)
%   A8 nodalQ        q = 1 (r <= 0.4), (2.6 - r)/2.2 (0.4 < r < 2.6), 0 (r >= 2.6) about the polyline tip, recomputed
%                    on every T6 node: |q - D.nodalQ| <= q_abs; q ~= 0 only on block T6 nodes
%   A9 qActive       rows with varying q (recomputed) == D.qActiveT6Rows; 2443 rows, all core rows, max node radius
%                    < 3 cos(pi/64)
%   A10 banks        inherited g2_lp2b1eq_banks: no problem; the only node shared by both banks is the physical tip
%                    (within node_mm of the polyline tip); every coincident node group of the WHOLE mesh is exactly
%                    one {upper, lower} bank pair (distinct DOFs except the tip)
%  CROSS-GEOMETRY INVARIANTS (versus Ref, local tip frames)
%   X1 blockTopology T3 rows 1..2916 identical, same nB (integer connectivity of the frozen kernel + collar)
%   X2 blockLocal    block X3 in the local frame == Ref block X3 in its local frame (rigid_mm)
%   X3 blockT6Local  block T6 vertex rows identical; X6 at every element-local block position in the local frame ==
%                    Ref (rigid_mm); the element-local map Ref -> D is a bijection of the block T6 node sets
%   X4 qRows         qActiveT6Rows identical
%   X5 qLocal        nodal q at element-local block positions within rigid_mm (q is a function of r only)
%   X6 nearTipBanks  bank stations within nearTip_mm of the tip: same count, same local coordinates (rigid_mm), and
%                    block bank membership preserved by the element-local map
% Informative only: ring polygons of D and Ref (fixed specimen rings) identical; global block coordinates identical.
nBlk=2916;nCore=2788;P=D.crackPolyline;tip=P(end,:);t=P(end,:)-P(end-1,:);t=t/norm(t);n=[-t(2),t(1)];
loc=@(X,c,tt,nn)[(X-c)*tt.',(X-c)*nn.'];
c=struct();info=struct();
er=D.elementRows;c.A1_layout=isequal(er.core(:).',1:nCore)&&isequal(er.collar(:).',nCore+1:nBlk);
vb=unique(D.T3(1:nBlk,:));nB=max(vb);nU=nB-65;c.A1_layout=c.A1_layout&&isequal(vb(:).',1:nB)&&nU>0;
c.A2_frame=norm(D.X3(D.physicalTipNode,:)-tip)<=tol.node_mm;
if isfield(D,'tipTangent'),c.A2_frame=c.A2_frame&&norm(D.tipTangent(:).'-t)<=tol.analytic_mm;end
phi=(0:63)'*2*pi/64;oId=nU+(1:65)';oIdeal=tip+3.3*(cos(phi)*t+sin(phi)*n);eo=max(vecnorm(D.X3(oId(1:64),:)-oIdeal,2,2));
c.A3_collarOuter=eo<=tol.analytic_mm&&isequal(D.X3(oId(65),:),D.X3(oId(33),:));info.collarOuterMaxError_mm=eo;
Tc=D.T3(nCore+1:nBlk,:);ci=unique(Tc);in=ci(ci<=nU);iIdeal=tip+3*(cos(phi)*t+sin(phi)*n);
dI=zeros(numel(in),1);kI=dI;for i=1:numel(in),[dI(i),kI(i)]=min(vecnorm(iIdeal-D.X3(in(i),:),2,2));end
cntK=accumarray(kI,1,[64 1]);
c.A4_innerRing=numel(in)==65&&max(dI)<=tol.innerRing_mm&&all(cntK(setdiff(1:64,33))==1)&&cntK(33)==2;
info.innerRingMaxError_mm=max(dI);info.kernelNodes=nU;info.blockNodes=nB;
[a2,~]=areas(D.X3,D.T3(1:nBlk,:));nOut=sum(Tc>nU,2);
[E,~,ic]=unique(sort([D.T3(:,[1 2]);D.T3(:,[2 3]);D.T3(:,[3 1])],2),'rows');cnt=accumarray(ic,1);own=repmat((1:size(D.T3,1))',3,1);
lo=accumarray(ic,own,[],@min);hi=accumarray(ic,own,[],@max);
isCo=@(r)r>nCore&r<=nBlk;isCore=@(r)r<=nCore;isExt=@(r)r>nBlk;
seam=cnt==2&((isCore(lo)&isCo(hi))|(isCore(hi)&isCo(lo)));rim=cnt==2&((isCo(lo)&isExt(hi))|(isCo(hi)&isExt(lo)));
one=cnt==1&isCo(lo);oe=E(one,:);mid=.5*(D.X3(oe(:,1),:)+D.X3(oe(:,2),:));
s1=(mid-P(end-1,:))*t.';d1=abs((mid-P(end-1,:))*n.');cen=(D.X3(D.T3(lo(one),1),:)+D.X3(D.T3(lo(one),2),:)+D.X3(D.T3(lo(one),3),:))/3;sd=sign((cen-tip)*n.');
c.A5_collarTopology=size(Tc,1)==128&&all(a2(nCore+1:nBlk)>0)&&all(nOut==1|nOut==2)&&nnz(seam)==64&&nnz(rim)==64&& ...
 nnz(one)==2&&all(d1<=tol.analytic_mm)&&all(s1>0&s1<4)&&isequal(sort(sd).',[-1 1]);
info.collarEdges=struct('seam',nnz(seam),'rim',nnz(rim),'oneOwner',nnz(one));
cv=unique(D.T3(1:nCore,:));ev=unique(D.T3(nBlk+1:end,:));
c.A6_kernel=max(vecnorm(D.X3(cv,:)-tip,2,2))<=3+tol.innerRing_mm&&all(a2(1:nCore)>0)&&isempty(intersect(cv,ev));
nX3=size(D.X3,1);T6b=D.T6(1:nBlk,:);
m=[.5*(D.X6(T6b(:,1),:)+D.X6(T6b(:,2),:)),.5*(D.X6(T6b(:,2),:)+D.X6(T6b(:,3),:)),.5*(D.X6(T6b(:,3),:)+D.X6(T6b(:,1),:))];
okM=true;emax=0;
for e=1:nBlk
 Mi=reshape(m(e,:),2,3).';Q=D.X6(T6b(e,4:6),:);Dd=zeros(3);for a=1:3,for b=1:3,Dd(a,b)=norm(Q(a,:)-Mi(b,:));end,end
 [mn,ib]=min(Dd,[],2);okM=okM&&numel(unique(ib))==3;emax=max(emax,max(mn));
end
c.A7_blockT6=isequal(T6b(:,1:3),D.T3(1:nBlk,:))&&isequal(D.X6(1:nX3,:),D.X3)&&okM&&emax<=tol.analytic_mm;info.midsideMaxError_mm=emax;
r6=vecnorm(D.X6-tip,2,2);q=ones(size(r6));q(r6>=2.6)=0;tr=r6>.4&r6<2.6;q(tr)=(2.6-r6(tr))/2.2;
bn=unique(T6b);nz=find(D.nodalQ~=0);
c.A8_nodalQ=numel(q)==numel(D.nodalQ)&&max(abs(q-D.nodalQ(:)))<=tol.q_abs&&all(ismember(nz,bn));
info.nodalQ=struct('maxAbsDiff',max(abs(q-D.nodalQ(:))),'bitwiseEqual',isequal(q,D.nodalQ(:)),'nonzero',numel(nz));
act=find(max(q(D.T6),[],2)-min(q(D.T6),[],2)>1e-14);
c.A9_qActive=isequal(act(:),D.qActiveT6Rows(:))&&numel(act)==2443&&all(act<=nCore)&&max(r6(unique(D.T6(act,:))))<3*cos(pi/64);
info.qSupportMaxRadius_mm=max(r6(unique(D.T6(act,:))));
Bn=g2_lp2b1eq_banks(D,tol.node_mm);U=double(D.upperBankT6(:));L=double(D.lowerBankT6(:));
c.A10_banks=isempty(Bn.problems)&&isequal(Bn.sharedIds,double(D.physicalTipNode))&&pairsOnly(D.X6,(1:size(D.X6,1))',U,L);
info.banks=struct('problems',{Bn.problems},'stations',Bn.n,'tipNode',Bn.tipNode,'coincidentPairs',nPairs(D.X6));
near=find(vecnorm(Bn.x-tip,2,2)<=tol.nearTip_mm+tol.node_mm);info.nearTipStations=numel(near);
% ---- cross-geometry invariants (local frames)
Pr=Ref.crackPolyline;tr0=Pr(end,:);tt=Pr(end,:)-Pr(end-1,:);tt=tt/norm(tt);nr=[-tt(2),tt(1)];
vbr=unique(Ref.T3(1:nBlk,:));
c.X1_blockTopology=isequal(D.T3(1:nBlk,:),Ref.T3(1:nBlk,:))&&isequal(vb,vbr);
x2=NaN;if c.X1_blockTopology,x2=max(vecnorm(loc(D.X3(1:nB,:),tip,t,n)-loc(Ref.X3(1:nB,:),tr0,tt,nr),2,2));end
c.X2_blockLocal=c.X1_blockTopology&&x2<=tol.rigid_mm;info.blockLocalMaxDiff_mm=x2;
info.blockGlobalIdentical_informative=c.X1_blockTopology&&isequal(D.X3(1:nB,:),Ref.X3(1:nB,:));
T6r=Ref.T6(1:nBlk,:);[uo,~,io]=unique(double(T6r(:)));nv=double(T6b(:));lo2=accumarray(io,nv,[],@min);hi2=accumarray(io,nv,[],@max);
bij=isequal(lo2,hi2)&&numel(unique(lo2))==numel(lo2);mp=lo2;x3=NaN;x5=NaN;
if bij,x3=max(vecnorm(loc(D.X6(mp,:),tip,t,n)-loc(Ref.X6(uo,:),tr0,tt,nr),2,2));x5=max(abs(D.nodalQ(mp)-Ref.nodalQ(uo)));end
c.X3_blockT6Local=isequal(T6b(:,1:3),T6r(:,1:3))&&bij&&x3<=tol.rigid_mm;info.blockT6LocalMaxDiff_mm=x3;
c.X4_qRows=isequal(D.qActiveT6Rows(:),Ref.qActiveT6Rows(:));
c.X5_qLocal=bij&&x5<=tol.rigid_mm;info.qLocalMaxDiff=x5;
Br=g2_lp2b1eq_banks(Ref,tol.node_mm);nearR=find(vecnorm(Br.x-tr0,2,2)<=tol.nearTip_mm+tol.node_mm);
x6=NaN;okB=false;
if isempty(Br.problems)&&numel(near)==numel(nearR)&&bij
 x6=max(vecnorm(loc(Bn.x(near,:),tip,t,n)-loc(Br.x(nearR,:),tr0,tt,nr),2,2));
 mapf=@(ids)mp(arrayfun(@(i)find(uo==i,1),ids));
 uR=intersect(uo,double(Ref.upperBankT6(:)));lR=intersect(uo,double(Ref.lowerBankT6(:)));
 okB=isequal(sort(mapf(uR)),intersect(mp,U))&&isequal(sort(mapf(lR)),intersect(mp,L));
end
c.X6_nearTipBanks=okB&&x6<=tol.rigid_mm;info.nearTipLocalMaxDiff_mm=x6;info.nearTipStationsRef=numel(nearR);
info.ringPolygonsIdenticalToRef_informative=isequal(ringNodes(D.X6),ringNodes(Ref.X6));
v=cellfun(@(x)isequal(x,true),struct2cell(c));f=fieldnames(c);
B=struct('pass',all(v),'checks',c,'failed',{f(~v).'},'passed',nnz(v),'total',numel(v),'info',info);
end

function [a2,h]=areas(X,T)
a=X(T(:,2),:)-X(T(:,1),:);b=X(T(:,3),:)-X(T(:,1),:);a2=a(:,1).*b(:,2)-a(:,2).*b(:,1);h=[];
end
function ok=pairsOnly(X,ids,U,L)
[~,~,g]=unique(X,'rows');cnt=accumarray(g,1);ok=all(cnt<=2);
for k=find(cnt==2).'
 p=ids(g==k);ok=ok&&numel(intersect(p,U))==1&&numel(intersect(p,L))==1&&isempty(intersect(p,intersect(U,L)));
end
end
function k=nPairs(X)
[~,~,g]=unique(X,'rows');k=nnz(accumarray(g,1)==2);
end
function N=ringNodes(X)
c=[152.4 69.85;152.4 120.65;152.4 171.45];N=cell(1,3);
for i=1:3,d=abs(vecnorm(X-c(i,:),2,2)-19.05);v=find(d<=1e-6);a=atan2(X(v,2)-c(i,2),X(v,1)-c(i,1));[~,o]=sort(a);N{i}=X(v(o),:);end
end
