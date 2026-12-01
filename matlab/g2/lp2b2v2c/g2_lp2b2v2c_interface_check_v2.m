function K=g2_lp2b2v2c_interface_check_v2(X6,T6,PM,centres,ringR,parentPolys)
%G2_LP2B2V2C_INTERFACE_CHECK_V2  Versioned correction (LP2-B2.1-WP2-R3B, review 6102753972 items 3, 4) of g2_lp2b2v2c_interface_check, which
% is preserved unchanged. ADDITIONAL v2c interface-preservation checks of one mesh, proposed IN ADDITION to the unchanged 64 checks (pure;
% no mesh generation, no write; no rotation, fitting or node movement).
%  K = g2_lp2b2v2c_interface_check_v2(X6, T6, PM, centres, ringR, parentPolys)
% PM = g2_material_phase_map of the same mesh; parentPolys = the ACTUAL parent clearance polygons (absolute coordinates).
% Interface loop of ring k: the phase-map chords, ordered by CONNECTIVITY into one closed cycle (every vertex of degree 2), oriented
% counter-clockwise (positive signed area). Hard criteria (tolerances frozen; investigator decision: I2 hard = 1e-12 mm, bitwise informative):
%  I1_count76             76 chords, a single closed cycle of 76 vertices, and exactly 76 CORNER nodes on the circle (|r - R| <= 1e-9 mm)
%  I2_parentCoordinates   same count as the parent; cyclic correspondence anchored at the loop vertex nearest to the first parent vertex
%                         (that distance must itself be <= 1e-12 mm), same orientation; max component |dx| <= 1e-12 mm over all 76 pairs
%                         (bitwise equality recorded separately in info.bitwise, NOT a criterion)
%  I3_noUncontrolledNodes every node (corner or midside) within 1e-9 mm of the circle is a vertex of the interface loop (no unassociated
%                         on-circle node); every chord is the edge of exactly two T6 with one common midside at the chord midpoint (<= 1e-9)
%                         NOTE: a conforming loop with a wrong number of prescribed vertices (e.g. 78) can pass I3 and still fails I1 / I2
%  I4_ownershipSides      signed chord-side test: for chord a->b of the counter-clockwise loop, the element whose centroid lies on the same
%                         side as the ring centre is owned by ring k, the element on the other side by the matrix; vertex centroid within
%                         1e-6 mm of the centre (inherited interfaceIdsOneToOne criterion)
%  I5_equalCountsAllRings equal chord counts on all rings
TOLC=1e-12;TOLON=1e-9;nR=size(centres,1);
ck=struct('I1_count76',true,'I2_parentCoordinates',true,'I3_noUncontrolledNodes',true,'I4_ownershipSides',true,'I5_equalCountsAllRings',true);
info=struct('chords',zeros(1,nR),'cornerNodesOnCircle',zeros(1,nR),'allNodesOnCircle',zeros(1,nR),'singleCycle',false(1,nR),'anchorDistance_mm',nan(1,nR), ...
 'maxComponentDiff_mm',nan(1,nR),'bitwise',false(1,nR),'unassociatedOnCircle',zeros(1,nR),'wrongSideOwners',zeros(1,nR),'centroidOffset_mm',nan(1,nR));
n3=max(max(T6(:,1:3)));own=[];if isfield(PM,'annulusOf'),own=PM.annulusOf(:);end
E=[T6(:,[1 2 4]);T6(:,[2 3 5]);T6(:,[3 1 6])];el=repmat((1:size(T6,1)).',3,1);key=sort(E(:,1:2),2);
for k=1:nR
 c=centres(k,:);r=abs(vecnorm(X6-c,2,2)-ringR);onAll=find(r<=TOLON);onC=onAll(onAll<=n3);
 info.cornerNodesOnCircle(k)=numel(onC);info.allNodesOnCircle(k)=numel(onAll);
 if ~isfield(PM,'interfaces')||numel(PM.interfaces)<k||isempty(PM.interfaces(k).chords)||isempty(own)
  ck.I1_count76=false;ck.I2_parentCoordinates=false;ck.I3_noUncontrolledNodes=false;ck.I4_ownershipSides=false;continue
 end
 ch=PM.interfaces(k).chords;info.chords(k)=size(ch,1);
 [L,ok1]=loopOrder(ch);info.singleCycle(k)=ok1;
 if ok1&&polyA(X6(L,:))<0,L=flipud(L);end
 ck.I1_count76=ck.I1_count76&&ok1&&size(ch,1)==76&&numel(L)==76&&numel(onC)==76;
 % I2: cyclic correspondence with the actual parent (no fitting)
 P=parentPolys{k};okI2=false;
 if ok1&&size(P,1)==numel(L)&&size(P,2)==2
  [~,op]=sort(mod(atan2(P(:,2)-c(2),P(:,1)-c(1)),2*pi));P=P(op,:);if polyA(P)<0,P=flipud(P);end
  [da,a]=min(vecnorm(X6(L,:)-P(1,:),2,2));info.anchorDistance_mm(k)=da;
  Lc=L([a:end,1:a-1]);Dx=abs(X6(Lc,:)-P);info.maxComponentDiff_mm(k)=max(Dx(:));info.bitwise(k)=isequal(X6(Lc,:),P);
  okI2=da<=TOLC&&info.maxComponentDiff_mm(k)<=TOLC;
 end
 ck.I2_parentCoordinates=ck.I2_parentCoordinates&&okI2;
 % I3: no unassociated on-circle node; conforming chords
 un=setdiff(onAll,L);info.unassociatedOnCircle(k)=numel(un);okE=isempty(un);
 for i=1:size(ch,1)
  m=find(key(:,1)==min(ch(i,:))&key(:,2)==max(ch(i,:)));
  okE=okE&&numel(m)==2&&E(m(1),3)==E(m(2),3)&&norm(X6(E(m(1),3),:)-.5*(X6(ch(i,1),:)+X6(ch(i,2),:)))<=TOLON;
 end
 ck.I3_noUncontrolledNodes=ck.I3_noUncontrolledNodes&&okE;
 % I4: signed chord-side ownership along the counter-clockwise loop
 bad=0;
 if ok1
  for i=1:numel(L)
   a0=L(i);b0=L(mod(i,numel(L))+1);m=find(key(:,1)==min(a0,b0)&key(:,2)==max(a0,b0));
   if numel(m)~=2,bad=bad+1;continue,end
   ab=X6(b0,:)-X6(a0,:);sd=@(x)ab(1)*(x(2)-X6(a0,2))-ab(2)*(x(1)-X6(a0,1));sc=sign(sd(c));
   g1=mean(X6(T6(el(m(1)),1:3),:),1);g2=mean(X6(T6(el(m(2)),1:3),:),1);s1=sign(sd(g1));s2=sign(sd(g2));
   if s1==s2||s1==0||s2==0,bad=bad+1;continue,end
   if s1==sc,ein=el(m(1));eout=el(m(2));else,ein=el(m(2));eout=el(m(1));end
   bad=bad+(own(ein)~=k)+(own(eout)~=0);
  end
 else
  bad=1;
 end
 info.wrongSideOwners(k)=bad;info.centroidOffset_mm(k)=norm(mean(X6(L,:),1)-c);
 ck.I4_ownershipSides=ck.I4_ownershipSides&&bad==0&&info.centroidOffset_mm(k)<=1e-6;
end
ck.I5_equalCountsAllRings=numel(unique(info.chords))==1&&all(info.chords>0);
v=cell2mat(struct2cell(ck));f=fieldnames(ck);
K=struct('schema','NewMetacomp.G2.LP2B2_1.InterfaceCheck.v2c.r1','checks',ck,'info',info,'pass',all(v),'failed',{f(~v).'}, ...
 'tolerances',struct('I2_hard_mm',TOLC,'onCircle_mm',TOLON,'centroid_mm',1e-6),'bitwiseIsCriterion',false);
end

function [L,ok]=loopOrder(ch)
% order chord endpoints into one closed cycle; ok = every vertex has degree 2 and one cycle covers all chords
v=unique(ch(:));ok=false;L=[];
if isempty(v),return,end
deg=accumarray(arrayfun(@(x)find(v==x),ch(:)),1);if any(deg~=2),return,end
L=ch(1,1);prev=0;cur=ch(1,1);used=false(size(ch,1),1);
for s=1:size(ch,1)
 i=find(~used&any(ch==cur,2),1);if isempty(i),return,end
 used(i)=true;nx=ch(i,ch(i,:)~=cur);if isempty(nx),return,end
 prev=cur;cur=nx(1);if s<size(ch,1),L(end+1,1)=cur;end %#ok<AGROW>
end
ok=all(used)&&cur==L(1)&&numel(L)==numel(v); %#ok<NASGU>
end
function a=polyA(Q)
a=.5*sum(Q(:,1).*Q([2:end,1],2)-Q([2:end,1],1).*Q(:,2));
end
