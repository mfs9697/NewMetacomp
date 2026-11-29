"""Markdown tables (Ukrainian) generated from the independent audit LP2B1S11_AUDIT_v2.json; fills the memo template.
usage: python -I make_tables.py <audit.json> <memoTemplate.md> <out.md>"""
import json, sys
A = json.load(open(sys.argv[1], encoding='utf-8')); s = A['science']; T = s['S11']; E = s['evolution']; Q = s['S12']
cases = ['H', 'stiff13', 'soft2', 'soft1']
lab = {'H': 'H (000, 1)', 'stiff13': 'stiff13 (101, 2)', 'soft2': 'soft2 (010, 0,5)', 'soft1': 'soft1 (100, 0,5)'}
ua = lambda x, f: (f % x).replace('.', ',').replace('-', '−')
j3 = lambda v, f: ' / '.join(ua(x, f) for x in v)
rows = ['| Архітектура (маска, E_к/E_м) | K_I, МПа·√мм | K_II, МПа·√мм | K_II/K_I | ψ = atan(K_II/K_I), ° | J, Н/мм | G, Н/мм | F_G | θ_MTS, ° | курс, ° |',
        '|---|---|---|---|---|---|---|---|---|---|']
for c in cases:
    t = T[c]
    rows.append(f"| {lab[c]} | {ua(t['KI'], '%.10f')} | {ua(t['KII'], '%.9e')} | {ua(t['KIIoverKI'], '%.7f')} | {ua(t['mixityPsi_deg'], '%.5f')} | {ua(t['J'], '%.9e')} | "
                f"{ua(t['G'], '%.9e')} | {ua(t['F_G'], '%+.6f')} | {ua(t['MTS_deg'], '%+.6f')} | {ua(t['heading_deg'], '%.6f')} |")
tab1 = '\n'.join(rows)
rows = ['| Архітектура | вершина (x, y), мм | зміщення від H: бічне / вздовж / повне, мм | податливість, мм/Н |', '|---|---|---|---|']
for c in cases:
    t = T[c]
    rows.append(f"| {lab[c]} | ({ua(t['tip_mm'][0], '%.6f')}; {ua(t['tip_mm'][1], '%.6f')}) | {ua(t['signedLateralOffsetFromH_mm'], '%+.4f')} / "
                f"{ua(t['alongOffsetFromH_mm'], '%+.4f')} / {ua(t['offsetFromH_mm'], '%.4f')} | {ua(t['compliance_mm_per_N'], '%.6e')} |")
tab2 = '\n'.join(rows)
rows = ['| Архітектура | вершина → коло кільця 1 / 2 / 3, мм | остання ланка → полігон кільця 1 / 2 / 3, мм | остання ланка → полігон отвору 1 / 2 / 3, мм | зазор напрямного кола 1 / 2 / 3, мм | класифікація |',
        '|---|---|---|---|---|---|']
for c in cases:
    t = T[c]
    rows.append(f"| {lab[c]} | {j3(t['tipToRingCircle_mm'], '%.4f')} | {j3(t['segmentToRingPolygon_mm'], '%.4f')} | {j3(t['segmentToHolePolygon_mm'], '%.4f')} | "
                f"{j3(t['guideRingGap_mm'], '%.4f')} | `{t['classification']}` |")
tab2b = '\n'.join(rows)
rows = ['| Стан | s, мм | F_G stiff13 | F_G soft2 | F_G soft1 | приріст F_G soft1 | бічне зміщення soft1 від H, мм | 10³·K_II/K_I soft1 | 10³·K_II/K_I H | θ_MTS soft1 / H, ° |',
        '|---|---|---|---|---|---|---|---|---|---|']
inc = [None] + s['soft1_F_G_increments']
for k in range(12):
    rows.append(f"| S{k} | {ua(E['soft1'][k]['s_mm'], '%.1f')} | {ua(E['stiff13'][k]['F_G'], '%+.6f')} | {ua(E['soft2'][k]['F_G'], '%+.6f')} | {ua(E['soft1'][k]['F_G'], '%+.6f')} | "
                f"{'—' if inc[k] is None else ua(inc[k], '%+.6f')} | {ua(E['soft1'][k]['lateralOffsetFromH_mm'], '%+.5f')} | {ua(1e3 * E['soft1'][k]['KIIoverKI'], '%.4f')} | "
                f"{ua(1e3 * E['H'][k]['KIIoverKI'], '%.4f')} | {ua(E['soft1'][k]['MTS_deg'], '%+.3f')} / {ua(E['H'][k]['MTS_deg'], '%+.3f')} |")
tab3 = '\n'.join(rows)
g = s['G_increase_S10_to_S11']
tab4 = ' | '.join(f"{c}: {ua(100 * g[c], '%+.3f')} %" for c in cases)
rows = ['| Кандидат S12 (лише інформація) | вершина (x, y), мм | курс, ° | вершина → коло кільця 1, мм | ланка → полігон кільця 1 / отвору 1, мм | зазор напрямного кола 1, мм | кільце 1 | класифікація (запобіжник) |',
        '|---|---|---|---|---|---|---|---|']
for c in cases:
    q = Q[c]
    rows.append(f"| {lab[c]} | ({ua(q['S12tip_mm'][0], '%.6f')}; {ua(q['S12tip_mm'][1], '%.6f')}) | {ua(q['S12heading_deg'], '%.4f')} | {ua(q['tipToRingCircle_mm'][0], '%.4f')} | "
                f"{ua(q['segmentToRingPolygon_mm'][0], '%.4f')} / {ua(q['segmentToHolePolygon_mm'][0], '%.4f')} | {ua(q['guideRingGap_mm'][0], '%+.4f')} | "
                f"{'активне' if q['nearestGuideRingActive'] else 'пасивне'} | `{q['classificationAudit']}` |")
tab5 = '\n'.join(rows)
t = open(sys.argv[2], encoding='utf-8').read()
for k, v in (('{TAB_S11_K}', tab1), ('{TAB_S11_GEOM}', tab2), ('{TAB_S11_CLEAR}', tab2b), ('{TAB_EVOLUTION}', tab3), ('{TAB_G_GROWTH}', tab4), ('{TAB_S12}', tab5)):
    assert t.count(k) == 1, k; t = t.replace(k, v)
assert '{' + 'TAB' not in t
open(sys.argv[3], 'w', encoding='utf-8', newline='\n').write(t)
print('memo written')
