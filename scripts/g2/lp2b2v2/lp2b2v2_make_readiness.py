"""Write matlab/g2/lp2b2v2/G2_LP2B2_1_V2_READINESS.json: the readiness record a FUTURE released pilot would be invoked with (preregistration
v2a + the four analytic v2 design records in the field layout g2_lp2b2v2_pilot compares). It releases nothing: pilot.released stays false.
usage: python -I lp2b2v2_make_readiness.py <execRepo> <v2Analysis.json> <independent.json> <out.json>"""
import copy, hashlib, json, os, sys
R, AF, IF, OUT = sys.argv[1:5]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
P = lambda r: os.path.join(R, *r.split('/'))
pp = 'matlab/g2/lp2b2v2/G2_LP2B2_1_PREREG_v2a.json'; pre = json.load(open(P(pp), encoding='utf-8'))
A = json.load(open(AF, encoding='utf-8')); I = json.load(open(IF, encoding='utf-8'))
assert A['pass'] and A['outcome'] == 'V2_DESIGN_READY' and I['pass']
r = copy.deepcopy(pre)
r['schema'] = 'NewMetacomp.G2.LP2B2_1.V2Readiness.v1'; r['status'] = 'V2_DESIGN_READY_PILOT_NOT_RELEASED'
r['basedOn'] = {'preregistration': {'path': pp, 'sha256': fsha(P(pp))}, 'analysis': {'path': os.path.relpath(AF, R).replace('\\', '/'), 'sha256': fsha(AF)},
                'independent': {'path': os.path.relpath(IF, R).replace('\\', '/'), 'sha256': fsha(IF)}}
r['wp1']['designRecords'] = {}
for c in pre['pilot']['order']:
    d = A['cases'][c]['design']; i = d['info']; s = A['cases'][c]['seed']
    r['wp1']['designRecords'][c] = {'family': d['family'], 'pass': d['pass'], 'failedGates': d['failedGates'], 'gateNames': sorted(d['gates']),
                                    'envelopeArea_mm2': i['envelopeArea_mm2'], 'minJoinDistance_mm': i['minJoinDistance_mm'],
                                    'crossingToPolylineVertex_mm': i['crossingToPolylineVertex_mm'], 'upperCrossingToVertex_mm': i['upperCrossingToVertex_mm'],
                                    'lowerCrossingToVertex_mm': i['lowerCrossingToVertex_mm'], 'predictedMismatch_mm': i['predictedMismatch_mm'],
                                    'actualMinSeedSpacing_mm': [s['minSpacingUpper_mm'], s['minSpacingLower_mm']], 'additionalRefinedArea_mm2': i['additionalRefinedArea_mm2']}
r['pilot']['released'] = False
r['pilot']['releaseRequires'] = 'a separate independent review of this readiness record and an explicit investigator release; order H, stiff13, soft2, soft1; at most one mesh each; global stop on the first failure'
assert not os.path.exists(OUT), OUT
json.dump(r, open(OUT, 'w', encoding='utf-8', newline='\n'), indent=1)
print('readiness written', r['status'])
