"""Derive scripts/g2/lp2b2v2d/lp2b2v2d_r5a_protected_v2.py from the unchanged lp2b2v2d_r5a_protected.py (asserted replacements). The run-1
record of the original checker is preserved (FAIL on onlyR5AOutputsNew / r5aOutputsEqualArchiveRecord: 2 pre-existing WP2-R1 files of
recovery_v2b, byte-identical to the v2b recovery archive record 6e016fa8, were never added to the ledger union)."""
import os
WT = r'<worktree>'
src = os.path.join(WT, 'scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_r5a_protected.py'); dst = os.path.join(WT, 'scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_r5a_protected_v2.py')
t = open(src, encoding='utf-8').read().replace('\r\n', '\n')
R = [
 ('"""Read-only protected-record check for LP2-B2.1-WP2-R5A (design only; zero CAD, mesh or FEM).',
  '"""Versioned v2 of lp2b2v2d_r5a_protected.py (preserved with its failed run 1). Difference: files under outputs/g2_lp2b2_1_v2 outside the 1693\n'
  'union that lie in recovery_v2b (WP2-R1) are admitted ONLY if every one equals the committed v2b recovery archive record\n'
  '(docs/research/G2_LP2B2_1_evidence/v2b/V2B_ARCHIVE_RECORD.json, archive 6e016fa8); they are then added to the union and reported as\n'
  'preExistingArchivedOutsideLedger (a ledger gap of an earlier stage, not an R5A change).\n'
  'Read-only protected-record check for LP2-B2.1-WP2-R5A (design only; zero CAD, mesh or FEM).', 1),
 ("newTop = sorted({k.split('/')[2] for k in newOut}); crit['onlyR5AOutputsNew'] = newTop == ['v2d_r5a_software_controls']\n",
  "newTop = sorted({k.split('/')[2] for k in newOut})\n"
  "V2B = json.load(open(os.path.join(R, 'docs', 'research', 'G2_LP2B2_1_evidence', 'v2b', 'V2B_ARCHIVE_RECORD.json'), encoding='utf-8'))['memberSHA256']\n"
  "pre = {k: v for k, v in newOut.items() if k.split('/')[2] == 'recovery_v2b'}; preOK = all(V2B.get(k) == v for k, v in pre.items())\n"
  "r5aOut = {k: v for k, v in newOut.items() if k.split('/')[2] == 'v2d_r5a_software_controls'}\n"
  "crit['onlyR5AOutputsNew'] = set(newTop) <= {'recovery_v2b', 'v2d_r5a_software_controls'} and 'v2d_r5a_software_controls' in newTop and preOK\n", 1),
 ("crit['r5aOutputsEqualArchiveRecord'] = newOut == recOut", "crit['r5aOutputsEqualArchiveRecord'] = r5aOut == recOut", 1),
 ("'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r5a',", "'schema': 'NewMetacomp.G2.LP2B2_1.ProtectedCheck.r5a.v2', 'preExistingArchivedOutsideLedger': pre, 'preExistingEqualV2bArchiveRecord': preOK,", 1),
 ("'r5aOutputs': len(newOut),", "'r5aOutputs': len(r5aOut),", 1),
 ("'unionFormula': '1693 (R4B) + R5A outputs + new R5A evidence'", "'unionFormula': '1693 (R4B) + pre-existing archived recovery_v2b files outside the ledger + R5A outputs + new R5A evidence'", 1)]
for a, b, n in R:
    assert t.count(a) == n, a[:80]; t = t.replace(a, b)
assert not os.path.exists(dst); open(dst, 'w', encoding='utf-8', newline='\n').write(t); print('derived', dst)
