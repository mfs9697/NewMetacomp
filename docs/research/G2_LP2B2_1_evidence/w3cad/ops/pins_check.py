"""WP3-CAD operational helper: re-hash every pin of the frozen execution manifest, the release, the authorization text and the wrapper
template; check the execution clone head and cleanliness. usage: python -I pins_check.py <execRepo> <out.json>"""
import hashlib, json, os, subprocess, sys
R, OUT = sys.argv[1:3]; P = lambda r: os.path.join(R, *r.split('/'))
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None
M = json.load(open(P('outputs/g2_lp2b2_1_w3/campaign/release/W3A_CAD_MANIFEST.json'), encoding='utf-8'))
items = dict(M['pins']); items[M['release']['path']] = M['release']['sha256']; items[M['authorizationText']['path']] = M['authorizationText']['sha256']
items[M['wrapperTemplate']['path']] = M['wrapperTemplate']['sha256']; items[M['driverTemplate']['path']] = M['driverTemplate']['sha256']
bad = sorted(k for k, v in items.items() if fsha(P(k)) != v)
h = subprocess.run(['git', '-C', R, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
st = subprocess.run(['git', '-C', R, 'status', '--porcelain', '--untracked-files=all'], capture_output=True, text=True).stdout.strip()
res = {'schema': 'W3ACadPinsCheck.v1', 'pins': len(items), 'changed': bad, 'head': h, 'headIsReviewed': h == M['executionHead'], 'clean': st == '',
       'manifestSHA256': fsha(P('outputs/g2_lp2b2_1_w3/campaign/release/W3A_CAD_MANIFEST.json')), 'pass': not bad and h == M['executionHead'] and st == ''}
assert not os.path.exists(OUT); os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1)
print('PINS', len(items), 'changed', bad, 'head ok', res['headIsReviewed'], 'clean', res['clean'], 'PASS' if res['pass'] else 'FAIL')
