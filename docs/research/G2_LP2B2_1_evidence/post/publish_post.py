"""Append the closure records (archive record, final protected check and its attempt 1, final archive recheck) to the published LP2-B2.1
evidence under post/ with the same sanitization rule as publish.py (whose PAT/sanitize are reused without publishing side effects)."""
import hashlib, json, os
here = os.path.dirname(os.path.abspath(__file__)); ns = {}
exec(open(os.path.join(here, 'publish.py'), encoding='utf-8').read().split('sha = lambda')[0], ns)
files = ['LP2B2_1_ARCHIVE_RECORD.json', 'LP2B2_PROTECTED_FINAL.json', 'LP2B2_PROTECTED_FINAL_attempt1_overlap_included_own_pins.json', 'LP2B2_ARCHIVES_FINAL.json']
L = []
for f in files + ['publish_post.py']:
    src = os.path.join(here, 'post', f) if f != 'publish_post.py' else os.path.join(here, f)
    b = open(src, 'rb').read(); t, n = ns['sanitize'](b.decode('utf-8').replace('\r\n', '\n')); ob = t.encode('utf-8')
    dst = os.path.join(ns['DST'], 'post', f); os.makedirs(os.path.dirname(dst), exist_ok=True); assert not os.path.exists(dst), dst
    open(dst, 'wb').write(ob); L.append({'file': f, 'sourceSHA256': hashlib.sha256(b).hexdigest(), 'publishedSHA256': hashlib.sha256(ob).hexdigest(), 'replacements': n})
json.dump({'schema': 'NewMetacomp.G2.LP2B2_1.Sanitization.v1', 'rule': 'as publish.py', 'files': L}, open(os.path.join(ns['DST'], 'post', 'SANITIZATION.json'), 'x', encoding='utf-8', newline='\n'), indent=1)
print('published', len(L))
