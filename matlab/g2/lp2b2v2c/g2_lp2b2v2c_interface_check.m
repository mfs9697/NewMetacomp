function K=g2_lp2b2v2c_interface_check(X6,T6,PM,centres,ringR,parentPolys)
%G2_LP2B2V2C_INTERFACE_CHECK  ADDITIONAL v2c interface-preservation checks of one mesh (pure; no mesh generation, no write). PROSPECTIVE design
% module (LP2-B2.1-WP2-R3A). They are proposed IN ADDITION to the unchanged 64 checks; none of the 64 is relaxed.
%  K = g2_lp2b2v2c_interface_check(X6, T6, PM, centres, ringR, parentPolys)
% X6, T6       T6 mesh (corner nodes first); PM = g2_material_phase_map of the same mesh; parentPolys = 1x3 parent clearance polygons
%  I1_count76              every ring interface: exactly 76 phase-map chords AND exactly 76 mesh nodes on the circle (|r - R| <= 1e-9 mm)
%  I2_parentCoordinates    the cyclically ordered interface vertices equal the parent polygon: same count and max |dx| <= 1e-12 mm
%  I3_noUncontrolledNodes  no other mesh node (corner or midside) within 1e-9 mm of any ring circle; every chord is an edge of exactly two T6
%                          (one inner, one outer) whose shared midside node is the chord midpoint (<= 1e-9 mm)
%  I4_ownershipCentroid    inner owner = ring k and outer owner = matrix for every chord; vertex centroid within 1e-6 mm of the centre
%  I5_equalCountsAllRings  the three interfaces have the same number of chords (prerequisite of the inherited jump-edge count)
nR=size(centres,1);ck=struct('I1_count76',true,'I2_parentCoordinates',true,'I3_noUncontrolledNodes',true,'I4_ownershipCentroid',true,'I5_equalCountsAllRings',true);
info=struct('chords',zeros(1,nR),'circleNodes',zeros(1,nR),'maxParentDiff_mm',nan(1,nR),'centroidOffset_mm',zeros(1,nR),'extraCircleNodes',zeros(1,nR));
own=PM.annulusOf(:);n3=max(max(T6(:,1:3)));
E=[T6(:,[1 2 4]);T6(:,[2 3 5]);T6(:,[3 1 6])];el=repmat((1:size(T6,1)).',3,1);key=sort(E(:,1:2),2);
for k=1:nR
 c=centres(k,:);q=PM.interfaces(k);v=q.vertexNodes(:);ch=q.chords;info.chords(k)=size(ch,1);
 onC=find(abs(vecnorm(X6-c,2,2)-ringR)<=1e-9);info.circleNodes(k)=numel(onC);info.extraCircleNodes(k)=numel(setdiff(onC,v));
 ck.I1_count76=ck.I1_count76&&size(ch,1)==76&&numel(onC)==76;
 Q=X6(v,:);[~,o]=sort(mod(atan2(Q(:,2)-c(2),Q(:,1)-c(1)),2*pi));Q=Q(o,:);P=parentPolys{k};[~,op]=sort(mod(atan2(P(:,2)-c(2),P(:,1)-c(1)),2*pi));P=P(op,:);
 if size(P,1)==size(Q,1),info.maxParentDiff_mm(k)=max(abs(Q(:)-P(:)));ck.I2_parentCoordinates=ck.I2_parentCoordinates&&info.maxParentDiff_mm(k)<=1e-12;
 else,ck.I2_parentCoordinates=false;end
 okE=numel(setdiff(onC,v))==0&&all(v<=n3);
 for i=1:size(ch,1)
  m=find(key(:,1)==min(ch(i,:))&key(:,2)==max(ch(i,:)));
  okE=okE&&numel(m)==2&&E(m(1),3)==E(m(2),3)&&norm(X6(E(m(1),3),:)-.5*(X6(ch(i,1),:)+X6(ch(i,2),:)))<=1e-9&&numel(unique(own(el(m))))==2;
 end
 ck.I3_noUncontrolledNodes=ck.I3_noUncontrolledNodes&&okE;
 info.centroidOffset_mm(k)=norm(mean(X6(v,:),1)-c);
 ck.I4_ownershipCentroid=ck.I4_ownershipCentroid&&all(own(q.innerOwner)==k)&&all(own(q.outerOwner)==0)&&info.centroidOffset_mm(k)<=1e-6;
end
ck.I5_equalCountsAllRings=numel(unique(info.chords))==1;
K=struct('checks',ck,'info',info,'pass',all(cell2mat(struct2cell(ck))),'failed',{fieldnames(ck)'});K.failed=K.failed(~cell2mat(struct2cell(ck))');
end
