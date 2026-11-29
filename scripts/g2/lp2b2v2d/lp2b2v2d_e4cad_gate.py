"""LP2-B2.1-WP2-R5B E4 LAUNCH GATE (review 6104196364: the E4 accept CLI does not consume the E4CAD verdict). Read-only; JSON only. E4 may be
launched only if this gate passes:
 g_pinnedVerdict  pinned lp2b2v2d_e4_accept.py --cad verdict E4CAD_PASS, readinessSHA256 = the FULL readiness SHA-256, failed list empty
 g_14gates        the arm record holds EXACTLY the 14 preregistered E4CAD booleans, all true; stage CAD_ONLY_READY; arm pass
 g_identity       ARM and ARM_CALLS arm E4CAD; ARM_CALLS head = reviewed head; ARM_CALLS readinessSHA256 = full readiness SHA-256; no exception
 g_accounting     generateMesh method 0 and regex 0, decsg 2, geometryFromEdges 2, solver 0, physical solves 0
 g_independent    the supplementary independent dl verification (lp2b2v2d_e4cad_verify.py) passes with every check true
 g_protection     the R5B guard after E4CAD passes with the FULL 1762 digest and experiment_v2d_e4 = [E4CAD, E4CAD_driver]
The gate records the full SHA-256 of ARM.json, ARM_CALLS.json, the pinned verdict, the independent verification and the guard.
usage: python -I lp2b2v2d_e4cad_gate.py <execRepo> <E4CADarmDir> <E4CADdriverDir> <pinned.json> <verify.json> <guard.json> <reviewedHead> <out.json>"""
import hashlib, json, os, sys
R, AD, DD, PV, VJ, GJ, HEAD, OUT = sys.argv[1:9]
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None
J = lambda p: json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else {}
RDP = os.path.join(R, 'matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json'); RSHA = fsha(RDP); RD = J(RDP)
U1762 = '662f82bc48341735fff7b5d2d3807b50e2cdd5751cb70ae562401e5a363f9fc8'
A = J(os.path.join(AD, 'ARM.json')); K = J(os.path.join(DD, 'ARM_CALLS.json')); P = J(PV); V = J(VJ); G = J(GJ); NAMES = RD.get('e4', {}).get('e4cadBooleans', []); e = A.get('e4cad') or {}; c = {}
c['g_pinnedVerdict'] = P.get('verdict') == 'E4CAD_PASS' and P.get('readinessSHA256') == RSHA and P.get('failed') == [] and RSHA == '374517c07795ae5d95a622a40f5abb8b7f48eab3f2d62cea5f9664220c81208c'
c['g_14gates'] = len(NAMES) == 14 and sorted(e) == sorted(NAMES) and all(e.get(n) is True for n in NAMES) and A.get('stage') == 'CAD_ONLY_READY' and A.get('pass') is True
c['g_identity'] = A.get('arm') == 'E4CAD' and K.get('arm') == 'E4CAD' and K.get('head') == HEAD and K.get('readinessSHA256') == RSHA and K.get('exception') == ''
c['g_accounting'] = (K.get('generateMeshMethodCalls'), K.get('generateMeshRegexTotal'), K.get('decsg'), K.get('geometryFromEdges'), K.get('solverFunctions'), K.get('physicalSolves')) == (0, 0, 2, 2, 0, 0)
c['g_independent'] = V.get('pass') is True and V.get('failed') == [] and len(V.get('checks') or {}) == 8 and all(v is True for v in (V.get('checks') or {}).values())
c['g_protection'] = G.get('pass') is True and G.get('unionManifestSHA256') == U1762 and G.get('unionFiles') == 1762 and G.get('experimentV2dE4Folders') == ['E4CAD', 'E4CAD_driver']
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E4LaunchGate.r5b', 'checks': c, 'failed': [k for k, v in c.items() if not v], 'pass': all(c.values()),
       'e4Permitted': all(c.values()), 'reviewedHead': HEAD, 'readinessSHA256': RSHA,
       'hashes': {'E4CAD/ARM.json': fsha(os.path.join(AD, 'ARM.json')), 'E4CAD_driver/ARM_CALLS.json': fsha(os.path.join(DD, 'ARM_CALLS.json')), 'pinnedVerdict': fsha(PV),
                  'independentVerify': fsha(VJ), 'protectionGuard': fsha(GJ)}}
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print('E4_LAUNCH_GATE', 'PASS' if res['pass'] else 'FAIL', res['failed'])
