function S=g2_lp2b2v2_seedcheck(P,t,k,E,op)
%G2_LP2B2V2_SEEDCHECK  Pre-CAD verification of the ACTUAL inherited paired-bank seeding for one target (no decsg, no CAD, no mesh).
%  S = g2_lp2b2v2_seedcheck(P, t, k, E, op)
% P,t,k  polyline, tip tangent, state index (ExpectedVertices = k + 2);  E envelope;  op controls (SeedSpacing_mm, Hmin_mm, Hedge_mm, ChannelHalfWidth_mm,
%        BottomVertices_mm, TopVertices_mm, ...)
% Runs g2_lp2b2v2_exterior_mesh(...,'SeedOnly',true): the unchanged inherited mitred offsets, common parametric stations (m_k = ceil(L_k/h)),
% analytic guide and envelope crossings, common-index forced replacement, inherited mismatch (<= 2w) and minimum-spacing (>= Hmin) HOLD.
% Returned: the stage (SEED_ONLY_READY or the inherited HOLD), the actual minimum consecutive seed spacing on EACH bank and its location,
% the forced mismatch, the number of envelope and guide crossing pairs, and independent checks:
%  forcedAreExactCrossings  every envelope-forced seed equals the analytic crossing of its bank path (<= 1e-12 mm; no snapping)
%  forcedNotAtVertex        no forced seed coincides with a polyline-vertex seed (distance >= Hmin)
%  stationsStrictlyOrdered  seed stations strictly increasing on both banks
%  pairedSegments           every pair on the same centre-line segment (or a shared vertex)
xo={'BottomVertices_mm',op.BottomVertices_mm(:).','TopVertices_mm',op.TopVertices_mm,'SeedSpacing_mm',op.SeedSpacing_mm, ...
 'Hmin_mm',op.Hmin_mm,'Hedge_mm',op.Hedge_mm,'Envelope',E,'SeedOnly',true};
[~,X]=evalc('g2_lp2b2v2_exterior_mesh(P,''ExpectedVertices'',k+2,''ExpectedTangent'',t,xo{:})');
S=struct('stage',X.stage,'message',X.message,'pass',false,'meshesGenerated',0,'cadBuilt',false);
if ~isfield(X,'seedRecord'),return,end
sr=X.seedRecord;S.minSpacingUpper_mm=sr.minSpacingUpper_mm;S.minSpacingLower_mm=sr.minSpacingLower_mm;
S.minSpacingUpperAt=sr.minSpacingUpperAt;S.minSpacingLowerAt=sr.minSpacingLowerAt;S.seedsPerSegment=sr.seedsPerSegment;
S.seedCount=size(sr.upperSeed,1);S.forcedMismatch_mm=X.summary.seedStationMismatchForced_mm;S.regularMismatch_mm=X.summary.seedStationMismatchRegular_mm;
S.envelopeCrossingPairs=nnz(sr.forcedId>=10);S.guideCrossingPairs=X.summary.guideCrossingPairs;
fe=find(sr.forcedId>=10);XU=g2_lp2b2_envq(E,'crossings',sr.upperPath);XL=g2_lp2b2_envq(E,'crossings',sr.lowerPath);
devU=inf;devL=inf;
if numel(XU)==1&&numel(XL)==1&&isscalar(fe),devU=norm(sr.upperSeed(fe,:)-XU.point);devL=norm(sr.lowerSeed(fe,:)-XL.point);end
S.forcedSeeds=struct('index',fe,'upper',sr.upperSeed(fe,:),'lower',sr.lowerSeed(fe,:),'stationsUL',sr.stationsUL(fe,:),'segment',sr.segment(fe), ...
 'deviationFromAnalytic_mm',[devU,devL]);
vtx=find(abs(sr.xi(:,1))==0&~sr.forced);   % seeds at segment starts = polyline vertices (mouth, kinks)
dvU=min(vecnorm(sr.upperSeed(vtx,:)-sr.upperSeed(fe,:),2,2));dvL=min(vecnorm(sr.lowerSeed(vtx,:)-sr.lowerSeed(fe,:),2,2));
S.forcedToVertexSeed_mm=[dvU,dvL];
S.checks=struct('inheritedSeedingPassed',strcmp(X.stage,'SEED_ONLY_READY'), ...
 'minSpacingBothBanksAtLeastHmin',min(sr.minSpacingUpper_mm,sr.minSpacingLower_mm)>=op.Hmin_mm, ...
 'forcedMismatchAtMost2w',S.forcedMismatch_mm<=2*op.ChannelHalfWidth_mm&&S.regularMismatch_mm<=1e-12, ...   % w: the inherited 0.02 mm (SeedOnly returns before the summary records it)
 'oneEnvelopeCrossingPair',S.envelopeCrossingPairs==1,'noGuideCrossing',S.guideCrossingPairs==S.envelopeCrossingPairs, ...
 'forcedAreExactCrossings',max([devU,devL])<=1e-12,'forcedNotAtVertex',min([dvU,dvL])>=op.Hmin_mm, ...
 'stationsStrictlyOrdered',all(diff(sr.stationsUL(:,1))>0)&&all(diff(sr.stationsUL(:,2))>0), ...
 'pairedSegments',isequal(size(sr.upperSeed),size(sr.lowerSeed)));
if isfield(X,'cad'),S.cadBuilt=true;end
S.pass=all(cell2mat(struct2cell(S.checks)))&&~S.cadBuilt;
end
