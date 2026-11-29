"""Read-only diagnosis of the H HOLD (no MATLAB, no mesh): locate the ring-1 circle nodes of the pilot_v2b/H export that are not vertices of the
regular 76-gon, relate them to the tip, the 15 mm tip-guide circle, the envelope and the parent ring polygon; compare the mesh ring-1 vertices
with the accepted S11 mesh. usage: python -P diag_ring1.py <exportDir> <freezeDir> <s11ExportDir> <out.json>"""
import json, math, os, sys
import numpy as np
XD, FD, SX, OUT = sys.argv[1:5]
def rd(d, n):
    IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(d, 'RAW_INDEX.json'), encoding='utf-8'))}
    return np.fromfile(os.path.join(d, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
F = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8')); g = F['geometry']; C = np.array(g['centres_mm']); RR = g['ringR_mm']
res = {}
for tag, d in (('H_S12_pilot', XD), ('soft1_S11_accepted', SX)):
    X3 = rd(d, 'X3'); T3 = rd(d, 'T3').astype(int) - 1; P = rd(d, 'crackPolyline'); tip = P[-1]
    r = np.linalg.norm(X3 - C[0], axis=1); on = np.where(np.abs(r - RR) <= 1e-9)[0]
    th = np.mod(np.degrees(np.arctan2(X3[on, 1] - C[0][1], X3[on, 0] - C[0][0])), 360)
    o = np.argsort(th); th = th[o]; on = on[o]
    # nearest regular 76-gon phase: the phase that best fits most nodes
    ph = np.mod(th[0], 360 / 76); dev = np.abs(np.mod(th - ph + 180 / 76, 360 / 76) - 180 / 76)
    irr = np.where(dev > 1e-6)[0]
    near = [{'node': int(on[i]), 'angle_deg': float(th[i]), 'devFromRegular_deg': float(dev[i]), 'xy': X3[on[i]].tolist(),
             'distTip_mm': float(np.linalg.norm(X3[on[i]] - tip)), 'distTip_minus15_mm': float(np.linalg.norm(X3[on[i]] - tip) - 15)} for i in irr]
    gaps = np.diff(np.concatenate([th, [th[0] + 360]]))
    res[tag] = {'ring1CircleNodes': int(len(on)), 'tip': tip.tolist(), 'tipToCentre1_mm': float(np.linalg.norm(tip - C[0])),
                'tipToRingCircle_mm': float(np.linalg.norm(tip - C[0]) - RR), 'irregularNodes': near, 'minGap_deg': float(gaps.min()), 'maxGap_deg': float(gaps.max()),
                'nodesWithin15mmOfTip': int(np.sum(np.linalg.norm(X3[on] - tip, axis=1) < 15))}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps(res, indent=1)[:3000])
