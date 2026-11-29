"""Write matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2a.json: amendment of preregistration v2 BEFORE any four-candidate result was observed.
Defect of v2: pilot.controls (copied from v1) lacks ChannelHalfWidth_mm, which g2_lp2b2v2_seedcheck reads; analysis attempt 1 (analysis_v1)
crashed on the first candidate before printing or writing any result. The ONLY change: pilot.controls.ChannelHalfWidth_mm = 0.02 (the
inherited value, confirmed from the inputParser default of the unchanged g2_lp2a2_exterior_mesh and equal to wp1.parameters.channelHalfWidth_mm).
v2 stays committed and is superseded (pinned here). No code, gate, threshold or parameter changes.
usage: python -I lp2b2v2_make_prereg_v2a.py <execRepo> <out.json>"""
import copy, hashlib, json, os, re, sys
R, OUT = sys.argv[1:3]
P = lambda r: os.path.join(R, *r.split('/'))
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
v2p = 'matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2.json'; v2 = json.load(open(P(v2p), encoding='utf-8'))
src = open(P('matlab/g2/lp2a2/g2_lp2a2_exterior_mesh.m'), encoding='utf-8').read()
w = float(re.search(r"addParameter\(ip,'ChannelHalfWidth_mm',([0-9.]+),", src).group(1))
assert w == 0.02 == v2['wp1']['parameters']['channelHalfWidth_mm'] and 'ChannelHalfWidth_mm' not in v2['pilot']['controls']
a = copy.deepcopy(v2)
a['schema'] = 'NewMetacomp.G2.LP2B2_1.Preregistration.v2a'
a['status'] = 'PREREGISTERED_V2A_ANALYSIS_PENDING'
a['amendment'] = {'supersedes': {'path': v2p, 'sha256': fsha(P(v2p))},
                  'defect': 'pilot.controls lacked ChannelHalfWidth_mm (read by g2_lp2b2v2_seedcheck); analysis attempt 1 crashed on the first candidate before printing or writing any result (empty outputs/g2_lp2b2_1_v2/analysis_v1 preserved)',
                  'change': 'pilot.controls.ChannelHalfWidth_mm = 0.02 (inherited default of g2_lp2a2_exterior_mesh; equal to wp1.parameters.channelHalfWidth_mm)',
                  'unchanged': 'all code, pins, gates, thresholds, parameters, contract, controls and stop rules', 'resultsObservedBeforeAmendment': False}
a['pilot']['controls']['ChannelHalfWidth_mm'] = w
assert not os.path.exists(OUT), OUT
json.dump(a, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('prereg v2a written; supersedes v2', a['amendment']['supersedes']['sha256'][:12])
