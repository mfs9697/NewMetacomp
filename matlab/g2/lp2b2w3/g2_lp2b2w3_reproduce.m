function A=g2_lp2b2w3_reproduce(C,pr,W,outDir)
%G2_LP2B2W3_REPRODUCE  LP2-B2.1-WP3-PREP analytic preparation of the four S12 candidates (NO decsg, NO CAD, NO mesh, NO FEM).
%  A = g2_lp2b2w3_reproduce(C, pr, W, outDir)
% C       g2_lp2b1s11_context('Preflight',false)
% pr      the v2 readiness record G2_LP2B2_1_V2_READINESS.json (freeze pins, wp1 parameters and design records; SHA checked by the caller)
% W       the W3 preparation specification G2_LP2B2_1_W3_PREP_SPEC.json (controls of the future campaign, corrected soft2 parent pin; SHA checked
%         by the caller)
% outDir  fresh folder (must not exist)
% Per candidate in the fixed order H, stiff13, soft2, soft1 (no early stop: an analysis records all four):
%  1 pins: frozen record and raw S12 polyline; parent STATE and TERMINAL (SHA-256 = frozen record; soft2 = the corrected Issue #87 value)
%  2 the S12 polyline re-derived from the accepted parent STATE with the UNCHANGED g2_lp2_forecast (LP2-A3 caps raised by exactly one state)
%    and compared BITWISE with the frozen polyline; the signed MTS angle of g2_mts_direction(K_I, K_II); the terminal candidate polyline equal
%  3 raw exports for the independent Python reproduction: parent S11 polyline, tip tangent, [K_I K_II], re-derived S12 polyline, the six parent
%    ring / hole polygons of STATE clearanceGeometry (the input-contract parent exports)
%  4 g2_lp2b2v2_design (D01-D19, amended D03/D08, strengthened D13) compared with the v2 design record (family, pass, gate names, area, join)
%  5 seeding (pre-CAD, SeedOnly): the pinned g2_lp2b2v2_seedcheck with the W3 controls AND the W3 exterior g2_lp2b2v2d_exterior_mesh(...,
%    'SeedOnly',true) with the COMPLETE future exterior options (ring / hole parents, Hedge ring 1.75 / hole 0.31, Hgrad 1.10): both seed
%    records must be identical (the v2d additions act after seeding)
% Writes outDir/W3_ANALYSIS.json and outDir/export/*.f64 + RAW_INDEX.json.
assert(~isfolder(outDir),'G2LP2B2W3:HOLD_OVERWRITE','Output exists: %s',outDir);mkdir(outDir);xd=fullfile(outDir,'export');mkdir(xd);
pol=C.a3.policy;fz=pr.wp0.freeze;fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));prm=pr.wp1.parameters;op=W.controls;
assert(strcmpi(g2_sha256_file(fp(fz.record.path)),fz.record.sha256),'G2LP2B2W3:HOLD_SOURCE','Frozen record changed.');
F=jsondecode(fileread(fp(fz.record.path)));IX=struct('file',{},'shape',{},'class',{});
A=struct('schema','NewMetacomp.G2.LP2B2_1.W3Analysis.v1','meshesGenerated',0,'s12CadBuilt',false,'physicalSolves',0,'cases',struct());
p12=pol;p12.caps.maxStateIndex=pol.caps.maxStateIndex+1;p12.caps.maxArcLength_mm=pol.caps.maxArcLength_mm+pol.caps.increment_mm;
for id=reshape(cellstr(W.order),1,[])
 c=id{1};cs=F.cases.(c);pin=W.parentPins.(c);
 rawp=fp(fz.polylines.(c).path);assert(strcmpi(g2_sha256_file(rawp),fz.polylines.(c).sha256),'G2LP2B2W3:HOLD_SOURCE','Polyline changed.');
 fid=fopen(rawp,'r','l');x=fread(fid,inf,'float64');fclose(fid);Pf=reshape(x,[],2);
 [St,sh,okS]=g2_trajectory_record('read',fp(cs.stateFile));[Tr,th,okT]=g2_trajectory_record('read',fp(cs.terminalFile));
 sd=fileparts(fp(cs.stateFile));lk=struct();for f={'MESH','PHASE','SOLUTION'},lk.(f{1})=lower(g2_sha256_file(fullfile(sd,[f{1} '.mat'])));end
 ids=struct('stateSHA256',lower(sh),'terminalSHA256',lower(th),'stateEqualsPin',strcmpi(sh,pin.state),'terminalEqualsPin',strcmpi(th,pin.terminal), ...
  'stateEqualsFrozenRecord',strcmpi(sh,cs.stateSHA256),'terminalEqualsFrozenRecord',strcmpi(th,cs.terminalSHA256),'stateManifestOK',okS,'terminalManifestOK',okT, ...
  'linkedSHA256',lk,'linksMatchState',strcmpi(St.meshSHA256,lk.MESH)&&strcmpi(St.phaseSHA256,lk.PHASE)&&strcmpi(St.solutionSHA256,lk.SOLUTION), ...
  'terminalParentEqualsState',strcmpi(Tr.parentSHA256,sh),'terminalClassification',Tr.classification,'candidateClassification',Tr.candidate.classification);
 Fc=g2_lp2_forecast(St,p12);P=Fc.polyline_mm;M=g2_mts_direction(St.KI,St.KII);
 t=(P(end,:)-P(end-1,:))/norm(P(end,:)-P(end-1,:));
 rep=struct('bitwiseEqualsFrozen',isequal(P,Pf),'bitwiseEqualsTerminalCandidate',isequal(P,Tr.candidate.polyline_mm),'parentPrefix',isequal(P(1:end-1,:),St.polyline_mm), ...
  'vertices',size(P,1),'arc_mm',sum(vecnorm(diff(P),2,2)),'tip_mm',P(end,:),'tangent',t,'parentTip_mm',St.polyline_mm(end,:),'parentTangent',St.tangent, ...
  'KI',St.KI,'KII',St.KII,'mtsTheta_deg',M.theta_deg,'mtsStatus',M.status,'tipEqualsFrozenRecord',isequal(P(end,:),reshape(cs.forecast.tip_mm,1,2)));
 IX=ex64(IX,xd,[c '_S11_poly'],St.polyline_mm);IX=ex64(IX,xd,[c '_S11_tangent'],St.tangent);IX=ex64(IX,xd,[c '_K'],[St.KI,St.KII]);IX=ex64(IX,xd,[c '_S12_poly'],P);
 rp=St.clearanceGeometry.ringPolygons;hp=St.clearanceGeometry.holePolygons;
 for h=1:3,IX=ex64(IX,xd,sprintf('%s_ring%d',c,h),rp{h});IX=ex64(IX,xd,sprintf('%s_hole%d',c,h),hp{h});end
 Dz=g2_lp2b2v2_design(P,reshape(cs.mask,1,3),pol,prm,rp);dr=pr.wp1.designRecords.(c);
 same=strcmp(Dz.family,dr.family)&&isequal(Dz.pass,dr.pass)&&abs(Dz.info.envelopeArea_mm2-dr.envelopeArea_mm2)<=1e-9&& ...
  abs(Dz.info.minJoinDistance_mm-dr.minJoinDistance_mm)<=1e-9&&isequal(sort(fieldnames(Dz.gates)),sort(cellstr(dr.gateNames)));
 S=g2_lp2b2v2_seedcheck(P,t,12,Dz.envelope,op);
 xo={'BottomVertices_mm',op.BottomVertices_mm(:).','TopVertices_mm',op.TopVertices_mm,'TipGuideHface_mm',op.TipGuideHface_mm,'SeedSpacing_mm',op.SeedSpacing_mm, ...
  'Envelope',Dz.envelope,'EnvelopeHface_mm',op.EnvelopeHface_mm,'MaxArcSpan_rad',op.MaxArcSpan_rad,'Hmin_mm',op.Hmin_mm,'Hmax_mm',op.Hmax_mm,'Hgrad',op.Hgrad, ...
  'Hedge_mm',op.Hedge_mm,'GuideHface_mm',op.GuideHface_mm,'RingParents',rp,'RingHedge_mm',op.RingHedge_mm,'HoleParents',hp,'HoleHedge_mm',op.HoleHedge_mm};
 [~,X2]=evalc('g2_lp2b2v2_exterior_mesh(P,''ExpectedVertices'',14,''ExpectedTangent'',t,''BottomVertices_mm'',op.BottomVertices_mm(:).'',''TopVertices_mm'',op.TopVertices_mm,''SeedSpacing_mm'',op.SeedSpacing_mm,''Hmin_mm'',op.Hmin_mm,''Hedge_mm'',op.Hedge_mm,''Envelope'',Dz.envelope,''SeedOnly'',true)');
 [~,X4]=evalc('g2_lp2b2v2d_exterior_mesh(P,''ExpectedVertices'',14,''ExpectedTangent'',t,xo{:},''SeedOnly'',true)');
 seedSame=isfield(X2,'seedRecord')&&isfield(X4,'seedRecord')&&isequal(X2.seedRecord,X4.seedRecord)&&strcmp(X4.stage,'SEED_ONLY_READY');
 sr=X4.seedRecord;IX=ex64(IX,xd,[c '_seedUpper'],sr.upperSeed);IX=ex64(IX,xd,[c '_seedLower'],sr.lowerSeed);IX=ex64(IX,xd,[c '_seedStationsUL'],sr.stationsUL);
 A.cases.(c)=struct('identity',ids,'reproduction',rep,'design',struct('family',Dz.family,'pass',Dz.pass,'gates',Dz.gates,'failedGates',{Dz.failedGates}, ...
  'info',Dz.info,'predictions',Dz.predictions,'envelope',Dz.envelope),'designEqualsV2Record',same,'seed',S,'seedV2dEqualsV2',seedSame, ...
  'seedV2dStage',X4.stage,'seedV2dSummary',struct('seedSpacing_mm',X4.summary.seedSpacing_mm,'minSeedSpacing_mm',X4.summary.minSeedSpacing_mm, ...
  'seedsPerSegment',X4.summary.seedsPerSegment,'envelopeCrossingPairs',X4.summary.envelopeCrossingPairs,'guideCrossingPairs',X4.summary.guideCrossingPairs), ...
  'pass',ids.stateEqualsPin&&ids.terminalEqualsPin&&ids.stateEqualsFrozenRecord&&ids.terminalEqualsFrozenRecord&&ids.stateManifestOK&&ids.terminalManifestOK&&ids.linksMatchState&&ids.terminalParentEqualsState&&rep.bitwiseEqualsFrozen&& ...
  rep.bitwiseEqualsTerminalCandidate&&rep.parentPrefix&&rep.tipEqualsFrozenRecord&&strcmp(M.status,'OK')&&same&&Dz.pass&&S.pass&&seedSame);
 fprintf('W3_ANALYSIS %s ids=%d/%d bitwise=%d design=%d [%s] same=%d seed=%d v2d=%d minU=%.6f minL=%.6f pass=%d\n',c,ids.stateEqualsPin,ids.terminalEqualsPin, ...
  rep.bitwiseEqualsFrozen,Dz.pass,strjoin(Dz.failedGates,','),same,S.pass,seedSame,S.minSpacingUpper_mm,S.minSpacingLower_mm,A.cases.(c).pass);
end
A.pass=all(arrayfun(@(c)A.cases.(c{1}).pass,reshape(cellstr(W.order),1,[])));
A.outcome='W3_ANALYTIC_READY';if ~A.pass,A.outcome='HOLD_LP2B2_1_W3_ANALYTIC';end
fid=fopen(fullfile(xd,'RAW_INDEX.json'),'w');fwrite(fid,jsonencode(IX,'PrettyPrint',true),'char');fclose(fid);
fid=fopen(fullfile(outDir,'W3_ANALYSIS.json'),'w');fwrite(fid,jsonencode(A,'PrettyPrint',true),'char');fclose(fid);
fprintf('W3_ANALYSIS_RESULT %s\n',A.outcome);
end

function IX=ex64(IX,d,name,x)
fid=fopen(fullfile(d,[name '.f64']),'w','l');fwrite(fid,double(x(:)),'float64');fclose(fid);IX(end+1)=struct('file',[name '.f64'],'shape',size(x),'class',class(x));
end
