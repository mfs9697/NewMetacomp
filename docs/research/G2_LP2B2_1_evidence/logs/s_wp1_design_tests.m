% LP2-B2.1 WP1 (zero FEM, NO generateMesh): analytic design records of the four frozen S12 targets + geometry-only controls.
ex='<repo>';
[~,c]=system(['git -C "',ex,'" rev-parse HEAD']);fprintf('SOURCE_COMMIT=%s\n',strtrim(c));
[~,st]=system(['git -C "',ex,'" status --porcelain --untracked-files=all']);fprintf('SOURCE_STATUS=[%s]\n',strtrim(st));
restoredefaultpath;g2d=fullfile(ex,'matlab','g2');addpath(fullfile(g2d,'lp2b1s11','campaign'));addpath(fullfile(g2d,'lp2b2'));
prm=struct('tipGuideRadius_mm',15,'buffer_mm',1,'minGap_mm',1,'minCadEdge_mm',1.5,'channelHalfWidth_mm',0.02,'rimRadius_mm',3.3, ...
 'Hmin_mm',0.12,'maxArcSpan_rad',pi/2,'plateMargin_mm',1,'otherRingMargin_mm',1);
try
 C=g2_lp2b1s11_context('Preflight',false);pol=C.a3.policy;
 od=fullfile(ex,'outputs','g2_lp2b2_1_v1','wp1_design_v1');assert(~isfolder(od));mkdir(od);
 F=jsondecode(fileread(fullfile(ex,'outputs','g2_lp2b2_1_v1','wp0_freeze_v1','S12_CANDIDATES.json')));
 DR=struct('schema','NewMetacomp.G2.LP2B2_1.DesignRecords.v1','parameters',prm,'meshesGenerated',0,'cases',struct());
 for id={'H','stiff13','soft2','soft1'}
  cs=F.cases.(id{1});St=g2_trajectory_record('read',fullfile(ex,strrep(cs.stateFile,'/',filesep)));
  p12=pol;p12.caps.maxStateIndex=12;p12.caps.maxArcLength_mm=pol.caps.maxArcLength_mm+pol.caps.increment_mm;
  Fc=g2_lp2_forecast(St,p12);P=Fc.polyline_mm;
  Dz=g2_lp2b2_design(P,reshape(cs.mask,1,3),pol,prm,St.clearanceGeometry.ringPolygons);
  DR.cases.(id{1})=struct('family',Dz.family,'pass',Dz.pass,'gates',Dz.gates,'failedGates',{Dz.failedGates},'info',Dz.info,'predictions',Dz.predictions, ...
   'envelope',rmfield(Dz.envelope,{}),'legacyGuardGap_mm',Dz.legacyGuard.gap_mm);
  fprintf('DESIGN %s family=%s pass=%d failed=[%s] area=%.6f addArea=%.3f minJoin=%.4f mis=%.3g pieces=%.4f K9pred=%d ownerPred=%d\n',id{1},Dz.family,Dz.pass, ...
   strjoin(Dz.failedGates,','),Dz.info.envelopeArea_mm2,Dz.info.additionalRefinedArea_mm2,Dz.info.minJoinDistance_mm,Dz.info.predictedMismatch_mm, ...
   min([Dz.info.predictedPieces.length]),Dz.predictions.K9_tip15_vs_3R,Dz.predictions.legacyOwnerFree15_pass_ifPolygonsUnchanged);
 end
 fid=fopen(fullfile(od,'DESIGN_RECORDS.json'),'w');fwrite(fid,jsonencode(DR,'PrettyPrint',true),'char');fclose(fid);
 T=g2_lp2b2_tests(C,prm,fullfile(ex,'outputs','g2_lp2b2_1_v1','wp1_tests_v1'));
catch ME
 fprintf(2,'WP1_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
