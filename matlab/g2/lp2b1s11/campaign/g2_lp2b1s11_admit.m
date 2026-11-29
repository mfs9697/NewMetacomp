function G=g2_lp2b1s11_admit(C,s,Ref,outFolder)
%G2_LP2B1S11_ADMIT  Geometry-only admission of the FIXED 0.40 mm S11 mesh (zero FEM).
%  G = g2_lp2b1s11_admit(C, s, Ref, outFolder)    outFolder must exist; GEOMETRY_h040 inside it must not
%  s    struct: qualification (policy), mask, stateIndex (11)
%  Ref  struct: mesh (accepted S10 MESH: cross-geometry rigid-motion reference only), state (polyline_mm, tangent of the
%       S11 forecast), nominalGeometry (clearance geometry of the accepted S10 STATE)
% 1. The preregistered WP1 attempt g2_lp2b1s11_geometry (unchanged, digest pinned) on the fixed S11 polyline: 40/40
%    checks; writes outFolder/GEOMETRY_h040/{ATTEMPT.json, ATTEMPT_ARRAYS.mat}.
% 2. The solve mesh: the SAME g2_lp2a2_join call (no ladder), pairing audit, g2_lp1_audit (phase owner map PM),
%    g2_m4b_ring_activation with the case mask.
% 3. Admission (all required; nothing relaxed; the mesh is never altered to force a match): canonical digest of the
%    solve mesh == pinned WP1 qualification digest == attempt digest; metadata digest == pin; the pinned WP1
%    ATTEMPT_ARRAYS.mat and the new attempt arrays equal the solve mesh in all 14 saved arrays (summary except the
%    timing field nativeMeshingSeconds); protected block (g2_lp2b1s11_block, 16/16) and direct phase areas
%    (g2_lp2b1s11_phase on the solve-mesh owner map) on the solve mesh; 76 chords; near-tip bank stations == the
%    preregistered count. Reported: geometric active area with the case labels (solver formula).
INT='G2LP2B1S11:HOLD_GEOMETRY';pol=C.policy;q=s.qualification;pr=C.prereg;P=Ref.state.polyline_mm;t=Ref.state.tangent;k=s.stateIndex;
assert(isfolder(outFolder)&&~isfolder(fullfile(outFolder,'GEOMETRY_h040')),INT,'Geometry folder must be fresh.');
addpath(fullfile(C.here,'vendor_p010_a14d8872'),'-begin');
Ra=g2_lp2b1s11_geometry('GEOMETRY_h040',P,t,k,pol.meshFamily.seedSpacing_mm,reshape(s.mask,1,3),Ref.nominalGeometry,Ref.mesh,outFolder,C.a3,pr);
ck=struct();ck.attempt40=Ra.pass&&Ra.checksPassed==40&&Ra.checksTotal==40;
ck.attemptCanonicalEqualsPin=strcmpi(Ra.canonicalSHA256,q.canonicalSHA256);ck.attemptMetadataEqualsPin=strcmpi(Ra.metadataSHA256,q.metadataSHA256);
op=pol.meshFamily.ExteriorOptions;
xo={'BottomVertices_mm',op.BottomVertices_mm(:).','TopVertices_mm',op.TopVertices_mm,'TipGuideRadius_mm',op.TipGuideRadius_mm,'TipGuideHface_mm',op.TipGuideHface_mm};
[~,D]=evalc('g2_lp2a2_join(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,''ExteriorOptions'',[xo,{''SeedSpacing_mm'',pol.meshFamily.seedSpacing_mm}],''MaxT3Elements'',op.MaxT3Elements)');
G=struct('pass',false,'checks',ck,'attempt',Ra,'D',[],'PM',[],'A',[],'PA',[],'act',[],'canonicalSHA256','','metadataSHA256','','block',[],'phase',[], ...
 'stations',[],'activeAreaGeometric_mm2',NaN,'chordsPerCircle',[]);
ck.joinPass=D.pass;
if ~D.pass,G.checks=ck;return,end
PA=g2_lp2a2_pairing_audit(D);ck.pairing=PA.pass&&PA.gatesPassed==10;
D.tipTangent=t;
[~,A,PM]=evalc('g2_lp1_audit(D,k,struct(''repo'',C.repo,''here'',C.here,''policy'',C.lp2Policy))');D.seedSpacing_mm=pol.meshFamily.seedSpacing_mm;
ck.kinkedAudit34=A.meshAudit.pass&&A.meshAudit.gatesPassed==34&&A.meshAudit.gatesTotal==34;ck.phaseAudit=A.pass&&PM.pass;
chords=arrayfun(@(x)size(x.chords,1),PM.interfaces);ck.chords76=isequal(chords(:).',[76 76 76]);
act=g2_m4b_ring_activation(PM.annulusOf,logical(reshape(s.mask,1,3)));
[h,meta]=g2_lp2b1eq_canon(D);ck.canonicalEqualsPin=strcmpi(h,q.canonicalSHA256);ck.canonicalEqualsAttempt=strcmpi(h,Ra.canonicalSHA256);ck.metadataEqualsPin=strcmpi(meta,q.metadataSHA256);
qf=fullfile(C.repo,strrep(q.arrays.path,'/',filesep));
ck.qualificationFilePin=strcmpi(g2_sha256_file(qf),q.arrays.sha256);
Qa=load(qf);Na=load(fullfile(outFolder,'GEOMETRY_h040','ATTEMPT_ARRAYS.mat'));
ck.qualificationArraysEqual=sameArrays(D,Qa);ck.attemptArraysEqual=sameArrays(D,Na);
Bk=g2_lp2b1s11_block(D,Ref.mesh,pr.wp1.blockTolerances);ck.protectedBlock16=Bk.pass&&Bk.total==16;
Ph=g2_lp2b1s11_phase(D,PM.annulusOf,reshape(s.mask,1,3),pol.geometry,pr.wp1.phaseAreaRelTol);ck.phaseAreas=Ph.pass;
ck.nearTipStations=isequal(Bk.info.nearTipStations,pr.wp1.expectedNearTipStations)&&isempty(Bk.info.banks.problems);
x=D.X6(:,1);y=D.X6(:,2);T3=D.T6(:,1:3);
Ael=.5*((x(T3(:,2))-x(T3(:,1))).*(y(T3(:,3))-y(T3(:,1)))-(x(T3(:,3))-x(T3(:,1))).*(y(T3(:,2))-y(T3(:,1))));
G=struct('pass',all(cell2mat(struct2cell(ck))),'checks',ck,'attempt',Ra,'D',D,'PM',PM,'A',A,'PA',PA,'act',act,'canonicalSHA256',h,'metadataSHA256',meta, ...
 'block',rmfield(Bk,'checks'),'phase',Ph,'stations',struct('nearTip',Bk.info.nearTipStations,'total',Bk.info.banks.stations), ...
 'activeAreaGeometric_mm2',sum(Ael(act.phaseForAssembly==2)),'chordsPerCircle',chords(:).');
end

function ok=sameArrays(D,Q)
f={'X3','T3','X6','T6','upperBankT6','lowerBankT6','nodalQ','qActiveT6Rows','elementRows','crackPolyline','gates','extraVertexXY','physicalTipNode'};
ok=all(isfield(Q,[f,{'summary'}]));
for i=1:numel(f),ok=ok&&isequal(D.(f{i}),Q.(f{i}));end
ok=ok&&isequal(stripTiming(D.summary),stripTiming(Q.summary));
end
function s=stripTiming(s)
% the only field allowed to differ between deterministic repeats (LP2-B1 summary-difference check)
if isfield(s,'exterior')&&isstruct(s.exterior)&&isfield(s.exterior,'nativeMeshingSeconds'),s.exterior=rmfield(s.exterior,'nativeMeshingSeconds');end
if isfield(s,'nativeMeshingSeconds'),s=rmfield(s,'nativeMeshingSeconds');end
end
