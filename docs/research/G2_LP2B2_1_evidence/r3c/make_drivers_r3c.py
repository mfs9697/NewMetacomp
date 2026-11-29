"""LP2-B2.1-WP2-R3C: save the release verbatim and instantiate the three arm drivers from the PINNED template (readiness
experiment.driverTemplate) by substituting __HEAD__, __RSHA__, __ARM__ only. Never overwrites.
usage: python -I make_drivers_r3c.py <execRepo>"""
import hashlib, json, os, sys
R = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
rp = os.path.join(R, 'matlab', 'g2', 'lp2b2v2c', 'G2_LP2B2_1_V2C_EXPERIMENT_READINESS.json'); RSHA = hashlib.sha256(open(rp, 'rb').read()).hexdigest(); RD = json.load(open(rp, encoding='utf-8'))
assert RSHA == '66c6bca01e56ed7aff65c843877bb497faf0b3f131d86d4d7b36a2d8546ecde5'
tp = os.path.join(R, *RD['experiment']['driverTemplate']['path'].split('/')); tb = open(tp, 'rb').read(); assert hashlib.sha256(tb).hexdigest() == RD['experiment']['driverTemplate']['sha256']
HEAD = 'e3569259efc0a8836b94a1ff61e1ced41b360ba8'; t = tb.decode('utf-8'); out = {}
for arm in ('E0', 'E1', 'E2'):
    d = t
    for a, b in (('__HEAD__', HEAD), ('__RSHA__', RSHA), ('__ARM__', arm)):
        assert d.count(a) >= 1, a; d = d.replace(a, b)
    assert '__HEAD__' not in d and '__RSHA__' not in d and '__ARM__' not in d
    p = os.path.join(HERE, f's_{arm}.m'); assert not os.path.exists(p), p
    open(p, 'w', encoding='utf-8', newline='\n').write(d); out[arm] = hashlib.sha256(d.encode()).hexdigest()
json.dump({'template': RD['experiment']['driverTemplate'], 'head': HEAD, 'readiness': RSHA, 'drivers': out}, open(os.path.join(HERE, 'DRIVERS.json'), 'x', encoding='utf-8', newline='\n'), indent=1)
print(json.dumps(out, indent=1))
