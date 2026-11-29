function C=g2_lp2b1s11_context(varargin)
%G2_LP2B1S11_CONTEXT  Read-only context of the PROSPECTIVE campaign G2-LP2B1-S11-001 (one soft1 S11 admission and
% solve at 0.40 mm). No mesh, FEM, folder or record. Fails closed with G2LP2B1S11:HOLD_SOURCE.
%  C = g2_lp2b1s11_context()                     normal preflight (g2_lp0_preflight; inherited 5 GiB guard unchanged)
%  C = g2_lp2b1s11_context('Preflight',false)    read-only replay and zero-FEM tests only (never a physical call)
%  C = g2_lp2b1s11_context(...,'PolicyFile',f)   zero-FEM tests only: f must lie under tempdir
% Checks: (1) the UNCHANGED g2_lp2b1s10_context (accepted S10 policy, every inherited source folder, every S10 pin)
% recomputes exactly the token of the accepted campaign G2-LP2B1-S10-001, i.e. the inherited code is the code of the
% accepted S10 solve; (2) the S11 policy files and the WP1 preregistration against their pins; the inherited source
% digests equal the policy pins; the lp2b1s11 (WP1) digest equals the preregistered pin and the campaign digest equals
% its pin; (3) geometry, q annuli, BVP, resources, ring guard and mesh options equal LP2-A3; target and parent equal the
% preregistration; (4) every parent, qualification (WP0/WP1) and S10 campaign evidence file against its pin.
% The token binds the policy, all eleven source digests, the parent manifest, the qualification manifest and the S10
% campaign evidence manifest.
ip=inputParser;addParameter(ip,'Preflight',true,@islogical);addParameter(ip,'PolicyFile','',@ischar);parse(ip,varargin{:});
md=fileparts(mfilename('fullpath'));s11=fileparts(md);here=fileparts(s11);repo=fileparts(fileparts(here));
addpath(fullfile(here,'lp2b1s10'));addpath(s11);addpath(md);
SRC='G2LP2B1S11:HOLD_SOURCE';
C10=g2_lp2b1s10_context('Preflight',false);C3=C10.a3;a3=C3.policy;   % also sets the inherited paths (g2, lp2, ..., lp2b1s10)
if ip.Results.Preflight
 Pf=g2_lp0_preflight();assert(Pf.pass,'G2LP2B1S11:Preflight','%s: %s (RAM %.6f GiB)',Pf.status,Pf.cause,Pf.freePhysicalRAM_GiB);
else
 Pf=struct('pass',false,'status','SKIPPED_READ_ONLY','sourceCommit','','matlabProcesses',NaN);
end
pf=fullfile(md,'G2_LP2B1S11_POLICY_v1.json');
if ~isempty(ip.Results.PolicyFile)
 pf=char(java.io.File(ip.Results.PolicyFile).getCanonicalPath());tdir=char(java.io.File(tempdir).getCanonicalPath());
 assert(startsWith(lower(pf),lower(tdir)),'G2LP2B1S11:HOLD_TEST_INJECTION','A policy override is allowed only under tempdir (tests).');
end
pol=jsondecode(fileread(pf));ps=lower(g2_sha256_file(pf));
assert(strcmp(pol.schema,'NewMetacomp.G2.LP2B1S11.Policy.v1')&&strcmp(pol.status,'PROPOSED_NOT_AUTHORIZED'),SRC,'Policy schema or status.');
assert(strcmp(C10.token,pol.parent.s10Token),SRC,'Inherited sources or S10 pins differ from the accepted S10 campaign (token).');
fh=@(rel)lower(g2_sha256_file(fullfile(repo,strrep(rel,'/',filesep))));
pchk=@(p,what)assert(isfile(fullfile(repo,strrep(p.path,'/',filesep)))&&strcmp(fh(p.path),p.sha256),SRC,'%s differs from its pin (%s).',what,p.path);
for f=fieldnames(pol.policyPins).',pchk(pol.policyPins.(f{1}),['policy ' f{1}]);end
sp=pol.sourcePins;
assert(strcmpi(C10.g2SourceSHA256,sp.g2SourceSHA256)&&strcmpi(C3.lp2SourceSHA256,sp.lp2SourceSHA256)&&strcmpi(C3.lp2a2SourceSHA256,sp.lp2a2SourceSHA256)&& ...
 strcmpi(C3.lp2a3SourceSHA256,sp.lp2a3SourceSHA256)&&strcmpi(C10.lp2b1SourceSHA256,sp.lp2b1SourceSHA256)&&strcmpi(C10.lp2b1eqSourceSHA256,sp.lp2b1eqSourceSHA256)&& ...
 strcmpi(C10.closureSourceSHA256,sp.closureSourceSHA256)&&strcmpi(C10.lp2b1s10SourceSHA256,sp.lp2b1s10SourceSHA256),SRC,'Inherited source digests differ from the pins.');
pr=jsondecode(fileread(fullfile(repo,strrep(pol.policyPins.lp2b1s11Prereg.path,'/',filesep))));
[s11src,~]=folderDigest(s11);[camsrc,camlines]=folderDigest(md);
assert(strcmpi(s11src,sp.lp2b1s11SourceSHA256)&&strcmpi(s11src,pr.sourcePins.lp2b1s11SourceSHA256),SRC,'matlab/g2/lp2b1s11 (WP1) sources differ from the preregistered digest (%s).',s11src);
assert(strcmpi(camsrc,sp.lp2b1s11CampaignSourceSHA256),SRC,'matlab/g2/lp2b1s11/campaign sources differ from the pinned digest (%s).',camsrc);
assert(isequal(pol.geometry,a3.geometry)&&isequal(pol.qAnnuli_mm,a3.qAnnuli_mm)&&isequal(pol.bvp,a3.bvp)&&isequal(pol.resources,a3.resources)&& ...
 isequal(pol.ringProximityGuard,a3.ringProximityGuard)&&isequal(pol.meshFamily.ExteriorOptions,a3.meshFamily.ExteriorOptions)&&pol.meshFamily.seedSpacing_mm==0.40, ...
 SRC,'Geometry, q annuli, BVP, resources, guard or mesh options differ from LP2-A3.');
tg=pol.target;
assert(strcmp(tg.caseId,'soft1')&&tg.stateIndex==11&&isequal(reshape(tg.mask,1,3),[1 0 0])&&tg.ratio==0.5&&tg.increment_mm==4&&tg.arc_mm==69.4&& ...
 tg.admissions==1&&tg.physicalSolves==1&&tg.attempts==1&&~tg.retry&&~tg.resumption&&~tg.fallback&&~tg.adaptiveStep,SRC,'Target, limits or stop rules differ from the assignment.');
tf={'parentMTS_deg','parentHeading_deg','expectedTip_mm','guideRingGap_mm','nominalRing1Distance_mm','actualArchivedRing1PolygonDistance_mm','arc_mm','stateIndex'};
okT=true;for i=1:numel(tf),okT=okT&&isequal(tg.(tf{i}),pr.target.(tf{i}));end
assert(okT&&isequal(pol.parent,pr.parent)&&isequal(pol.tolerances.mtsStationarity_rel,pr.tolerances.mtsStationarity_rel),SRC,'Target or parent differ from the WP1 preregistration.');
c3=a3.cases(strcmp({a3.cases.id},'soft1'));assert(isequal(reshape(c3.mask,1,3),[1 0 0])&&c3.ratio==0.5,SRC,'soft1 case differs from LP2-A3.');
% ---- parent, qualification and S10 campaign evidence files
p=pol.parent;q=pol.qualification;e=pol.s10Evidence;
pl={};
for f={'STATE','PHASE','SOLUTION','TERMINAL','ADMIT','RECEIPT'},pl=[pl,recLines(p.(f{1}))];end %#ok<AGROW>
pl=[pl,{pline(p.MESH),pline(p.summary),['s10token ' g2_lp1_digest(p.s10Token)],['originalS9 ' p.originalS9StateSHA256], ...
 sprintf('expectedTip %.17g %.17g',tg.expectedTip_mm(1),tg.expectedTip_mm(2))}];
ql={};for f={'arrays','attemptJson','repeatArrays','repeatJson','wp0Target','wp1Target','wp1Repeat'},ql{end+1}=pline(q.(f{1}));end %#ok<AGROW>
ql=[ql,{['canonical ' q.canonicalSHA256],['metadata ' q.metadataSHA256],sprintf('expected T3=%d minAngle=%.17g maxRatio=%.17g',q.T3,q.minAngle_deg,q.maxNeighborRatio)}];
el={pline(e.archiveRecord),pline(e.policy),pline(e.independentAudit),['s10archive ' e.archiveSHA256]};
eo=e.outputs;if ~iscell(eo),eo=num2cell(eo);end
assert(numel(eo)==16,SRC,'Exactly 16 LP2-B1-S10 campaign outputs must be pinned.');
for k=1:numel(eo),el{end+1}=pline(eo{k});end %#ok<AGROW>
pman=g2_lp1_digest(strjoin(sort(pl),newline));qman=g2_lp1_digest(strjoin(sort(ql),newline));eman=g2_lp1_digest(strjoin(sort(el),newline));
au=pol.authorization;
assert(~any(strcmp(au.runName,cellstr(au.forbiddenRunNames)))&&~any(strcmp(au.campaignId,cellstr(au.forbiddenCampaignIds))),SRC,'Forbidden run name or campaign id.');
tok=sprintf(['G2LP2B1S11|policy=%s|g2source=%s|lp2source=%s|lp2a2source=%s|lp2a3source=%s|lp2b1source=%s|lp2b1eqsource=%s|closure=%s|lp2b1s10source=%s|' ...
 'lp2b1s11source=%s|campaignsource=%s|parent=%s|qualification=%s|s10campaign=%s|case=soft1|state=S11|admissions=1|seed=0.40|campaign=%s|run=%s'], ...
 ps,lower(sp.g2SourceSHA256),lower(sp.lp2SourceSHA256),lower(sp.lp2a2SourceSHA256),lower(sp.lp2a3SourceSHA256),lower(sp.lp2b1SourceSHA256), ...
 lower(sp.lp2b1eqSourceSHA256),lower(sp.closureSourceSHA256),lower(sp.lp2b1s10SourceSHA256),s11src,camsrc,pman,qman,eman,au.campaignId,au.runName);
hr=cellfun(@(r)fullfile(repo,strrep(r,'/',filesep)),cellstr(pol.historicalRoots),'UniformOutput',false);
C=struct('repo',repo,'here',here,'md',md,'s11',s11,'policy',pol,'policySHA256',ps,'prereg',pr,'a3',C3,'lp2Policy',C3.lp2Policy, ...
 'g2SourceSHA256',lower(sp.g2SourceSHA256),'lp2b1s11SourceSHA256',s11src,'campaignSourceSHA256',camsrc,'campaignSourceLines',{camlines}, ...
 's10Token',C10.token,'parentManifestSHA256',pman,'qualificationManifestSHA256',qman,'s10EvidenceManifestSHA256',eman,'token',tok,'preflight',Pf, ...
 'runRoot',fullfile(repo,strrep(au.runRoot,'/',filesep)),'receiptRoot',fullfile(repo,strrep(au.receiptRoot,'/',filesep)), ...
 'summaryFile',fullfile(repo,strrep(au.summaryPath,'/',filesep)),'goFile',fullfile(repo,strrep(au.goPath,'/',filesep)),'historicalRoots',{hr},'test',false);
 function L=recLines(r),pchk(r.record,'record');pchk(r.manifest,'record manifest');L={pline(r.record),pline(r.manifest)};end
 function L=pline(x),pchk(x,'pinned file');L=[x.path ' ' x.sha256];end
end

function [h,lines]=folderDigest(d)
fl=dir(fullfile(d,'*.m'));nl=sort({fl.name});lines=cell(numel(nl),1);
for k=1:numel(nl),lines{k}=[nl{k},' ',lower(g2_sha256_file(fullfile(d,nl{k})))];end
h=g2_lp1_digest(strjoin(lines,newline));
end
