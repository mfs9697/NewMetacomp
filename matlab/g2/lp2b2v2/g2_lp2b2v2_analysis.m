function A=g2_lp2b2v2_analysis(C,pr,outDir)
%G2_LP2B2V2_ANALYSIS  Four-candidate analytic verification of LP2-B2.1 v2 (pure analytic design + PRE-CAD actual seeding; no decsg/CAD for
% S12, no mesh, no FEM). Run only after preregistration v2 is committed; pr = that preregistration (its SHA-256 checked by the caller).
%  A = g2_lp2b2v2_analysis(C, pr, outDir)
% Per candidate in the preregistered order: frozen record and polyline (pins), the polyline re-derived with the unchanged g2_lp2_forecast
% (caps + 1) bitwise, g2_lp2b2v2_design (D01-D19 with the amended D03/D08 and strengthened D13), g2_lp2b2v2_seedcheck (the actual
% inherited seeding, SeedOnly), pass = design pass AND seed pass. No early stop: all four are recorded (analysis, not a pilot); any failure
% makes the outcome HOLD. Writes outDir/V2_ANALYSIS.json (fresh folder).
assert(~isfolder(outDir),'G2LP2B2:HOLD_OVERWRITE','Output exists: %s',outDir);mkdir(outDir);
pol=C.a3.policy;fz=pr.wp0.freeze;fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));prm=pr.wp1.parameters;op=pr.pilot.controls;
assert(strcmpi(g2_sha256_file(fp(fz.record.path)),fz.record.sha256),'G2LP2B2:HOLD_SOURCE','Frozen record changed.');
F=jsondecode(fileread(fp(fz.record.path)));
A=struct('schema','NewMetacomp.G2.LP2B2_1.V2Analysis.v1','meshesGenerated',0,'s12CadBuilt',false,'physicalSolves',0,'cases',struct());
p12=pol;p12.caps.maxStateIndex=pol.caps.maxStateIndex+1;p12.caps.maxArcLength_mm=pol.caps.maxArcLength_mm+pol.caps.increment_mm;
for id=reshape(cellstr(pr.pilot.order),1,[])
 cs=F.cases.(id{1});rawp=fp(fz.polylines.(id{1}).path);assert(strcmpi(g2_sha256_file(rawp),fz.polylines.(id{1}).sha256),'G2LP2B2:HOLD_SOURCE','Polyline changed.');
 fid=fopen(rawp,'r','l');x=fread(fid,inf,'float64');fclose(fid);P=reshape(x,[],2);
 [St,sh]=g2_trajectory_record('read',fp(cs.stateFile));assert(strcmpi(sh,cs.stateSHA256),'G2LP2B2:HOLD_SOURCE','Parent changed.');
 Fc=g2_lp2_forecast(St,p12);assert(isequal(Fc.polyline_mm,P),'G2LP2B2:HOLD_SOURCE','Re-derived polyline differs.');
 t=(P(end,:)-P(end-1,:))/norm(P(end,:)-P(end-1,:));
 Dz=g2_lp2b2v2_design(P,reshape(cs.mask,1,3),pol,prm,St.clearanceGeometry.ringPolygons);
 S=g2_lp2b2v2_seedcheck(P,t,12,Dz.envelope,op);
 A.cases.(id{1})=struct('stateSHA256',sh,'design',struct('family',Dz.family,'pass',Dz.pass,'gates',Dz.gates,'failedGates',{Dz.failedGates}, ...
  'info',Dz.info,'predictions',Dz.predictions,'envelope',Dz.envelope),'seed',S,'pass',Dz.pass&&S.pass);
 fprintf('V2_ANALYSIS %s family=%s design=%d [%s] seed=%d stage=%s minU=%.6f minL=%.6f vtx U/L/mean=%.6f/%.6f/%.6f mis=%.6f join=%.4f piece=%.4f area=%.6f\n', ...
  id{1},Dz.family,Dz.pass,strjoin(Dz.failedGates,','),S.pass,S.stage,S.minSpacingUpper_mm,S.minSpacingLower_mm,Dz.info.upperCrossingToVertex_mm, ...
  Dz.info.lowerCrossingToVertex_mm,Dz.info.crossingToPolylineVertex_mm,Dz.info.predictedMismatch_mm,Dz.info.minJoinDistance_mm, ...
  min([Dz.info.predictedPieces.length]),Dz.info.envelopeArea_mm2);
end
A.pass=all(arrayfun(@(c)A.cases.(c{1}).pass,reshape(cellstr(pr.pilot.order),1,[])));
A.outcome='V2_DESIGN_READY';if ~A.pass,A.outcome='HOLD_LP2B2_1_V2_DESIGN';end
fid=fopen(fullfile(outDir,'V2_ANALYSIS.json'),'w');fwrite(fid,jsonencode(A,'PrettyPrint',true),'char');fclose(fid);
fprintf('V2_ANALYSIS_RESULT %s\n',A.outcome);
end
