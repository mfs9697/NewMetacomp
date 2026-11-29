"""Read-only: compare ring-1 circle node angles of the pilot_v2b/H export with the accepted soft1 S11 export (and its parent-state polygon count).
usage: python -P diag_ring1b.py <HExport> <S11Export> <freezeDir> <out.json>"""
import json, os, sys
import numpy as np
HX, SX, FD, OUT = sys.argv[1:5]
def rd(d, n):
    IX = {x['file'][:-4]: x for x in json.load(open(os.path.join(d, 'RAW_INDEX.json'), encoding='utf-8'))}
    return np.fromfile(os.path.join(d, IX[n]['file']), dtype='<f8').reshape([int(s) for s in IX[n]['shape']], order='F')
F = json.load(open(os.path.join(FD, 'S12_CANDIDATES.json'), encoding='utf-8')); g = F['geometry']; c = np.array(g['centres_mm'])[0]; RR = g['ringR_mm']
def ring(d):
    X = rd(d, 'X3'); r = np.linalg.norm(X - c, axis=1); on = np.abs(r - RR) <= 1e-9
    return np.sort(np.mod(np.degrees(np.arctan2(X[on, 1] - c[1], X[on, 0] - c[0])), 360)), rd(d, 'crackPolyline')[-1]
aH, tH = ring(HX); aS, tS = ring(SX)
extra = [float(a) for a in aH if np.min(np.abs((aS - a + 180) % 360 - 180)) > 1e-7]
missing = [float(a) for a in aS if np.min(np.abs((aH - a + 180) % 360 - 180)) > 1e-7]
tipAng = float(np.mod(np.degrees(np.arctan2(tH[1] - c[1], tH[0] - c[0])), 360))
gH = np.diff(np.concatenate([aH, [aH[0] + 360]]))
res = {'H_nodes': len(aH), 'S11_nodes': len(aS), 'extraInH_deg': extra, 'missingInH_deg': missing, 'tipDirectionFromCentre1_deg': tipAng,
       'H_gaps_deg': {'min': float(gH.min()), 'max': float(gH.max()), 'distinct': sorted(set(np.round(gH, 6).tolist()))[:10]},
       'extraNodes': [{'angle_deg': a, 'xy': (c + RR * np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])).tolist(),
                       'distTip_mm': float(np.linalg.norm(c + RR * np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) - tH))} for a in extra]}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1); print(json.dumps(res, indent=1))
