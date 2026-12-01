function R=g2_lp2b2_phase_audit(D,P,pol,guideRadius_mm)
%G2_LP2B2_PHASE_AUDIT  LP2-B2.1 copy of g2_lp0_phase_audit with the tip-guide radius as an ARGUMENT (derived by derive_exterior.py).
% guideRadius_mm = 15 reproduces the inherited audit (legacy family: the 15 mm tip guide must be free of ring owners / matrix only);
% guideRadius_mm = 3.3 (protected collar) is the envelope-family physical condition: the protected block and every q support must
% be free of ring owners, q clearance >= 1 mm unchanged. The radius enters exactly the two places where the inherited audit uses
% 15 mm: opts.tipGuideRadius_mm of g2_m4b_activation_verify and frozenGeometry.tipGuideRadius_mm of the material policy passed to
% the unchanged g2_material_phase_stage. Everything else is identical.
%G2_LP0_PHASE_AUDIT (inherited documentation follows)
% Re-map every mesh and independently verify all four activity masks, no FEM.
here=fileparts(fileparts(mfilename('fullpath')));pm=jsondecode(fileread(fullfile(here,'G2_MATERIAL_POLICY_v1.json')));
assert(pm.frozenGeometry.tipGuideRadius_mm==15,'G2LP2B2:HOLD_SOURCE','Material policy tip guide is not the inherited 15 mm.');pm.frozenGeometry.tipGuideRadius_mm=guideRadius_mm;
[PM,V,NC,geometry]=g2_material_phase_stage(D,pm,P);
R=struct('pass',false,'map',PM.pass,'legacyVerifier',V.pass,'legacyNegatives',NC.pass,'geometry',geometry);
if ~(PM.pass&&V.pass&&NC.pass),return,end
C=pol.geometry.centres_mm;geo=struct('centres',C,'holeR',6.35*ones(3,1),'ringR',19.05*ones(3,1));
O=g2_m4b_ring_owner_oracle(D.X6,D.T6,C,geo.holeR,geo.ringR,struct('onCircleTol_mm',1e-9));
R.ownerOracle=O.pass&&isequal(O.ownerOracle,PM.annulusOf);if ~R.ownerOracle,return,end
opts=struct('onCircleTol_mm',1e-9,'midsideTol_mm',1e-9,'areaRelTol',1e-12,'domainAreaRelTol',1e-9, ...
 'outerArea_mm2',508*203.2,'expectedChords',76,'E_matrix',3268.115,'nu',.35,'thickness_mm',12.7, ...
 'tip',P(end,:),'tipGuideRadius_mm',guideRadius_mm,'qOuterRadii_mm',pol.qAnnuli_mm(:,2),'minQClearance_mm',1, ...
 'twins',[D.upperBankT6(:),D.lowerBankT6(:)]);
mk=@(E)struct('E',E,'nu',.35,'plane','stress');R.cases=struct();
for k=1:4
 c=pol.cases(k);mask=reshape(c.mask,1,3);act=g2_m4b_ring_activation(PM.annulusOf,mask);
 mats=[mk(3268.115),mk(3268.115*c.ratio)];opts.contrast=c.ratio;
 if strcmp(c.id,'H'),opts.contrast='none';end
 A=g2_m4b_activation_verify(D.X6,D.T6,PM.annulusOf,act.phaseForAssembly,mask,mats,geo,opts);
 R.cases.(c.id)=rmfield(A,'ownerOracle');
end
R.activationNegatives=check_g2_m4b_activation_negatives(D,PM,geo,opts,mk);
R.pass=R.activationNegatives.pass&&all(arrayfun(@(c)R.cases.(c.id).pass,pol.cases));
R.clearanceGeometry=struct('centres',C,'ringPolygons',{{}},'holePolygons',{{}});
for h=1:3
 R.clearanceGeometry.ringPolygons{h}=D.X6(O.ringVertices{h},:);
 R.clearanceGeometry.holePolygons{h}=D.X6(O.holeVertices{h},:);
end
end
