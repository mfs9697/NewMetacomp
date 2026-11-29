function A=g2_lp2b1s11_phase(D,owner,mask,geo,relTol)
%G2_LP2B1S11_PHASE  Direct phase-count and phase-area verification of one mesh (pure; no reference mesh).
%  A = g2_lp2b1s11_phase(D, owner, mask, geo, relTol)
%  D      mesh with X3, T3 (straight-sided T6 parents: area from the vertices)
%  owner  topological ring owner per element (PM.annulusOf: 0 matrix, 1..3 ring band)
%  mask   1-by-3 activity mask (soft1: [1 0 0]);  geo: centres_mm, holeR_mm, ringR_mm, plate_mm
%  relTol relative area tolerance (1e-10)
% Checks: every element area positive; for each ring i the elements owned by ring i tile exactly the polygonal annulus
% between the hole polygon and the ring polygon of the mesh (sum of areas == polyarea(ring_i) - polyarea(hole_i));
% the total mesh area == plate rectangle - sum of hole polygons; the active (phase 2) area == sum of the active ring
% annuli; the counts of matrix/ring/active elements are reported. Ring and hole polygons are the mesh vertices lying on
% the circles (|r - R| <= 1e-6 mm, the inherited ring-node tolerance), sorted by angle.
X=D.X3;T=D.T3(:,1:3);a=X(T(:,2),:)-X(T(:,1),:);b=X(T(:,3),:)-X(T(:,1),:);ar=.5*(a(:,1).*b(:,2)-a(:,2).*b(:,1));
c=struct();info=struct('ringArea_mm2',zeros(1,3),'ringPolygonArea_mm2',zeros(1,3),'holePolygonArea_mm2',zeros(1,3),'ringVertices',zeros(1,3),'holeVertices',zeros(1,3));
owner=owner(:);ok=true;
for i=1:3
 ctr=geo.centres_mm(i,:);
 [pr,nr]=poly(X,ctr,geo.ringR_mm);[ph,nh]=poly(X,ctr,geo.holeR_mm);
 s=sum(ar(owner==i));ref=pr-ph;ok=ok&&abs(s-ref)<=relTol*ref;
 info.ringArea_mm2(i)=s;info.ringPolygonArea_mm2(i)=pr;info.holePolygonArea_mm2(i)=ph;info.ringVertices(i)=nr;info.holeVertices(i)=nh;
end
tot=geo.plate_mm(1)*geo.plate_mm(2)-sum(info.holePolygonArea_mm2);
act=g2_m4b_ring_activation(owner,reshape(mask,1,3));aa=sum(ar(act.phaseForAssembly==2));ra=sum(info.ringArea_mm2(logical(reshape(mask,1,3))));
c.positiveAreas=all(ar>0);c.ringAnnuliTiled=ok;c.totalArea=abs(sum(ar)-tot)<=relTol*tot;c.activeAreaEqualsActiveAnnuli=abs(aa-ra)<=relTol*max(ra,1);
c.counts=numel(owner)==size(T,1)&&all(owner==round(owner)&owner>=0&owner<=3)&&act.activeElements==nnz(ismember(owner,find(mask)));
info.totalArea_mm2=sum(ar);info.expectedTotalArea_mm2=tot;info.activeArea_mm2=aa;
info.counts=struct('matrix',nnz(owner==0),'ring',arrayfun(@(i)nnz(owner==i),1:3),'active',act.activeElements,'elements',size(T,1));
v=cellfun(@(x)isequal(x,true),struct2cell(c));f=fieldnames(c);
A=struct('pass',all(v),'checks',c,'failed',{f(~v).'},'info',info);
end
function [ar,nv]=poly(X,ctr,R)
v=find(abs(vecnorm(X-ctr,2,2)-R)<=1e-6);ang=atan2(X(v,2)-ctr(2),X(v,1)-ctr(1));[~,o]=sort(ang);p=X(v(o),:);
ar=polyarea(p(:,1),p(:,2));nv=numel(v);
end
