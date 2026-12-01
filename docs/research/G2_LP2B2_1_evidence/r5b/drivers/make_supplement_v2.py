"""Derive scripts/g2/lp2b2v2d/lp2b2v2d_e4_supplement_v2_informative.py from the unchanged, frozen lp2b2v2d_e4_supplement.py (asserted
replacements). INFORMATIVE ONLY, written AFTER E4: the frozen supplement gave E4_HOLD on s_cadBinding because its key list included
summary.controls, which the CAD-only E4CAD arm never records (g2_lp2b2v2d_exterior_mesh returns for CADOnly before R.summary.controls is set).
v2 removes 'controls' from the CAD-binding keys and instead requires (i) E4CAD summary has NO controls field and (ii) the E4 controls equal the
historical E3 controls (also in s_settingsVsE3). Nothing else changes. The frozen verdict stands; v2 does not replace it."""
import os
WT = r'<worktree>'
src = os.path.join(WT, 'scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_e4_supplement.py'); dst = os.path.join(WT, 'scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_e4_supplement_v2_informative.py')
t = open(src, encoding='utf-8').read().replace('\r\n', '\n')
R = [
 ('"""LP2-B2.1-WP2-R5B SUPPLEMENTARY read-only verification of E4 (review 6104196364).',
  '"""INFORMATIVE v2 of lp2b2v2d_e4_supplement.py, derived AFTER E4 (make_supplement_v2.py): the CAD-binding key list no longer contains\n'
  "'controls' (never recorded by the CAD-only E4CAD arm); instead the E4CAD summary must have no controls field and the E4 controls must equal E3.\n"
  'It does NOT replace the frozen supplement verdict.\n'
  'LP2-B2.1-WP2-R5B SUPPLEMENTARY read-only verification of E4 (review 6104196364).', 1),
 ("'hface', 'envelopeProbe', 'seedsPerSegment', 'controls', 'holeHedge_mm', 'ringHedge_mm']\n",
  "'hface', 'envelopeProbe', 'seedsPerSegment', 'holeHedge_mm', 'ringHedge_mm']\n", 1),
 ("c['s_cadBinding'] = (bool(sc) and all(k in s4 and s4.get(k) == sc.get(k) for k in CADK)",
  "c['s_cadBinding'] = (bool(sc) and 'controls' not in sc and s4.get('controls') == ((E3.get('exterior') or {}).get('summary') or {}).get('controls') and all(k in s4 and s4.get(k) == sc.get(k) for k in CADK)", 1),
 ("'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4Supplement.r5b',", "'schema': 'NewMetacomp.G2.LP2B2_1.V2DE4Supplement.r5b.v2informative', 'informativeOnly': True,", 1),
 ("print('E4 SUPPLEMENT', res['verdict']", "print('E4 SUPPLEMENT v2 (INFORMATIVE)', res['verdict']", 1)]
for a, b, n in R:
    assert t.count(a) == n, a[:80]; t = t.replace(a, b)
assert not os.path.exists(dst); open(dst, 'w', encoding='utf-8', newline='\n').write(t); print('derived', dst)
