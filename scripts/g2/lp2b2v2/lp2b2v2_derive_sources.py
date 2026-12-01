"""Derive the LP2-B2.1 v2 sources (matlab/g2/lp2b2v2) from the UNCHANGED v1 sources (matlab/g2/lp2b2, pinned by preregistration v1) by
explicit asserted text replacements (each pattern must occur exactly once). v1 files are never modified.
  g2_lp2b2v2_exterior_mesh.m  <- g2_lp2b2_exterior_mesh.m : + 'SeedOnly' (actual inherited paired seeding, return BEFORE decsg/CAD) and the
                                 seed record (both banks, spacings, argmin location) stored before the inherited mismatch/Hmin HOLD
  g2_lp2b2v2_join.m           <- g2_lp2b2_join.m          : exterior = g2_lp2b2v2_exterior_mesh
  g2_lp2b2v2_design.m         <- g2_lp2b2_design.m        : asymmetric envelope (g2_lp2b2v2_envelope: tip buffer 0, ring buffer 1 mm);
                                 D03 containment with the tip buffer (0); D04/D05 ring buffer (1 mm); D08 collar margin (>= 1 mm);
                                 D13 strengthened to BOTH individual bank crossings and their mean >= Hmin from every polyline vertex
  g2_lp2b2v2_pilot.m          <- g2_lp2b2_pilot.m         : design/join/checks v2 (prospective; NOT executed in LP2-B2.1-A1)
usage: python -I lp2b2v2_derive_sources.py <repo>"""
import os, sys
R = sys.argv[1]; src = os.path.join(R, 'matlab', 'g2', 'lp2b2'); dst = os.path.join(R, 'matlab', 'g2', 'lp2b2v2')
rd = lambda f: open(os.path.join(src, f), 'rb').read().decode('utf-8').replace('\r\n', '\n')


def apply(t, reps, name):
    for a, b in reps:
        n = t.count(a); assert n == 1, (name, n, a[:90]); t = t.replace(a, b)
    return t


os.makedirs(dst, exist_ok=True); out = {}
# ---------------------------------------------------------------- exterior
out['g2_lp2b2v2_exterior_mesh.m'] = apply(rd('g2_lp2b2_exterior_mesh.m'), [
 ("function R = g2_lp2b2_exterior_mesh(P, varargin)\n",
  "function R = g2_lp2b2v2_exterior_mesh(P, varargin)\n"
  "%G2_LP2B2V2_EXTERIOR_MESH  LP2-B2.1 v2 copy of g2_lp2b2_exterior_mesh (derived by lp2b2v2_derive_sources.py); differences:\n"
  "%  - the seed record (both banks: seeds, segments, xi, forced flags and ids, centre-line stations, consecutive spacings and the location\n"
  "%    of the minimum) is stored in R.seedRecord BEFORE the inherited mismatch / Hmin HOLD;\n"
  "%  - 'SeedOnly',true returns after that HOLD check, BEFORE decsg, CAD or any mesh (pre-CAD verification of the actual inherited seeding).\n"
  "% Inherited documentation of g2_lp2b2_exterior_mesh follows.\n"),
 ("addParameter(ip,'CADOnly',false,@islogical);\n",
  "addParameter(ip,'CADOnly',false,@islogical);\naddParameter(ip,'SeedOnly',false,@islogical);\n"),
 ("if R.summary.seedStationMismatchForced_mm>2*w||R.summary.minSeedSpacing_mm<o.Hmin_mm\n",
  "dU=vecnorm(diff(upperSeed),2,2);dL=vecnorm(diff(lowerSeed),2,2);[mU,iU]=min(dU);[mL,iL]=min(dL);\n"
  "R.seedRecord=struct('upperSeed',upperSeed,'lowerSeed',lowerSeed,'segment',seedSeg,'xi',seedXi,'forced',SP.forced,'forcedId',SP.fid, ...\n"
  " 'stationsUL',[seedSU,seedSL],'spacingUpper',dU,'spacingLower',dL,'minSpacingUpper_mm',mU,'minSpacingLower_mm',mL, ...\n"
  " 'minSpacingUpperAt',struct('index',iU,'station_mm',seedSU(iU),'xy',upperSeed(iU,:)),'minSpacingLowerAt',struct('index',iL,'station_mm',seedSL(iL),'xy',lowerSeed(iL,:)), ...\n"
  " 'seedsPerSegment',mSeg(:).','centreStations',Sc,'upperPath',upperPath,'lowerPath',lowerPath);\n"
  "if R.summary.seedStationMismatchForced_mm>2*w||R.summary.minSeedSpacing_mm<o.Hmin_mm\n"),
 ("rimOrder=[32:-1:1,64:-1:34]';\n",
  "if o.SeedOnly,R.pass=true;R.stage='SEED_ONLY_READY';R.message='Actual inherited paired seeding verified; returned before decsg, CAD or mesh.';return,end\n"
  "rimOrder=[32:-1:1,64:-1:34]';\n"),
], 'exterior')
# ---------------------------------------------------------------- join
out['g2_lp2b2v2_join.m'] = apply(rd('g2_lp2b2_join.m'), [
 ("function R = g2_lp2b2_join(P, varargin)\n",
  "function R = g2_lp2b2v2_join(P, varargin)\n%G2_LP2B2V2_JOIN  LP2-B2.1 v2 copy of g2_lp2b2_join: identical except the exterior g2_lp2b2v2_exterior_mesh (derived).\n"),
 ("E=g2_lp2b2_exterior_mesh(P,", "E=g2_lp2b2v2_exterior_mesh(P,"),
], 'join')
# ---------------------------------------------------------------- design
out['g2_lp2b2v2_design.m'] = apply(rd('g2_lp2b2_design.m'), [
 ("function D=g2_lp2b2_design(P,mask,pol,prm,ringPolys)\n",
  "function D=g2_lp2b2v2_design(P,mask,pol,prm,ringPolys)\n"
  "%G2_LP2B2V2_DESIGN  LP2-B2.1 v2 copy of g2_lp2b2_design (derived by lp2b2v2_derive_sources.py): ASYMMETRIC envelope\n"
  "% E = conv(D(T, rT + bT) U D(c, rR + bR)) with prm.tipBuffer_mm = 0 and prm.ringBuffer_mm = 1 (g2_lp2b2v2_envelope); amended gates:\n"
  "%  D03 original tip guide D(T,15) inside with the tip buffer bT (= 0: containment, no extra buffer)\n"
  "%  D04/D05 ring disk and ring contour (circle and actual polygon) >= bR (1 mm) inside the envelope (unchanged meaning)\n"
  "%  D08 collar D(T,3.3) inside with margin >= prm.collarMargin_mm (1 mm)\n"
  "%  D13 BOTH individual bank crossing stations and their mean >= Hmin from every polyline vertex (v1 tested the mean only)\n"
  "% All other gates unchanged. The actual inherited seed spacing is verified separately (g2_lp2b2v2_seedcheck).\n"
  "% Inherited documentation of g2_lp2b2_design follows.\n"),
 ("E=g2_lp2b2_envelope(tip,prm.tipGuideRadius_mm,cen(i,:),R,prm.buffer_mm);",
  "E=g2_lp2b2v2_envelope(tip,prm.tipGuideRadius_mm,prm.tipBuffer_mm,cen(i,:),R,prm.ringBuffer_mm);"),
 ("b=prm.buffer_mm;dB=", "b=prm.ringBuffer_mm;bT=prm.tipBuffer_mm;dB="),
 ("g.D03_tipGuideInsideWithBuffer=ins(tip)&&dT-prm.tipGuideRadius_mm>=b-1e-12;",
  "g.D03_tipGuideInsideWithBuffer=ins(tip)&&dT-prm.tipGuideRadius_mm>=bT-1e-12;   % v2: tip buffer bT = 0 (containment)"),
 ("g.D08_collarInsideWithBuffer=dT-ro>=b-1e-12;",
  "g.D08_collarInsideWithBuffer=dT-ro>=prm.collarMargin_mm-1e-12;   % v2: collar margin >= 1 mm"),
 ("vs=NaN;if okB,vs=min(abs(.5*(sU+sL)-Sc));end\ng.D13_crossingAwayFromPolylineVertices=okB&&vs>=prm.Hmin_mm;",
  "vs=NaN;vsU=NaN;vsL=NaN;if okB,vs=min(abs(.5*(sU+sL)-Sc));vsU=min(abs(sU-Sc));vsL=min(abs(sL-Sc));end\n"
  "g.D13_crossingAwayFromPolylineVertices=okB&&min([vs,vsU,vsL])>=prm.Hmin_mm;   % v2: both individual banks and the mean"),
 ("'minJoinDistance_mm',jd,'crossingToPolylineVertex_mm',vs,",
  "'minJoinDistance_mm',jd,'crossingToPolylineVertex_mm',vs,'upperCrossingToVertex_mm',vsU,'lowerCrossingToVertex_mm',vsL,"),
], 'design')
# ---------------------------------------------------------------- pilot (prospective)
out['g2_lp2b2v2_pilot.m'] = apply(rd('g2_lp2b2_pilot.m'), [
 ("function R=g2_lp2b2_pilot(caseId,C,pr,outRoot)\n",
  "function R=g2_lp2b2v2_pilot(caseId,C,pr,outRoot)\n"
  "%G2_LP2B2V2_PILOT  LP2-B2.1 v2 copy of g2_lp2b2_pilot (derived): design g2_lp2b2v2_design, join g2_lp2b2v2_join, checks\n"
  "% g2_lp2b2v2_checks. PROSPECTIVE: requires a separate independent review and an explicit investigator release; not executed in A1.\n"),
 ("prm=pr.wp1.parameters;Dz=g2_lp2b2_design(P,mask,pol,prm,St.clearanceGeometry.ringPolygons);",
  "prm=pr.wp1.parameters;Dz=g2_lp2b2v2_design(P,mask,pol,prm,St.clearanceGeometry.ringPolygons);"),
 ("[~,D]=evalc('g2_lp2b2_join(P,", "[~,D]=evalc('g2_lp2b2v2_join(P,"),
 ("[ck,Rc]=g2_lp2b2_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz);", "[ck,Rc]=g2_lp2b2v2_checks(D,P,t,k,mask,cs,Ref,C,pr,Dz);"),
 ("R=struct('schema','NewMetacomp.G2.LP2B2_1.PilotAttempt.v1',", "R=struct('schema','NewMetacomp.G2.LP2B2_1.PilotAttempt.v2',"),
], 'pilot')
for f, t in out.items():
    p = os.path.join(dst, f); assert not os.path.exists(p) or open(p, encoding='utf-8').read() == t, p
    open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('derived', sorted(out))
