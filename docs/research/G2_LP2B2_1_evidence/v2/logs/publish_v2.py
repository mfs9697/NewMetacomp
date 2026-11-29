"""Publish the LP2-B2.1-A1 (v2) evidence into docs/research/G2_LP2B2_1_evidence/v2/ with the sanitization rule of publish.py (PAT/sanitize
reused without side effects). Never overwrites. usage: python -I publish_v2.py"""
import hashlib, json, os
here = os.path.dirname(os.path.abspath(__file__)); ns = {}
exec(open(os.path.join(here, 'publish.py'), encoding='utf-8').read().split('sha = lambda')[0], ns)
O = os.path.join(ns['EX'], 'outputs', 'g2_lp2b2_1_v2'); V = os.path.join(here, 'v2'); DST = os.path.join(ns['DST'], 'v2'); J = os.path.join
plan = [(J(O, 'controls_v2', 'LP2B2V2_TESTS.json'), 'controls/LP2B2V2_TESTS.json'), (J(O, 'analysis_v2', 'V2_ANALYSIS.json'), 'analysis/V2_ANALYSIS.json'),
        (J(O, 'independent_v1', 'LP2B2V2_INDEPENDENT.json'), 'analysis/LP2B2V2_INDEPENDENT.json')]
for f in sorted(os.listdir(V)):
    if f.endswith(('.m', '.log')):
        plan.append((J(V, f), 'logs/' + f))
for f in sorted(os.listdir(J(V, 'logs'))):
    plan.append((J(V, 'logs', f), 'logs/' + f))
for f in sorted(os.listdir(J(V, 'post'))):
    plan.append((J(V, 'post', f), 'post/' + f))
plan.append((J(here, 'publish_v2.py'), 'logs/publish_v2.py'))
rec = {}
for src, rel in plan:
    b = open(src, 'rb').read(); t = b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8-sig')
    t, n = ns['sanitize'](t.replace('\r\n', '\n'))
    if rel.endswith('.log'):
        t = '\n'.join(l for l in t.split('\n') if not l.startswith('[Warning: Name is nonexistent'))
    ob = t.encode('utf-8'); out = J(DST, *rel.split('/')); os.makedirs(os.path.dirname(out), exist_ok=True); assert not os.path.exists(out), out
    open(out, 'wb').write(ob)
    rec.setdefault(os.path.dirname(rel), []).append({'file': os.path.basename(rel), 'sourceSHA256': hashlib.sha256(b).hexdigest(), 'publishedSHA256': hashlib.sha256(ob).hexdigest(), 'replacements': n})
for fold, L in rec.items():
    p = J(DST, *fold.split('/'), 'SANITIZATION.json')
    S = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'schema': 'NewMetacomp.G2.LP2B2_1.Sanitization.v2', 'rule': 'as publish.py', 'files': []}
    S['files'] += L; json.dump(S, open(p, 'w', encoding='utf-8', newline='\n'), indent=1)
print('published', sum(len(v) for v in rec.values()), 'files into', len(rec), 'folders')
