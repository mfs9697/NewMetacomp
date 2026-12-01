function R=g2_lp2b2v2d_experiment_e4(arm,C,xr,outDir)
%G2_LP2B2V2D_EXPERIMENT_E4  E4 copy of g2_lp2b2v2c_experiment_e3 (derived by lp2b2v2d_derive.py, LP2-B2.1-WP2-R5A). PROSPECTIVE: requires an
% independent review, a budget extension and a fresh investigator release. Zero FEM; no S12 polyline, tip or CAD.
% arm 'E4CAD'  CAD only: v2d CAD (rings 76 + holes 152 at the parent vertices) and, as reference, the unchanged v2c CAD; 0 generateMesh
%     'E4'     v2d join on the soft1 S11 fixture, Hgrad 1.10 (= E3), Hedge_ring 1.75, Hedge_hole 0.31; 1 generateMesh; 64 checks, I1-I5,
%              H1-H5; the export adds parentHole1..3 (STATE clearanceGeometry.holePolygons)
%G2_LP2B2V2C_EXPERIMENT_E3  E3 copy of g2_lp2b2v2c_experiment (derived by lp2b2v2c_derive_e3.py, LP2-B2.1-WP2-R4A): arm 'E3' only; the global
% exterior Hgrad is xr.e3.hgrad (asserted 1.10) instead of the v2b pilot control 1.12; the fixture, the v2c join (exact ring subdivision at
% the parent vertices, Hedge_ring 1.75), the 64 checks, I1-I5 and the export are unchanged. PROSPECTIVE: independent review and release.
%G2_LP2B2V2C_EXPERIMENT  ONE arm of the preregistered NON-S12 interface experiment LP2B2-V2C-E (LP2-B2.1-WP2-R3B). PROSPECTIVE: requires an
% independent review of the exact implementation commit and a fresh investigator release. Zero FEM; no S12 polyline, tip or CAD.
%  R = g2_lp2b2v2c_experiment(arm, C, xr, outDir)
% arm     'E0' (CAD only: v2c CAD with ring subdivision and, as reference, the unchanged v2 CAD; 0 generateMesh)
%         'E1' (negative control: unchanged v2 join on the fixture; 1 generateMesh)
%         'E2' (positive control: v2c join, B + C, Hedge_ring 1.75 mm; 1 generateMesh)
% C       g2_lp2b1s11_context('Preflight',false)     xr  the v2c experiment readiness record (fixture pins, v2b readiness pin)
% outDir  fresh folder (must not exist)
% Fixture: the accepted soft1 S11 geometry (crack polyline, tip tangent, 13 vertices), the envelope of the same family
% g2_lp2b2v2_envelope(T11, 15, 0, c1, 19.05, 1), the pilot controls of the v2b readiness, the actual S11 soft1 parent polygons.
assert(ismember(arm,{'E4CAD','E4'}),'G2LP2B2V2D:HOLD_INPUT','Unknown arm %s.',arm);assert(~isfolder(outDir),'G2LP2B2V2C:HOLD_OVERWRITE','Output exists.');
fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));fx=xr.fixture;
Ini=g2_lp2b2v2b_init(C);assert(Ini.pass,'G2LP2B2V2C:HOLD_INIT','Vendor initialization failed.');
for f={'mesh','state','v2bReadiness','freeze'}
 assert(strcmpi(g2_sha256_file(fp(fx.(f{1}).path)),fx.(f{1}).sha256),'G2LP2B2V2C:HOLD_SOURCE','Pinned %s changed.',f{1});
end
pr=jsondecode(fileread(fp(fx.v2bReadiness.path)));Ref=load(fp(fx.mesh.path));P=Ref.crackPolyline;t=Ref.tipTangent;
[St,sh]=g2_trajectory_record('read',fp(fx.state.path));parents=St.clearanceGeometry.ringPolygons;holeParents=St.clearanceGeometry.holePolygons;
pol=C.a3.policy;cen=pol.geometry.centres_mm;mask=[1 0 0];k=11;op=pr.pilot.controls;
hg=xr.e4.hgrad;assert(isequal(hg,1.10),'G2LP2B2V2D:HOLD_INPUT','E4 fixes Hgrad = 1.10 (the E3 value; no alternative).');
Env=g2_lp2b2v2_envelope(P(end,:),15,0,cen(1,:),19.05,1);
xo={'BottomVertices_mm',op.BottomVertices_mm(:).','TopVertices_mm',op.TopVertices_mm,'TipGuideHface_mm',op.TipGuideHface_mm, ...
 'SeedSpacing_mm',op.SeedSpacing_mm,'Envelope',Env,'EnvelopeHface_mm',op.EnvelopeHface_mm,'MaxArcSpan_rad',op.MaxArcSpan_rad, ...
 'Hmin_mm',op.Hmin_mm,'Hmax_mm',op.Hmax_mm,'Hgrad',hg,'Hedge_mm',op.Hedge_mm,'GuideHface_mm',op.GuideHface_mm};
xc=[xo,{'RingParents',parents,'RingHedge_mm',xr.ringHedge_mm}];xd4=[xc,{'HoleParents',holeParents,'HoleHedge_mm',xr.holeHedge_mm}];
mkdir(outDir);
R=struct('schema','NewMetacomp.G2.LP2B2_1.V2DExperimentArm.e4','arm',arm,'hgrad',hg,'holeHedge_mm',xr.holeHedge_mm,'initialization',Ini,'fixture',fx,'stateSHA256',sh,'mask',mask,'stateIndex',k, ...
 'physicalSolves',0,'stage','','pass',false,'startedUTC',utc());
[~,m0]=memory;R.memoryBefore_GiB=m0.PhysicalMemory.Available/2^30;tm=tic;
switch arm
 case 'E4CAD'
  [~,X]=evalc('g2_lp2b2v2d_exterior_mesh(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,xd4{:},''CADOnly'',true)');
  [~,X0]=evalc('g2_lp2b2v2c_exterior_mesh(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,xc{:},''CADOnly'',true)');
  R.seconds=toc(tm);R.v2d=strip(X);R.v2cReference=strip(X0);
  e=struct('stageReady',strcmp(X.stage,'CAD_ONLY_READY')&&strcmp(X0.stage,'CAD_ONLY_READY'));
  RS=getf(X,'ringSubdivision',struct('pass',false,'subArcs',0,'breakpointMismatch_mm',inf));HS=getf(X,'holeSubdivision',struct('pass',false,'subArcs',0,'breakpointMismatch_mm',inf));
  e.ringSubdivision=RS.pass&&isequal(RS.subArcs,[76 76 76])&&max(RS.breakpointMismatch_mm)<=1e-12;
  e.holeSubdivision=HS.pass&&isequal(HS.subArcs,[152 152 152])&&max(HS.breakpointMismatch_mm)<=1e-12;
  e.holeParentsExact=isfield(HS,'parentOrdered')&&all(arrayfun(@(h)isequal(sortrows(HS.parentOrdered{h}),sortrows(holeParents{h})),1:3));
  e.cadExact=isfield(X,'cad')&&X.cad.pass;
  e.fiveFaces=isfield(X.summary,'cadFaces')&&X.summary.cadFaces==5&&numel(unique([X.summary.faceIDs.rings,X.summary.faceIDs.envelope,X.summary.faceIDs.exterior]))==5;
  e.ringEdges76=isfield(X.summary,'hedgeEdges')&&isequal(X.summary.hedgeEdges.rings(:).',[76 76 76]);
  e.holeEdges152=isfield(X.summary,'hedgeEdges')&&isequal(X.summary.hedgeEdges.holes(:).',[152 152 152])&&isfield(X.summary,'holeEdgeIDs')&& ...
   numel(unique(cell2mat(cellfun(@(x)x(:),X.summary.holeEdgeIDs(:),'UniformOutput',false))))==456;
  e.otherEdgesAsV2c=isfield(X0.summary,'hedgeEdges')&&isfield(X.summary,'hedgeEdges')&&X.summary.hedgeEdges.lipUpper==X0.summary.hedgeEdges.lipUpper&& ...
   X.summary.hedgeEdges.lipLower==X0.summary.hedgeEdges.lipLower&&X.summary.hedgeEdges.rim==X0.summary.hedgeEdges.rim&&isequal(X.summary.hedgeEdges.rings,X0.summary.hedgeEdges.rings);
  e.edgeVertexIncrease444=isfield(X.summary,'cadEdges')&&X.summary.cadEdges-X0.summary.cadEdges==444&&X.summary.cadVertices-X0.summary.cadVertices==444;
  e.faceIDsAsV2c=isfield(X.summary,'faceIDs')&&isequal(X.summary.faceIDs,X0.summary.faceIDs);
  e.ringHedge175=isfield(X.summary,'ringHedge_mm')&&X.summary.ringHedge_mm==1.75;e.holeHedge031=isfield(X.summary,'holeHedge_mm')&&X.summary.holeHedge_mm==0.31;
  arcs=[];if isfield(HS,'parentOrdered'),for h=1:3,Qh=HS.parentOrdered{h};ch=vecnorm(Qh([2:end,1],:)-Qh,2,2);arcs=[arcs;2*6.35*asin(ch/(2*6.35))];end,end %#ok<AGROW>
  e.holeHedgeAboveLongestSubArc=~isempty(arcs)&&0.31>max(arcs);R.holeSubArc_mm=[min([arcs;inf]),max([arcs;-inf])];
  R.e4cad=e;R.pass=all(cell2mat(struct2cell(e)));R.stage=X.stage;
 otherwise
  if strcmp(arm,'E1')
   [~,D]=evalc('g2_lp2b2v2_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',xo,''MaxT3Elements'',op.MaxT3Elements)');
  else
   [~,D]=evalc('g2_lp2b2v2d_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',xd4,''MaxT3Elements'',op.MaxT3Elements)');
  end
  R.joinSeconds=toc(tm);R.stage=D.stage;R.message=D.message;R.joinPass=D.pass;
  if isfield(D,'exterior'),R.exterior=pickf(D.exterior,{'stage','message','summary','cad','ringSubdivision','holeSubdivision'});end
  if isfield(D,'X3')
   F=jsondecode(fileread(fp(fx.freeze.path)));cs=F.cases.soft1;cs.ring1Parent=parents{1};
   Dz=g2_lp2b2v2_design(P,mask,pol,pr.wp1.parameters,parents);
   [ck,Rc,Ki,Kh]=g2_lp2b2v2d_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz,parents,holeParents);
   for f=fieldnames(Rc).',R.(f{1})=Rc.(f{1});end
   fn=fieldnames(ck);v=cellfun(@(x)isequal(x,true),struct2cell(ck));inf_=xr.e4.informative64(:);app=setdiff(fn,inf_);
   R.checks=ck;R.checksPassed=nnz(v);R.checksTotal=numel(v);R.failedChecks=fn(~v).';R.checkNamesEqualReadiness=isequal(sort(fn),sort(cellstr(pr.pilot.checkNames)));
   R.applicable64=app.';R.applicable64Failed=intersect(app,fn(~v)).';R.informative64=inf_.';R.informative64Values=cellfun(@(f)ck.(f),inf_).';
   R.interface=Ki;R.holes=Kh;R.holeQuadrants=quadrants(D.X6,D.T6,cen,6.35,holeParents);R.quadrants=quadrants(D.X6,D.T6,cen,19.05,parents);R.T3=size(D.T3,1);R.T6nodes=size(D.X6,1);
   [R.canonicalSHA256,R.metadataSHA256]=g2_lp2b1eq_canon(D);
   if strcmp(arm,'E1')
    R.signatureMatlab=signature(R.quadrants,Ki);R.pass=false;   % E1 verdict = classification (REPRODUCED / NOT_REPRODUCED / UNRELATED) by the acceptance script
   else
    R.pass=D.pass&&R.checkNamesEqualReadiness&&isempty(R.applicable64Failed)&&Ki.pass&&Kh.pass;
   end
   X3=D.X3;T3=D.T3;X6=D.X6;T6=D.T6;upperBankT6=D.upperBankT6;lowerBankT6=D.lowerBankT6;nodalQ=D.nodalQ;qActiveT6Rows=D.qActiveT6Rows; %#ok<NASGU>
   elementRows=D.elementRows;crackPolyline=D.crackPolyline;summary=D.summary;gates=D.gates; %#ok<NASGU>
   save(fullfile(outDir,'ARM_ARRAYS.mat'),'X3','T3','X6','T6','upperBankT6','lowerBankT6','nodalQ','qActiveT6Rows','elementRows','crackPolyline','summary','gates','-v7.3');
   R.arraysFileSHA256=lower(g2_sha256_file(fullfile(outDir,'ARM_ARRAYS.mat')));
   % raw export for the independent Python verifier and the independent audit
   xd=fullfile(outDir,'export');mkdir(xd);IX=struct('file',{},'shape',{},'class',{});
   for f={'X3','T3','X6','T6','upperBankT6','lowerBankT6','qActiveT6Rows','crackPolyline','nodalQ'},IX=ex64(IX,xd,f{1},D.(f{1}));end
   pm=jsondecode(fileread(fullfile(C.here,'G2_MATERIAL_POLICY_v1.json')));g=C.lp2Policy.geometry;
   [~,PM]=evalc('g2_material_phase_map(D.X6,D.T6,g.centres_mm,6.35*ones(3,1),19.05*ones(3,1),struct(''onCircleTol_mm'',pm.phaseMap.onCircleTolerance_mm,''minGap_mm'',pm.phaseMap.minGapToNextT3Vertex_mm,''midsideTol_mm'',pm.phaseMap.midsideOnChordTolerance_mm))');
   IX=ex64(IX,xd,'owner',PM.annulusOf);IX=ex64(IX,xd,'coreLast',D.elementRows.core(end));IX=ex64(IX,xd,'seedStationsUL',D.exterior.seedStationsUL);
   nB=max(max(Ref.T3(1:2916,:)));IX=ex64(IX,xd,'refBlockX3',Ref.X3(1:nB,:));IX=ex64(IX,xd,'refBlockT3',Ref.T3(1:2916,:));IX=ex64(IX,xd,'refPolyline',Ref.crackPolyline);
   for h=1:3,IX=ex64(IX,xd,sprintf('parentRing%d',h),parents{h});end
   for h=1:3,IX=ex64(IX,xd,sprintf('parentHole%d',h),holeParents{h});end
   fid=fopen(fullfile(xd,'RAW_INDEX.json'),'w');fwrite(fid,jsonencode(IX,'PrettyPrint',true),'char');fclose(fid);
   fid=fopen(fullfile(xd,'PARENT_PINS.json'),'w');fwrite(fid,jsonencode(struct('state',fx.state.path,'stateSHA256',lower(sh)),'PrettyPrint',true),'char');fclose(fid);
  end
end
[~,m1]=memory;R.memoryAfter_GiB=m1.PhysicalMemory.Available/2^30;R.endedUTC=utc();
fid=fopen(fullfile(outDir,'ARM.json'),'w');fwrite(fid,jsonencode(R,'PrettyPrint',true),'char');fclose(fid);
fprintf('G2_LP2B2V2D_EXPERIMENT %s stage=%s pass=%d\n',arm,R.stage,R.pass);
end

function Q=quadrants(X6,T6,cen,Rr,parents)
% per ring and decsg quadrant [q, q+90] deg (closed): parent vertices, mesh corner vertices on the circle, equality (<= 1e-12 mm, both ways)
n3=max(max(T6(:,1:3)));Q=struct('ring',{},'quadrant_deg',{},'parentVertices',{},'meshVertices',{},'equal',{},'segmentsParent',{},'segmentsMesh',{});
for h=1:3
 c=cen(h,:);v=find(abs(vecnorm(X6(1:n3,:)-c,2,2)-Rr)<=1e-9);Xm=X6(v,:);Pp=parents{h};
 am=mod(atan2(Xm(:,2)-c(2),Xm(:,1)-c(1))*180/pi,360);ap=mod(atan2(Pp(:,2)-c(2),Pp(:,1)-c(1))*180/pi,360);
 for q=[0 90 180 270]
  inM=mod(am-q+1e-9,360)<=90+2e-9;inP=mod(ap-q+1e-9,360)<=90+2e-9;A=Xm(inM,:);B=Pp(inP,:);
  eq=size(A,1)==size(B,1)&&all(arrayfun(@(i)min(max(abs(A-B(i,:)),[],2))<=1e-12,1:size(B,1)))&&all(arrayfun(@(i)min(max(abs(B-A(i,:)),[],2))<=1e-12,1:size(A,1)));
  Q(end+1)=struct('ring',h,'quadrant_deg',[q q+90],'parentVertices',size(B,1),'meshVertices',size(A,1),'equal',eq,'segmentsParent',size(B,1)-1,'segmentsMesh',size(A,1)-1); %#ok<AGROW>
 end
end
end
function S=signature(Q,Ki)
% preregistered E1 reproduction signature (MATLAB copy; the authoritative classification is the acceptance script)
r1=Q([Q.ring]==1);qs=reshape([r1.quadrant_deg],2,[]).';gap=ismember(qs(:,1),[270 0]);tipSide=ismember(qs(:,1),[90 180]);
others=Q([Q.ring]~=1);
S=struct('rings23EqualParent',all([others.equal]),'ring1TipSideQuadrantsEqual',all([r1(tipSide).equal]),'ring1NarrowGapQuadrantChanged',any(~[r1(gap).equal]), ...
 'I1orI2Failed',any(ismember(Ki.failed,{'I1_count76','I2_parentCoordinates'})));
S.reproducedPattern=S.rings23EqualParent&&S.ring1TipSideQuadrantsEqual&&S.ring1NarrowGapQuadrantChanged&&S.I1orI2Failed;
S.notReproducedPattern=all([Q.equal])&&~S.I1orI2Failed;
end
function X=strip(X),if isfield(X,'geometryModel'),X=rmfield(X,'geometryModel');end,end
function v=getf(S,f,d),if isfield(S,f),v=S.(f);else,v=d;end,end
function s=pickf(S,f),s=struct();for i=1:numel(f),if isfield(S,f{i}),s.(f{i})=S.(f{i});end,end,end
function IX=ex64(IX,d,name,x)
fid=fopen(fullfile(d,[name '.f64']),'w','l');fwrite(fid,double(x(:)),'float64');fclose(fid);IX(end+1)=struct('file',[name '.f64'],'shape',size(x),'class',class(x));
end
function s=utc(),s=char(datetime('now','TimeZone','UTC','Format','yyyy-MM-dd''T''HH:mm:ss.SSS''Z''')); end
