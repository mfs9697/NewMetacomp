"""LP2-B2.1-WP2-R5B: save the release verbatim and instantiate the E4CAD and E4 drivers from the PINNED template (E4 readiness
e4.driverTemplate) by substituting __HEAD__, __RSHA__ and __ARM__ only. Never overwrites. usage: python -I make_drivers_e4.py <execRepo> <transcriptJsonl>"""
import hashlib, json, os, sys
R, T = sys.argv[1:3]; HERE = os.path.dirname(os.path.abspath(__file__))
rp = os.path.join(R, 'matlab', 'g2', 'lp2b2v2d', 'G2_LP2B2_1_V2D_E4_READINESS.json'); RSHA = hashlib.sha256(open(rp, 'rb').read()).hexdigest(); RD = json.load(open(rp, encoding='utf-8'))
assert RSHA == '374517c07795ae5d95a622a40f5abb8b7f48eab3f2d62cea5f9664220c81208c'
tp = os.path.join(R, *RD['e4']['driverTemplate']['path'].split('/')); tb = open(tp, 'rb').read(); assert hashlib.sha256(tb).hexdigest() == RD['e4']['driverTemplate']['sha256']
HEAD = 'c87ee3dbeb8869aa3c6849c92658f051a82e7a45'; rec = {'template': RD['e4']['driverTemplate'], 'head': HEAD, 'readiness': RSHA, 'drivers': {}}
for arm in ('E4CAD', 'E4'):
    d = tb.decode('utf-8')
    for a, b in (('__HEAD__', HEAD), ('__RSHA__', RSHA), ('__ARM__', arm)):
        assert d.count(a) >= 1, a; d = d.replace(a, b)
    assert '__' + 'HEAD__' not in d and '__' + 'RSHA__' not in d and '__' + 'ARM__' not in d and f"arm='{arm}'" in d
    p = os.path.join(HERE, f's_{arm}.m'); assert not os.path.exists(p); open(p, 'w', encoding='utf-8', newline='\n').write(d)
    rec['drivers'][arm] = hashlib.sha256(d.encode()).hexdigest()
hits = []
for l in open(T, encoding='utf-8'):
    try:
        o = json.loads(l)
    except Exception:
        continue
    if o.get('type') != 'user':
        continue
    c = o.get('message', {}).get('content'); txt = c if isinstance(c, str) else ''.join(x.get('text', '') for x in c if isinstance(x, dict) and x.get('type') == 'text') if isinstance(c, list) else ''
    if 'LP2-B2.1-WP2-R5B' in txt and 'Complete Boundary-Contract Qualification' in txt and 'continued from a previous' not in txt:
        hits.append(txt)
t = hits[-1]; a = t.index('<pasted_content'); b = t.index('</pasted_content')
open(os.path.join(HERE, 'RELEASE_ASSIGNMENT.md'), 'w', encoding='utf-8', newline='\n').write(t[t.index('>', a) + 1:b].strip('\n') + '\n')
json.dump(rec, open(os.path.join(HERE, 'DRIVER.json'), 'x', encoding='utf-8', newline='\n'), indent=1)
print('drivers', rec['drivers'], 'release saved', len(hits))
