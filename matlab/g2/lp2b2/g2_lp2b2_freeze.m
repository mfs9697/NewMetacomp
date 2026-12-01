function F=g2_lp2b2_freeze(C,outDir)
%G2_LP2B2_FREEZE  LP2-B2.1 WP0: freeze the four ACTUAL information-only S12 candidates (read-only on records; zero FEM, no mesh).
%  F = g2_lp2b2_freeze(C, outDir)
% C       g2_lp2b1s11_context('Preflight',false) (source lock: the unchanged S10 context reproduces the accepted S10 token,
%         every S11 pin is verified); C.a3.policy is the LP2-A3 policy of the original forecasts and guard.
% outDir  fresh folder (must not exist): S12_CANDIDATES.json and raw little-endian float64 exports (RAW_INDEX.json).
% For H, stiff13, soft2 (original LP2-A3 run) and soft1 (accepted LP2-B1-S11 run), in this order:
%  1 the accepted S11 STATE (sole parent) and the TERMINAL: SHA-256 = pin of Issue #85 (soft2: the issue string has 63 hex digits;
%    the 64-digit record SHA is compared and the discrepancy is reported), manifests valid, STATE links to MESH/PHASE/SOLUTION
%    equal to the actual files, TERMINAL.parentSHA256 = STATE SHA, classification CAMPAIGN_LIMIT_REACHED, information only;
%  2 the S12 forecast recomputed with the UNCHANGED g2_lp2_forecast and the LP2-A3 caps raised by exactly one state (as
%    g2_lp2a3_chain), bitwise equal to the TERMINAL candidate polyline;
%  3 the candidate clearance and classification recomputed with the UNCHANGED g2_lp0_clearance and g2_lp2a3_classify on the
%    parent's clearance geometry, equal to the TERMINAL (metrics isequal, classification string); the original 1 mm guard
%    (g2_lp2a3_guard) gaps and attributions recorded unchanged;
%  4 exports: candidate polyline and tangent, parent polyline, the parent's actual ring and hole polygons.
% Nothing here admits, meshes or solves; nothing here changes the legacy guard.
assert(~isfolder(outDir),'G2LP2B2:HOLD_OVERWRITE','Output exists: %s',outDir);
pol=C.a3.policy;p12=pol;p12.caps.maxStateIndex=pol.caps.maxStateIndex+1;p12.caps.maxArcLength_mm=pol.caps.maxArcLength_mm+pol.caps.increment_mm;
a3='outputs/g2_lp2a3_paths_v1/run_lp2a3_s9_s11_v1';s11='outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1';
K=struct('id',{'H','stiff13','soft2','soft1'},'mask',{[0 0 0],[1 0 1],[0 1 0],[1 0 0]},'ratio',{1,2,.5,.5}, ...
 'root',{a3,a3,a3,s11}, ...
 'parentPin',{'591c894b68e29751dbd8b06b5af50a6ce832e5b2bcf82c3c1052784d61781e7f','dfe386d5a48f0421489715a2b050b8dda960c5535c8b6c53151441107160599f', ...
  '77f0916df6b2d8f42c007836ab163065c0bebecd94f333ac7fb0fb791d51c1a','71deed2b8e742b2c20e3ef0bcd04f867636e325f00602fae480c50bf2419b5f0'}, ...
 'terminalPin',{'5dfc398f5ecf4881c9177d0f0be775331f7a475ea124e2f7acc255ceb038d197','26dd99bdca58f8096fbc462ca84b78b612c4401387be72542bb13c413c36ac07', ...
  '1866fee8fdd3fd576d72fd28b082f73d16e76b837103a5846b5520e982d55dc1','5f8ee80e44be22af5b327ac1df51bbb3d2691bd5c1905aafc39d96268cfad635'}, ...
 'tipPin',{[118.41326101517032,70.16742796998204],[118.36404023088942,70.24276852840778],[118.74660097116804,70.03276762451665],[118.15878234437274,70.18966482659393]}, ...
 'gapPin',{-0.06177869703875061,-0.011774069123074327,-0.3961046801657666,0.19290231178521466}, ...
 'ring1NominalPin',{14.93822130296125,14.988225930876926,14.603895319834233,15.192902311785215});
mkdir(outDir);raw=fullfile(outDir,'raw');mkdir(raw);IX=struct('file',{},'shape',{},'class',{});
F=struct('schema','NewMetacomp.G2.LP2B2_1.S12Candidates.v1','physicalSolves',0,'meshes',0,'policySHA256',C.policySHA256,'token',C.token, ...
 'a3PolicyCaps',pol.caps,'forecastCaps',p12.caps,'cases',struct());
fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));
for i=1:4
 k=K(i);sd=fullfile(fp(k.root),k.id,'S11');
 [St,sh,okS]=g2_trajectory_record('read',fullfile(sd,'STATE.mat'));[Tr,th,okT]=g2_trajectory_record('read',fullfile(fp(k.root),k.id,'TERMINAL.mat'));
 sh=lower(sh);th=lower(th);
 c=struct('id',k.id,'mask',k.mask,'ratio',k.ratio,'stateFile',[k.root '/' k.id '/S11/STATE.mat'],'terminalFile',[k.root '/' k.id '/TERMINAL.mat'], ...
  'stateSHA256',sh,'terminalSHA256',th,'stateManifestOK',okS,'terminalManifestOK',okT);
 c.parentPinIssue=k.parentPin;c.parentPinIssueHexDigits=numel(k.parentPin);c.parentEqualsIssuePin=strcmp(sh,k.parentPin);
 c.parentIssuePinIsTranscriptionOfRecord=~c.parentEqualsIssuePin&&numel(k.parentPin)==63&&numel(sh)==64&&isSubsequence(k.parentPin,sh);
 c.terminalEqualsIssuePin=strcmp(th,k.terminalPin);
 lk=struct();for f={'MESH','PHASE','SOLUTION'},lk.(f{1})=lower(g2_sha256_file(fullfile(sd,[f{1} '.mat'])));end
 c.links=struct('mesh',strcmpi(St.meshSHA256,lk.MESH),'phase',strcmpi(St.phaseSHA256,lk.PHASE),'solution',strcmpi(St.solutionSHA256,lk.SOLUTION));
 c.linkedSHA256=lk;
 c.terminal=struct('classification',Tr.classification,'parentEqualsState',strcmpi(Tr.parentSHA256,sh),'informationOnly',isequal(Tr.candidateIsInformationOnly,true), ...
  'interfaceEncounter',Tr.interfaceEncounter,'physicalArrest',Tr.physicalArrest,'lastAcceptedState',Tr.lastAcceptedState,'candidateClassification',Tr.candidate.classification);
 c.parent=struct('stateIndex',St.stateIndex,'caseId',St.caseId,'mask',reshape(St.mask,1,3),'ratio',St.ratio,'arc_mm',getf(St,'arc_mm'),'tip_mm',getf(St,'tip_mm'), ...
  'tangent',St.tangent,'KI',St.KI,'KII',St.KII,'MTS_deg',St.MTS_deg);
 Fc=g2_lp2_forecast(St,p12);P=Fc.polyline_mm;tip=P(end,:);tn=(P(end,:)-P(end-1,:))/norm(P(end,:)-P(end-1,:));
 M=g2_mts_direction(St.KI,St.KII);
 c.forecast=struct('polylineBitwiseEqualsTerminal',isequal(P,Tr.candidate.polyline_mm),'vertices',size(P,1),'arc_mm',sum(vecnorm(diff(P),2,2)), ...
  'tip_mm',tip,'tangent',tn,'heading_deg',atan2d(tn(2),tn(1)),'mtsTheta_deg',M.theta_deg,'mtsStatus',M.status, ...
  'mtsStationarity',M.stationarityResidual_rel,'tipEqualsIssuePin',isequal(tip,k.tipPin),'parentPolylinePrefix',isequal(P(1:end-1,:),St.polyline_mm));
 geom=St.clearanceGeometry;Rc=g2_lp0_clearance(P(1:end-1,:),tip,geom,pol);Tc=g2_lp2a3_classify(Rc,k.mask,pol,tip);G=g2_lp2a3_guard(tip,k.mask,pol);
 c.legacy=struct('clearancePass',Rc.pass,'clearanceReasons',{Rc.reasons},'clearanceMetricsEqualTerminal',isequal(Rc.metrics,Tr.candidate.clearance), ...
  'classification',Tc.classification,'classificationEqualsTerminal',strcmp(Tc.classification,Tr.candidate.classification), ...
  'guardGap_mm',G.gap_mm,'guardPass',G.pass,'guardConstraints',G.constraints,'gap1EqualsIssuePin',G.gap_mm(1)==k.gapPin, ...
  'ring1NominalEqualsIssuePin',Rc.metrics.tipToNominalRing_mm(1)==k.ring1NominalPin,'metrics',Rc.metrics);
 c.pass=okS&&okT&&(c.parentEqualsIssuePin||c.parentIssuePinIsTranscriptionOfRecord)&&c.terminalEqualsIssuePin&&all(cell2mat(struct2cell(c.links)))&& ...
  c.terminal.parentEqualsState&&strcmp(c.terminal.classification,'CAMPAIGN_LIMIT_REACHED')&&c.terminal.informationOnly&& ...
  ~c.terminal.interfaceEncounter&&~c.terminal.physicalArrest&&c.forecast.polylineBitwiseEqualsTerminal&&c.forecast.tipEqualsIssuePin&& ...
  c.forecast.parentPolylinePrefix&&strcmp(M.status,'OK')&&c.legacy.clearanceMetricsEqualTerminal&&c.legacy.classificationEqualsTerminal&& ...
  c.legacy.gap1EqualsIssuePin&&c.legacy.ring1NominalEqualsIssuePin&&isequal(St.mask(:).',k.mask);
 F.cases.(k.id)=c;
 IX=ex64(IX,raw,[k.id '_S12_poly'],P);IX=ex64(IX,raw,[k.id '_S12_tangent'],tn);IX=ex64(IX,raw,[k.id '_S11_poly'],St.polyline_mm);
 for h=1:3,IX=ex64(IX,raw,sprintf('%s_ring%d',k.id,h),geom.ringPolygons{h});IX=ex64(IX,raw,sprintf('%s_hole%d',k.id,h),geom.holePolygons{h});end
 fprintf('G2_LP2B2_FREEZE %s state=%s.. term=%s.. links=%d forecast=%d legacy=%s(%d) gap1=%+.6f pass=%d\n',k.id,sh(1:8),th(1:8), ...
  all(cell2mat(struct2cell(c.links))),c.forecast.polylineBitwiseEqualsTerminal,Tc.classification,c.legacy.classificationEqualsTerminal,G.gap_mm(1),c.pass);
end
F.pass=all(arrayfun(@(k)F.cases.(k.id).pass,K));F.order={K.id};
F.geometry=struct('centres_mm',pol.geometry.centres_mm,'ringR_mm',pol.geometry.ringR_mm,'holeR_mm',pol.geometry.holeR_mm,'plate_mm',pol.geometry.plate_mm, ...
 'tipGuideRadius_mm',pol.ringProximityGuard.guideRadius_mm,'guard',pol.ringProximityGuard,'qAnnuli_mm',pol.qAnnuli_mm);
wj(fullfile(outDir,'S12_CANDIDATES.json'),F);wj(fullfile(raw,'RAW_INDEX.json'),IX);
fprintf('G2_LP2B2_FREEZE_RESULT pass=%d\n',F.pass);
end

function v=getf(S,f),if isfield(S,f),v=S.(f);else,v=[];end,end
function ok=isSubsequence(a,b)
j=1;for i=1:numel(b),if j<=numel(a)&&a(j)==b(i),j=j+1;end,end;ok=j>numel(a);
end
function IX=ex64(IX,raw,name,x)
f=fullfile(raw,[name '.f64']);fid=fopen(f,'w','l');fwrite(fid,double(x(:)),'float64');fclose(fid);
IX(end+1)=struct('file',[name '.f64'],'shape',size(x),'class',class(x));
end
function wj(f,S),fid=fopen(f,'w');fwrite(fid,jsonencode(S,'PrettyPrint',true),'char');fclose(fid);end
