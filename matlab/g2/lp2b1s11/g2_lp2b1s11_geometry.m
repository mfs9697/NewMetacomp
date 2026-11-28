function R=g2_lp2b1s11_geometry(name,P,t,k,hs,mask,nominalGeom,Ref,outRoot,C,pr)
%G2_LP2B1S11_GEOMETRY  Geometry-only qualification attempt of the S11 mesh at the FIXED forecast polyline (zero FEM).
%  R = g2_lp2b1s11_geometry(name,P,t,k,hs,mask,nominalGeom,Ref,outRoot,C,pr)
% name         attempt identity (outRoot/name must not exist; never overwritten)
% P,t,k        fixed S11 polyline (13 vertices), tip tangent, state index 11 (ExpectedVertices = k+2)
% hs           0.40 mm (the sole preregistered candidate); passed to the UNCHANGED g2_lp2a2_join exactly as the
%              LP2-B1 harness does: ExteriorOptions = [LP2-A3 options, {'SeedSpacing_mm',hs}]
% mask         soft1 [1 0 0];  nominalGeom: clearance geometry of the accepted S10 STATE
% Ref          the accepted soft1 S10 MESH: CROSS-GEOMETRY reference for rigid-motion invariants only (never a baseline)
% C            g2_lp2a3_context (as passed by the accepted S10 admission);  pr: S11 preregistration
% There is NO same-geometry baseline: the 40 preregistered checks of g2_lp2b1s11_checks replace the six
% baseline-dependent checks of g2_lp2b1_attempt (preregistration field baselineReplacement). All are required.
% Saves ATTEMPT_ARRAYS.mat (the same 14 arrays as the LP2-B1 harness) and ATTEMPT.json; no solve.
assert(isvarname(strrep(name,'-','_')),'G2LP2B1S11:HOLD_INPUT','Bad attempt name.');
od=fullfile(outRoot,name);assert(~isfolder(od),'G2LP2B1S11:HOLD_OVERWRITE','Attempt folder exists: %s',od);
pol=C.policy;op=pol.meshFamily.ExteriorOptions;
xo={'BottomVertices_mm',op.BottomVertices_mm(:).','TopVertices_mm',op.TopVertices_mm,'TipGuideRadius_mm',op.TipGuideRadius_mm,'TipGuideHface_mm',op.TipGuideHface_mm};
R=struct('schema','NewMetacomp.G2.LP2B1S11.GeometryAttempt.v1','name',name,'stateIndex',k,'mask',reshape(mask,1,3),'seedSpacing_mm',hs, ...
 'physicalSolves',0,'polyline_mm',P,'tangent',t,'stage','','message','','joinPass',false,'joinGatesPassed',0,'joinGatesTotal',13, ...
 'failedGates',{{}},'pass',false,'checks',struct(),'failedChecks',{{}},'startedUTC',utc());
tm=tic;
[~,D]=evalc('g2_lp2a2_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',[xo,{''SeedSpacing_mm'',hs}],''MaxT3Elements'',op.MaxT3Elements)');
R.joinSeconds=toc(tm);R.stage=D.stage;R.message=D.message;fg=D.failedGates;if isempty(fg),fg={};end;R.failedGates=fg(:).';
if isfield(D,'gates')&&~isempty(fieldnames(D.gates)),gv=cell2mat(struct2cell(D.gates));R.joinGates=D.gates;R.joinGatesPassed=nnz(gv);R.joinGatesTotal=numel(gv);end
if isfield(D,'exterior')&&isfield(D.exterior,'summary'),es=D.exterior.summary;R.exterior=pickf(es,{'seedSpacing_mm','seedsPerSegment','seedCount','guideCrossingPairs', ...
  'seedStationMismatchForced_mm','minSeedSpacing_mm','lipPairs','pairCollapseResidual_mm','nativeT3','nativeMeshingSeconds','controls'});end
mkdir(od);
if ~isfield(D,'X3')
 R.pass=false;R.endedUTC=utc();writeJ(od,R);return
end
R.joinPass=D.pass;R.T3=size(D.T3,1);R.T6nodes=size(D.X6,1);R.summary=pickf(D.summary,{'T3elements','T3nodes','T6nodes','minAngle_deg','minAngleAt_mm','maxNeighborRatio','maxRatioAt_mm', ...
 'crackBankEdgesPerSide','bankT6NodesPerSide','qActiveT6','tip_mm','tangent','kinkNodeIDs'});
[ck,Rc]=g2_lp2b1s11_checks(D,P,t,k,mask,nominalGeom,Ref,C,pr);
for f=fieldnames(Rc).',if ~strcmp(f{1},'ownerRing'),R.(f{1})=Rc.(f{1});end,end
R.checks=ck;v=cellfun(@(x)isequal(x,true),struct2cell(ck));fn=fieldnames(ck);R.checksPassed=nnz(v);R.checksTotal=numel(v);R.failedChecks=fn(~v).';
R.checkNamesEqualPreregistration=isequal(sort(fn),sort(cellstr(pr.wp1.checkNames)));
R.pass=D.pass&&all(v)&&R.checksTotal==pr.wp1.checksTotal&&R.checkNamesEqualPreregistration;
[R.canonicalSHA256,R.metadataSHA256]=g2_lp2b1eq_canon(D);R.endedUTC=utc();
X3=D.X3;T3=D.T3;X6=D.X6;T6=D.T6;upperBankT6=D.upperBankT6;lowerBankT6=D.lowerBankT6;nodalQ=D.nodalQ;qActiveT6Rows=D.qActiveT6Rows; %#ok<NASGU>
elementRows=D.elementRows;crackPolyline=D.crackPolyline;summary=D.summary;gates=D.gates;extraVertexXY=D.extraVertexXY;physicalTipNode=D.physicalTipNode; %#ok<NASGU>
save(fullfile(od,'ATTEMPT_ARRAYS.mat'),'X3','T3','X6','T6','upperBankT6','lowerBankT6','nodalQ','qActiveT6Rows','elementRows','crackPolyline','summary','gates','extraVertexXY','physicalTipNode','-v7.3');
R.arraysFileSHA256=lower(g2_sha256_file(fullfile(od,'ATTEMPT_ARRAYS.mat')));
writeJ(od,R);
fprintf('G2_LP2B1S11_GEOMETRY %s hs=%.2f stage=%s join=%d/%d T3=%d minAng=%.6f ratio=%.6f checks=%d/%d pass=%d\n',name,hs,R.stage,R.joinGatesPassed,R.joinGatesTotal,R.T3, ...
 R.independent.minAngle_deg,R.independent.maxNeighborRatio,R.checksPassed,R.checksTotal,R.pass);
if ~isempty(R.failedChecks),fprintf('G2_LP2B1S11_GEOMETRY failed: %s\n',strjoin(R.failedChecks,', '));end
end

function s=pickf(S,f)
s=struct();for k=1:numel(f),if isfield(S,f{k}),s.(f{k})=S.(f{k});end,end
end
function writeJ(od,R)
fid=fopen(fullfile(od,'ATTEMPT.json'),'w');fwrite(fid,jsonencode(R,'PrettyPrint',true),'char');fclose(fid);
end
function s=utc()
s=char(datetime('now','TimeZone','UTC','Format','yyyy-MM-dd''T''HH:mm:ss.SSS''Z'''));
end
