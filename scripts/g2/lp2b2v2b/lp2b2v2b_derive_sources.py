"""Derive matlab/g2/lp2b2v2b/g2_lp2b2v2b_pilot.m from the UNCHANGED, protected matlab/g2/lp2b2v2/g2_lp2b2v2_pilot.m by asserted text
replacements (each pattern exactly once). The ONLY behavioural change: the verified vendor-path initialization g2_lp2b2v2b_init(C) (the line
of the accepted drivers, addpath(fullfile(C.here,'vendor_p010_a14d8872'),'-begin'), plus resolution/hash checks) at entry, BEFORE any
attempt folder, CAD or mesh; a failing initialization is G2LP2B2:HOLD_INIT. The attempt record carries the initialization record and the
schema tag v2b. Envelope, seeding, block builder, join, mesh controls, phase contract and checks are unchanged (same callees).
usage: python -I lp2b2v2b_derive_sources.py <repo>"""
import os, sys
R = sys.argv[1]
src = os.path.join(R, 'matlab', 'g2', 'lp2b2v2', 'g2_lp2b2v2_pilot.m'); dst = os.path.join(R, 'matlab', 'g2', 'lp2b2v2b', 'g2_lp2b2v2b_pilot.m')
t = open(src, 'rb').read().decode('utf-8').replace('\r\n', '\n')
REP = [
 ("function R=g2_lp2b2v2_pilot(caseId,C,pr,outRoot)\n",
  "function R=g2_lp2b2v2b_pilot(caseId,C,pr,outRoot)\n"
  "%G2_LP2B2V2B_PILOT  LP2-B2.1-WP2-R1 (v2b) entry point, derived from the unchanged g2_lp2b2v2_pilot by lp2b2v2b_derive_sources.py.\n"
  "% ONLY change: the verified vendor-path initialization g2_lp2b2v2b_init(C) at entry (before any folder, CAD or mesh; HOLD_INIT on failure)\n"
  "% and the initialization record in the attempt record. PROSPECTIVE: requires independent review and an explicit investigator release.\n"),
 ("ord=cellstr(pr.pilot.order);i=find(strcmp(ord,caseId));",
  "Ini=g2_lp2b2v2b_init(C);bad=fieldnames(Ini.checks);bad=bad(~cell2mat(struct2cell(Ini.checks)));\n"
  "assert(Ini.pass,'G2LP2B2:HOLD_INIT','Vendor initialization failed: %s',strjoin(bad,', '));\n"
  "ord=cellstr(pr.pilot.order);i=find(strcmp(ord,caseId));"),
 ("R=struct('schema','NewMetacomp.G2.LP2B2_1.PilotAttempt.v2',",
  "R=struct('schema','NewMetacomp.G2.LP2B2_1.PilotAttempt.v2b','initialization',Ini,"),
]
for a, b in REP:
    n = t.count(a); assert n == 1, (n, a[:80]); t = t.replace(a, b)
os.makedirs(os.path.dirname(dst), exist_ok=True)
assert not os.path.exists(dst) or open(dst, encoding='utf-8').read() == t, dst
open(dst, 'w', encoding='utf-8', newline='\n').write(t)
print('derived', os.path.basename(dst), len(REP), 'replacements')
