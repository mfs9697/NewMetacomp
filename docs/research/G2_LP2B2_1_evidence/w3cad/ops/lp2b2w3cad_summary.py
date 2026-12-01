"""LP2-B2.1-WP3-CAD reporting helper (written after the four arms; reads records only, no CAD / mesh): per-arm numerical checks, accounting,
time and memory, and the SHA-256 of every key campaign record. usage: python -I lp2b2w3cad_summary.py <execRepo> <out.json>"""
import hashlib, json, os, sys
R, OUT = sys.argv[1:3]; C = os.path.join(R, 'outputs', 'g2_lp2b2_1_w3', 'campaign'); P = lambda *a: os.path.join(C, *a)
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None
J = lambda p: json.load(open(p, encoding='utf-8-sig'))
RD = J(os.path.join(R, 'matlab', 'g2', 'lp2b2w3', 'G2_LP2B2_1_W3A_READINESS.json')); NAMES = RD['campaign']['cadBooleans']
arms = {}
for cs in ['H', 'stiff13', 'soft2', 'soft1']:
    A = J(P('cad', cs, 'ARM.json')); AC = J(P('cad', cs + '_driver', 'ARM_CALLS.json')); W = J(P('verdicts', f'CAD_VERIFY_{cs}.json')); V = J(P('verdicts', f'CAD_{cs}.json'))
    PD = J(P('checks', cs, 'PROFILE_DETAIL.json')); PS = J(P('checks', cs, 'PRESTART.json')); G = J(P('gates', f'CAD_{cs}.json')); s = A['v2d']['summary']
    arms[cs] = {
        'verdict': V['verdict'], 'verify': W['verdict'], 'gate': G['pass'],
        'w3CadBooleans': f"{sum(1 for n in NAMES if A['cadChecks'].get(n) is True)}/{len(NAMES)}",
        'independentChecks': f"{sum(W['checks'].values())}/{len(W['checks'])}", 'bindingChecks': f"{sum(V['binding']['checks'].values())}/{len(V['binding']['checks'])}",
        'cadInternalChecks': f"{sum(A['v2d']['cad']['checks'].values())}/{len(A['v2d']['cad']['checks'])}", 'admissibility': A['v2d']['admissibility']['pass'],
        'stateSHA256': A['stateSHA256'], 'tip_mm': A['envelope']['tip_mm'], 'centre_mm': A['envelope']['centre_mm'],
        'cadFaces': s['cadFaces'], 'cadEdges': s['cadEdges'], 'cadVertices': s['cadVertices'], 'seedCount': s['seedCount'], 'seedSpacing_mm': s['seedSpacing_mm'],
        'minSeedSpacing_mm': s['minSeedSpacing_mm'], 'forcedSeedMismatch_mm': s['seedStationMismatchForced_mm'], 'envelopeCrossingPairs': s['envelopeCrossingPairs'],
        'ringHedge_mm': s['ringHedge_mm'], 'holeHedge_mm': s['holeHedge_mm'],
        'ringBreakpointMismatchMax_mm': max(A['v2d']['ringSubdivision']['breakpointMismatch_mm']), 'holeBreakpointMismatchMax_mm': max(A['v2d']['holeSubdivision']['breakpointMismatch_mm']),
        'crossingVertexDeviation_mm': A['v2d']['cad']['crossingVertexDeviation_mm'], 'droppedLength_mm': A['v2d']['cad']['droppedLength_mm'],
        'faceAreas_mm2': W['info']['faceAreas_mm2'], 'tangentLengths_mm': [t['length_mm'] for t in W['info']['tangentSegments']],
        'arcSpanR1_rad': W['info']['arcSpanR1_rad'], 'arcSpanR2_rad': W['info']['arcSpanR2_rad'], 'maxArcEndpointHullDistance_mm': W['info']['maxArcEndpointHullDistance_mm'],
        'accounting': V['binding']['info']['accountingCad']['got'],
        'createpde': {'calls': PD['createpdeCalls'], 'parents': PD['createpdeParents'], 'preflightProbeCalls': PD['preflightProbeCalls'], 'manifestExpected': 2},
        'time': {'startedUTC': A['startedUTC'], 'endedUTC': A['endedUTC'], 'armSeconds': A['seconds'], 'wallSecondsArmCalls': AC.get('wall_s', AC.get('wallSeconds'))},
        'memory_GiB': {'prestartFree': PS['freePhysicalGiB'], 'inMatlabBefore': A['memoryBefore_GiB'], 'inMatlabAfter': A['memoryAfter_GiB'], 'peakWorkingSet': AC.get('peakWorkingSet_GiB')},
        'sha256': {k: fsha(p) for k, p in {'ARM.json': P('cad', cs, 'ARM.json'), 'dl.f64': P('cad', cs, 'export', 'dl.f64'), 'ARM_CALLS.json': P('cad', cs + '_driver', 'ARM_CALLS.json'),
                                            'gate': P('gates', f'CAD_{cs}.json'), 'verdict': P('verdicts', f'CAD_{cs}.json'), 'verify': P('verdicts', f'CAD_VERIFY_{cs}.json'),
                                            'driver': P('release', 'drivers', f's_cad_{cs}.m'), 'wrapper': P('release', 'drivers', f's_wrap_cad_{cs}.m'), 'log': P('logs', f's_cad_{cs}.log')}.items()}}
acc = J(P('cad', 'CAD_ACCEPTANCE.json'))
res = {'schema': 'W3CadSummary.v1', 'arms': arms, 'acceptance': {'verdict': acc['verdict'], 'failed': acc['failed'], 'noMeshFolder': acc['noMeshFolder'], 'sha256': fsha(P('cad', 'CAD_ACCEPTANCE.json'))},
       'release': {'sha256': fsha(P('release', 'W3A_RELEASE_CAD.json')), 'manifestSHA256': fsha(P('release', 'W3A_CAD_MANIFEST.json')), 'authorizationTextSHA256': fsha(P('release', 'AUTHORIZATION_CAD.md'))},
       'meshBudget': {'consumed': 5, 'cap': 9, 'newGenerations': sum(a['accounting']['generateMeshMethodCalls'] for a in arms.values())},
       'preservedRefusal': {'path': 'outputs/g2_lp2b2_1_w3/campaign/checks/H/PRESTART_REFUSED_ram5p78.json', 'sha256': fsha(P('checks', 'H', 'PRESTART_REFUSED_ram5p78.json'))}}
assert not os.path.exists(OUT); json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
for cs, a in arms.items():
    print(cs, a['verdict'], a['w3CadBooleans'], a['independentChecks'], a['bindingChecks'], 'mem', a['memory_GiB'], 'sec %.2f' % a['time']['armSeconds'], 'createpde', a['createpde']['calls'])
print('ACCEPT', res['acceptance'])
