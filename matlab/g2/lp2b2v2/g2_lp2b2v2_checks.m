function [ck,R]=g2_lp2b2v2_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz)
%G2_LP2B2V2_CHECKS  Preregistered checks of ONE LP2-B2.1 v2 pilot mesh (zero FEM, no mesh generation, no write). PROSPECTIVE.
%  [ck, R] = g2_lp2b2v2_checks(D, P, t, k, mask, cs, Ref, C, pr, Dz)
% = every check of the unchanged v1 g2_lp2b2_checks (Q, B, A, L, E groups; legacy gates must equal their predictions, all others pass
% individually) PLUS:
%  C_P0..C_P7  the v2 envelope-family phase/clearance contract (g2_lp2b2v2_phase_contract) on the actual pilot mesh
%  L06_legacyStageAttribution  the unchanged material phase-stage verifier fails EXACTLY by {'tipGuideMatrixOnly'} when a ring vertex lies
%              within 15 mm of the tip (H, stiff13, soft2 expected), and passes otherwise (soft1 expected); no other failing sub-check
%  L07_legacyCopy15EqualsInherited  the derived 15 mm copy equals the unchanged audit on this mesh
%  S01_actualSeedSpacingBothBanks  minimum consecutive seed spacing of the mesh's actual seed record >= Hmin on BOTH banks
[ck,R]=g2_lp2b2_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz);
names={'C_P0_copy3p3','C_P1_blockMatrix','C_P2_qSupportMatrix','C_P3_ringClearance','C_P4_wholeElements','C_P5_ownerMap','C_P6_singleRing', ...
 'C_P7_physical','L06_legacyStageAttribution','L07_legacyCopy15EqualsInherited','S01_actualSeedSpacingBothBanks'};
for f=names,ck.(f{1})=false;end
if isfield(D,'X3')&&D.pass
 try
  Kc=g2_lp2b2v2_phase_contract(D,P,C);R.contract=Kc;
  m=struct('P0_copy3p3','C_P0_copy3p3','P1_blockMatrix','C_P1_blockMatrix','P2_qSupportMatrix','C_P2_qSupportMatrix','P3_ringClearance','C_P3_ringClearance', ...
   'P4_wholeElements','C_P4_wholeElements','P5_ownerMap','C_P5_ownerMap','P6_singleRing','C_P6_singleRing','P7_physical','C_P7_physical');
  f=fieldnames(Kc.checks);for i=1:numel(f),ck.(m.(f{i}))=Kc.checks.(f{i});end
  cen=C.a3.policy.geometry.centres_mm;within=false;
  for h=1:3,v=abs(vecnorm(D.X6-cen(h,:),2,2)-19.05)<=1e-9;within=within||any(vecnorm(D.X6(v,:)-P(end,:),2,2)<15);end
  if within,ck.L06_legacyStageAttribution=~Kc.legacy.stageVerifierPass&&isequal(sort(cellstr(Kc.legacy.stageVerifierFailed)),{'tipGuideMatrixOnly'});
  else,ck.L06_legacyStageAttribution=Kc.legacy.stageVerifierPass;end
  ck.L07_legacyCopy15EqualsInherited=Kc.legacy.copy15EqualsInherited;
 catch ME
  R.contractError=[ME.identifier ': ' ME.message];
 end
end
if isfield(D,'exterior')&&isfield(D.exterior,'seedRecord')
 sr=D.exterior.seedRecord;ck.S01_actualSeedSpacingBothBanks=min(sr.minSpacingUpper_mm,sr.minSpacingLower_mm)>=pr.pilot.controls.Hmin_mm;
 R.seed=struct('minSpacingUpper_mm',sr.minSpacingUpper_mm,'minSpacingLower_mm',sr.minSpacingLower_mm,'upperAt',sr.minSpacingUpperAt,'lowerAt',sr.minSpacingLowerAt);
end
end
