"""LP2-B2.1-WP2-R4B: save the release verbatim and instantiate the E3 driver from the PINNED template (E3 readiness e3.driverTemplate) by
substituting __HEAD__ and __RSHA__ only. Never overwrites. usage: python -I make_driver_e3.py <execRepo> <transcriptJsonl>"""
import hashlib, json, os, sys
R, T = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__))
rp = os.path.join(R, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_E3_READINESS.json'); RSHA = hashlib.sha256(open(rp, 'rb').read()).hexdigest(); RD = json.load(open(rp, encoding='utf-8'))
assert RSHA == '1323d2deac76c9c64f4e0732141cf5ddc95a5b341ca64d5d32d56c2f221ec62a'
tp = os.path.join(R, *RD['e3']['driverTemplate']['path'].split('/')); tb = open(tp, 'rb').read(); assert hashlib.sha256(tb).hexdigest() == RD['e3']['driverTemplate']['sha256']
HEAD = '0983794d5fd53853221229e401a7c5a1d61788c8'; d = tb.decode('utf-8')
for a, b in (('__HEAD__', HEAD), ('__RSHA__', RSHA)):
    assert d.count(a) >= 1, a; d = d.replace(a, b)
assert '__HEAD__' not in d and '__RSHA__' not in d and "arm='E3'" in d
p = os.path.join(HERE, 's_E3.m'); assert not os.path.exists(p); open(p, 'w', encoding='utf-8', newline='\n').write(d)
hits = []
for l in open(T, encoding='utf-8'):
    try:
        o = json.loads(l)
    except Exception:
        continue
    if o.get('type') != 'user':
        continue
    c = o.get('message', {}).get('content'); txt = c if isinstance(c, str) else ''.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text') if isinstance(c, list) else ''
    if 'LP2-B2.1-WP2-R4B' in txt and 'E3 Global Gradation Qualification' in txt and 'continued from a previous' not in txt:
        hits.append(txt)
t = hits[-1]; a = t.index('<pasted_content'); b = t.index('</pasted_content')
open(os.path.join(HERE, 'RELEASE_ASSIGNMENT.md'), 'w', encoding='utf-8', newline='\n').write(t[t.index('>', a) + 1:b].strip('\n') + '\n')
json.dump({'template': RD['e3']['driverTemplate'], 'head': HEAD, 'readiness': RSHA, 'driver': hashlib.sha256(d.encode()).hexdigest()}, open(os.path.join(HERE, 'DRIVER.json'), 'x', encoding='utf-8', newline='\n'), indent=1)
print('driver', hashlib.sha256(d.encode()).hexdigest(), 'release saved', len(hits))
