function K=g2_lp2b2v2b_control(mode,C,outDir)
%G2_LP2B2V2B_CONTROL  One regression control of LP2-B2.1-WP2-R1 (run each in a CLEAN MATLAB session; no S12 geometry; no exterior CAD,
% no generateMesh, no FEM). Profiled: the counts of generateMesh, decsg, geometryFromEdges, the exterior engines, the join and the physical
% solver functions are recorded from the MATLAB profiler.
%  mode 'C1_missingPath'   the original pilot environment (context paths only, NO initialization): the vendor builder is not the pinned
%                          file (verify-only initialization fails) and g2_kinked_regular_block refuses with G2KB:Vendor
%  mode 'C2_corrected'     production g2_lp2b2v2b_init: resolved path = pinned file, file SHA-256 and vendor digest = pins, no shadow
%  mode 'C3_competing'     production initialization, then a competing main_m1i_increment_ring_geometry_only (temporary folder) put first on
%                          the path: verify-only initialization fails and the UNCHANGED guard of g2_kinked_regular_block refuses (G2KB:Vendor)
%  mode 'C4_block'         production initialization, then g2_kinked_regular_block on the ACCEPTED soft1 S11 polyline with the envelope-family
%                          options of g2_lp2b2v2_join (ExpectedTangent, ExpectedVertices 13, TipGuideRadius_mm []): all block gates pass,
%                          2788 kernel + 128 collar T3, rows and coordinates equal to the accepted S11 MESH block (topology identical;
%                          coordinates bitwise, else <= 1e-12 mm), local frame <= 1e-9 mm
assert(~isfolder(outDir),'G2LP2B2:HOLD_OVERWRITE','Output exists.');mkdir(outDir);
fp=@(r)fullfile(C.repo,strrep(r,'/',filesep));s11='outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1/soft1/S11/';
M=load(fp([s11 'MESH.mat']));P=M.crackPolyline;t=M.tipTangent;
K=struct('mode',mode,'pathAtStart',{strsplit(path,pathsep)},'which0',which('main_m1i_increment_ring_geometry_only'));
profile clear;profile('on','-nohistory');
switch mode
 case 'C1_missingPath'
  V=g2_lp2b2v2b_init(C,'VerifyOnly',true);K.verify=V;K.blockError=tryBlock(P,t);
  K.pass=~V.pass&&~V.checks.resolvedIsPinnedFile&&strcmp(K.blockError,'G2KB:Vendor');
 case 'C2_corrected'
  I=g2_lp2b2v2b_init(C);K.init=I;K.pass=I.pass&&strcmpi(I.resolved,I.expected);
 case 'C3_competing'
  I=g2_lp2b2v2b_init(C);K.init=I;fake=fullfile(tempdir,['lp2b2v2b_fake_vendor_' char(java.util.UUID.randomUUID)]);mkdir(fake);
  fid=fopen(fullfile(fake,'main_m1i_increment_ring_geometry_only.m'),'w');fprintf(fid,'function G=main_m1i_increment_ring_geometry_only(varargin)\nerror(''FAKE:Vendor'',''competing implementation'');\nend\n');fclose(fid);
  addpath(fake,'-begin');rehash path;
  V=g2_lp2b2v2b_init(C,'VerifyOnly',true);K.verifyAfterShadow=V;K.blockError=tryBlock(P,t);
  rmpath(fake);delete(fullfile(fake,'main_m1i_increment_ring_geometry_only.m'));rmdir(fake);K.fakeRemoved=~isfolder(fake);
  K.pass=I.pass&&~V.pass&&~V.checks.resolvedIsPinnedFile&&~V.checks.noShadow&&strcmp(K.blockError,'G2KB:Vendor')&&K.fakeRemoved;
 case 'C4_block'
  I=g2_lp2b2v2b_init(C);K.init=I;
  [~,B]=evalc('g2_kinked_regular_block(P,''ExpectedTangent'',t,''ExpectedVertices'',13,''TipGuideRadius_mm'',[])');
  nB=max(max(M.T3(1:2916,:)));gv=cell2mat(struct2cell(B.gates));
  loc=@(X,Pl)[(X-Pl(end,:))*((Pl(end,:)-Pl(end-1,:))/norm(Pl(end,:)-Pl(end-1,:))).',(X-Pl(end,:))*[-1 1].*fliplr((Pl(end,:)-Pl(end-1,:))/norm(Pl(end,:)-Pl(end-1,:))).'];
  K.block=struct('pass',B.pass,'stage',B.stage,'gatesPassed',nnz(gv),'gatesTotal',numel(gv),'failedGates',{B.failedGates},'summary',B.summary, ...
   'kernelT3',B.summary.ringT3Elements,'collarT3',B.summary.collarT3Elements,'blockT3',size(B.connect3,1),'blockNodes',size(B.coord3,1), ...
   'topologyEqualsAcceptedS11',isequal(B.connect3,M.T3(1:2916,:)),'coordsBitwiseEqualAcceptedS11',isequal(B.coord3,M.X3(1:nB,:)), ...
   'coordsMaxDiff_mm',max(vecnorm(B.coord3-M.X3(1:nB,:),2,2)),'localFrameMaxDiff_mm',max(vecnorm(loc(B.coord3,P)-loc(M.X3(1:nB,:),P),2,2)), ...
   'qActiveEqualsAcceptedS11',isequal(B.qActiveT6Rows(:),M.qActiveT6Rows(:)), ...   % T6 midside numbering of the standalone block differs from the joined mesh: nodal q not compared
   'tipNodeEqual',isequal(B.tipNode,M.physicalTipNode));
  b=K.block;K.pass=I.pass&&B.pass&&b.gatesPassed==b.gatesTotal&&b.kernelT3==2788&&b.collarT3==128&&b.blockT3==2916&&b.topologyEqualsAcceptedS11&& ...
   b.coordsMaxDiff_mm<=1e-12&&b.localFrameMaxDiff_mm<=1e-9&&b.qActiveEqualsAcceptedS11&&b.tipNodeEqual;
 otherwise
  error('G2LP2B2:HOLD_INPUT','Unknown control %s.',mode);
end
profile off;p=profile('info');fn={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
solver={'g2_m4b_sif_partial','g2_t6_elasticity','g2_t6_elasticity_phase','g2_sif_interaction','g2_sif_cod','g2_sif_cod_banks','g2_lp1_admit_state','g2_material_sif_on_mesh','g2_trajectory_sif_on_mesh'};
sv=0;for s=solver,sv=sv+cnt(['^' s{1} '$']);end
K.calls=struct('generateMesh',cnt('generateMesh'),'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'), ...
 'exteriorEngines',cnt('exterior_mesh$'),'joins',cnt('_join$'),'blockBuilder',cnt('^g2_kinked_regular_block$'),'vendorBuilder',cnt('main_m1i_increment_ring_geometry_only$'),'solverFunctions',sv);
K.noMeshNoCadNoSolver=K.calls.generateMesh==0&&K.calls.decsg==0&&K.calls.geometryFromEdges==0&&K.calls.exteriorEngines==0&&K.calls.joins==0&&sv==0;
K.pass=K.pass&&K.noMeshNoCadNoSolver;K.s12Geometry=false;K.meshesGenerated=0;K.physicalSolves=0;
fid=fopen(fullfile(outDir,[mode '.json']),'w');fwrite(fid,jsonencode(K,'PrettyPrint',true),'char');fclose(fid);
fprintf('V2B_CONTROL %s pass=%d calls: generateMesh=%d decsg=%d geometryFromEdges=%d exterior=%d join=%d block=%d vendor=%d solver=%d\n',mode,K.pass, ...
 K.calls.generateMesh,K.calls.decsg,K.calls.geometryFromEdges,K.calls.exteriorEngines,K.calls.joins,K.calls.blockBuilder,K.calls.vendorBuilder,sv);
end

function id=tryBlock(P,t)
id='<no error>';
try,evalc('g2_kinked_regular_block(P,''ExpectedTangent'',t,''ExpectedVertices'',13,''TipGuideRadius_mm'',[])');catch ME,id=ME.identifier;end
end
