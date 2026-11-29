function [ck,R,Ki,Kh]=g2_lp2b2v2d_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,parentPolys,holeParents)
%G2_LP2B2V2D_CHECKS  v2d copy of g2_lp2b2v2c_checks (derived by lp2b2v2d_derive.py, LP2-B2.1-WP2-R5A): identical, plus
% Kh = g2_lp2b2v2d_hole_check (H1-H5, 152 expected) against the ACTUAL parent hole polygons holeParents. PROSPECTIVE.
%G2_LP2B2V2C_CHECKS  v2c checks of ONE mesh (zero FEM, no mesh generation, no write). PROSPECTIVE (LP2-B2.1-WP2-R3B).
%  [ck, R, Ki] = g2_lp2b2v2c_checks(D, P, t, k, mask, cs, Ref, C, pr, Dz, parentPolys)
% ck, R  = the UNCHANGED 64 preregistered checks and records of g2_lp2b2v2_checks (same arguments; nothing relaxed or re-thresholded)
% Ki     = the ADDITIONAL interface checks I1-I5 of g2_lp2b2v2c_interface_check_v2 against the actual parent polygons (phase map recomputed with
%          the material-policy tolerances, exactly as the inherited checks do)
[ck,R]=g2_lp2b2v2_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz);
Ki=struct('pass',false,'failed',{{'NO_MESH'}});Kh=Ki;
if isfield(D,'X6')
 pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
 [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
 Ki=g2_lp2b2v2c_interface_check_v2(D.X6,D.T6,PM,g.centres_mm,19.05,parentPolys);Ki.phaseMapPass=PM.pass;Ki.phaseMapMessage=PM.message;
 Kh=g2_lp2b2v2d_hole_check(D.X6,D.T6,PM.annulusOf,g.centres_mm,6.35,holeParents,152);
end
end
