function O=g2_lp2b1s11_wp1(stage,varargin)
%G2_LP2B1S11_WP1  Preregistered geometry-only qualification of the S11 mesh (zero FEM, no GO, no state).
%  O = g2_lp2b1s11_wp1('target')    WP0 target qualification, then the ONE preregistered candidate (0.40 mm)
%  O = g2_lp2b1s11_wp1('repeat')    one deterministic geometry-only repeat of the same candidate (only after a PASS)
%  O = g2_lp2b1s11_wp1(..., 'Preflight', false)   read-only zero-FEM tests only
% Before any mesh: (1) g2_lp2b1s10_context verifies the accepted S10 policy, every inherited source folder and every
% S10 pin, and its recomputed token must equal the token of the accepted S10 campaign (same code as the accepted
% solve); (2) the preregistration G2_LP2B1S11_PREREG_v1.json and the matlab/g2/lp2b1s11 sources are tracked and
% committed unchanged (git), and the lp2b1s11 source digest equals the preregistered pin; (3) the output root is the
% preregistered one and lies outside every historical and S10 campaign root; (4) the WP0 target qualification
% (g2_lp2b1s11_target) passes and is written before the mesh. The S10 MESH (pinned) is loaded only as the
% cross-geometry rigid-motion reference. Stop rule: one candidate; any failure is HOLD (no ladder, no fallback,
% no retry); 'repeat' runs only after a target PASS and compares every canonical array, the full metadata (timing
% fields excluded) and every check flag.
ip=inputParser;addParameter(ip,'Preflight',true,@islogical);parse(ip,varargin{:});
md=fileparts(mfilename('fullpath'));g2=fileparts(md);addpath(fullfile(g2,'lp2b1s10'));addpath(md);
C10=g2_lp2b1s10_context('Preflight',ip.Results.Preflight);repo=C10.repo;
addpath(fullfile(g2,'vendor_p010_a14d8872'),'-begin');
PRE='G2LP2B1S11:HOLD_PREREG';
pf=fullfile(md,'G2_LP2B1S11_PREREG_v1.json');pr=jsondecode(fileread(pf));
assert(strcmp(pr.schema,'NewMetacomp.G2.LP2B1S11.Preregistration.v1')&&strcmp(pr.status,'PREREGISTERED_GEOMETRY_ONLY_NOT_AUTHORIZING'),PRE,'Preregistration schema or status.');
assert(strcmp(C10.token,pr.parent.s10Token),PRE,'Inherited sources or pins differ from the accepted S10 campaign (token).');
[s1,~]=system(sprintf('git -C "%s" ls-files --error-unmatch matlab/g2/lp2b1s11/G2_LP2B1S11_PREREG_v1.json',repo));
[s2,~]=system(sprintf('git -C "%s" diff --quiet HEAD -- matlab/g2/lp2b1s11',repo));
[s3,u3]=system(sprintf('git -C "%s" ls-files --others --exclude-standard -- matlab/g2/lp2b1s11',repo));
assert(s1==0&&s2==0&&s3==0&&isempty(strtrim(u3)),PRE,'The preregistration and the lp2b1s11 sources must be committed unchanged before any S11 mesh.');
src=folderDigest(md);assert(strcmpi(src,pr.sourcePins.lp2b1s11SourceSHA256),PRE,'matlab/g2/lp2b1s11 sources differ from the preregistered digest (%s).',src);
assert(isequal(pr.wp1.candidates_mm(:).',0.40)&&pr.wp1.retry==false&&pr.wp1.fallback==false&&pr.wp1.checksTotal==40&&numel(pr.wp1.checkNames)==40,PRE,'Candidate set or check list differ from the assignment.');
od=char(java.io.File(fullfile(repo,strrep(pr.wp1.outputRoot,'/',filesep))).getCanonicalPath());
fr=[C10.historicalRoots(:);{C10.runRoot;C10.receiptRoot;fullfile(repo,'outputs','g2_lp2b1_s10_v1');fullfile(repo,'outputs','g2_lp2b1_s10_receipts')}];
for i=1:numel(fr)
 hr=char(java.io.File(fr{i}).getCanonicalPath());
 assert(~startsWith(lower([od filesep]),lower([hr filesep])),'G2LP2B1S11:HOLD_HISTORICAL_ROOT','Refusing to write under a protected root: %s',fr{i});
end
fh=@(p)lower(g2_sha256_file(fullfile(repo,strrep(p.path,'/',filesep))));
assert(strcmp(fh(pr.crossGeometryReference.mesh),pr.crossGeometryReference.mesh.sha256),'G2LP2B1S11:HOLD_SOURCE','Cross-geometry reference MESH differs from its pin.');
Tq=g2_lp2b1s11_target(struct('repo',repo,'policy',pr,'a3',C10.a3));
F=Tq.forecast;Ref=load(fullfile(repo,strrep(pr.crossGeometryReference.mesh.path,'/',filesep)));
O=struct('schema','NewMetacomp.G2.LP2B1S11.WP1.v1','stage',stage,'physicalSolves',0,'preregSHA256',lower(g2_sha256_file(pf)),'lp2b1s11SourceSHA256',src, ...
 's10TokenVerified',true,'preflight',C10.preflight,'target',struct('pass',Tq.pass,'checks',Tq.checks,'failed',{Tq.failed}),'attempts',{{}},'outcome','');
nm=pr.wp1.attemptName;
switch stage
 case 'target'
  assert(~isfolder(od),'G2LP2B1S11:HOLD_OVERWRITE','The WP1 output root already exists: %s',od);mkdir(od);
  wj(fullfile(od,'LP2B1S11_WP0_TARGET.json'),struct('schema','NewMetacomp.G2.LP2B1S11.Target.v1','pass',Tq.pass,'checks',Tq.checks,'failed',{Tq.failed}, ...
   'info',Tq.info,'parentSHA256',Tq.parentSHA256,'forecast',F,'preregSHA256',O.preregSHA256,'lp2b1s11SourceSHA256',src,'s10Token',C10.token));
  if ~Tq.pass
   O.outcome='HOLD_TARGET';
  else
   R=g2_lp2b1s11_geometry(nm,F.polyline_mm,F.tangent,11,0.40,[1 0 0],Tq.nominalGeometry,Ref,od,C10.a3,pr);O.attempts{end+1}=summ(R);
   if R.pass,O.outcome='QUALIFIED';else,O.outcome='HOLD_GEOMETRY';end
  end
 case 'repeat'
  assert(Tq.pass,'G2LP2B1S11:HOLD_TARGET','Target qualification failed.');
  J0=jsondecode(fileread(fullfile(od,'LP2B1S11_WP1_TARGET.json')));
  assert(strcmp(J0.outcome,'QUALIFIED'),'G2LP2B1S11:HOLD_NO_QUALIFICATION','The repeat runs only after a qualified target attempt.');
  rn=[nm '_REPEAT'];
  R=g2_lp2b1s11_geometry(rn,F.polyline_mm,F.tangent,11,0.40,[1 0 0],Tq.nominalGeometry,Ref,od,C10.a3,pr);O.attempts{end+1}=summ(R);
  A1=load(fullfile(od,nm,'ATTEMPT_ARRAYS.mat'));A2=load(fullfile(od,rn,'ATTEMPT_ARRAYS.mat'));
  J1=jsondecode(fileread(fullfile(od,nm,'ATTEMPT.json')));J2=jsondecode(fileread(fullfile(od,rn,'ATTEMPT.json')));
  f={'X3','T3','X6','T6','upperBankT6','lowerBankT6','nodalQ','qActiveT6Rows','elementRows','crackPolyline','gates','extraVertexXY','physicalTipNode'};
  eq=struct();for i=1:numel(f),eq.(f{i})=isequal(A1.(f{i}),A2.(f{i}));end
  eq.summaryExceptTiming=isequal(stripTiming(A1.summary),stripTiming(A2.summary));
  m1=metaOnly(J1);m2=metaOnly(J2);
  O.determinism=struct('arraysEqual',eq,'canonicalSHA256',{{J1.canonicalSHA256,J2.canonicalSHA256}},'canonicalEqual',strcmp(J1.canonicalSHA256,J2.canonicalSHA256), ...
   'metadataSHA256',{{J1.metadataSHA256,J2.metadataSHA256}},'metadataEqual',strcmp(J1.metadataSHA256,J2.metadataSHA256), ...
   'checksEqual',isequal(J1.checks,J2.checks),'attemptRecordEqualExceptTiming',isequal(m1,m2),'repeatPass',R.pass, ...
   'excludedFields',{{'name','startedUTC','endedUTC','joinSeconds','exterior.nativeMeshingSeconds','arraysFileSHA256'}});
  ok=all(cell2mat(struct2cell(eq)))&&O.determinism.canonicalEqual&&O.determinism.metadataEqual&&O.determinism.checksEqual&&O.determinism.attemptRecordEqualExceptTiming&&R.pass;
  if ok,O.outcome='DETERMINISTIC';else,O.outcome='HOLD_NOT_DETERMINISTIC';end
 otherwise
  error('G2LP2B1S11:HOLD_INPUT','Unknown stage %s.',stage);
end
fn=fullfile(od,sprintf('LP2B1S11_WP1_%s.json',upper(stage)));assert(~isfile(fn),'G2LP2B1S11:HOLD_OVERWRITE','Stage record exists: %s',fn);
wj(fn,O);fprintf('G2_LP2B1S11_WP1 %s outcome=%s\n',stage,O.outcome);
end

function s=stripTiming(s)
if isfield(s,'exterior')&&isstruct(s.exterior)&&isfield(s.exterior,'nativeMeshingSeconds'),s.exterior=rmfield(s.exterior,'nativeMeshingSeconds');end
if isfield(s,'nativeMeshingSeconds'),s=rmfield(s,'nativeMeshingSeconds');end
end
function J=metaOnly(J)
J=rmfield(J,intersect(fieldnames(J),{'name','startedUTC','endedUTC','joinSeconds','arraysFileSHA256'}));
if isfield(J,'exterior')&&isfield(J.exterior,'nativeMeshingSeconds'),J.exterior=rmfield(J.exterior,'nativeMeshingSeconds');end
end
function s=summ(R)
s=struct('name',R.name,'seedSpacing_mm',R.seedSpacing_mm,'stage',R.stage,'failedGates',{R.failedGates},'joinGates',sprintf('%d/%d',R.joinGatesPassed,R.joinGatesTotal), ...
 'pass',R.pass,'failedChecks',{R.failedChecks});
for f={'T3','checksPassed','checksTotal','canonicalSHA256','metadataSHA256','arraysFileSHA256'},if isfield(R,f{1}),s.(f{1})=R.(f{1});end,end
if isfield(R,'independent'),s.maxNeighborRatio=R.independent.maxNeighborRatio;s.minAngle_deg=R.independent.minAngle_deg;s.violations=R.independent.violations;end
end
function wj(fn,S)
assert(~isfile(fn),'G2LP2B1S11:HOLD_OVERWRITE','Record exists: %s',fn);
fid=fopen(fn,'w');fwrite(fid,jsonencode(S,'PrettyPrint',true),'char');fclose(fid);
end
function h=folderDigest(d)
fl=dir(fullfile(d,'*.m'));nl=sort({fl.name});lines=cell(numel(nl),1);
for k=1:numel(nl),lines{k}=[nl{k},' ',lower(g2_sha256_file(fullfile(d,nl{k})))];end
h=g2_lp1_digest(strjoin(lines,newline));
end
