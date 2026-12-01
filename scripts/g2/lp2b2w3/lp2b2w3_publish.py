"""LP2-B2.1-WP2-R6 / WP3-PREP: copy evidence files into docs/research/G2_LP2B2_1_evidence/<dst> with the inherited publication rule: absolute
local paths replaced by <repo>, <worktree>, <scratch>, <backup>, <matlabroot>, <home> (raw, JSON-escaped and forward-slash forms); UTF-16 logs
converted to UTF-8; MATLAB start-up path warnings removed from logs; binary files byte for byte. Writes / extends a SANITIZATION json per call.
usage: python -I lp2b2w3_publish.py <worktree> <sanitization.json> <src>=<dst> [<src>=<dst> ...]"""
import hashlib, json, os, re, sys
WT, SJ = sys.argv[1:3]; PAIRS = [a.split('=', 1) for a in sys.argv[3:]]
H = os.path.expanduser('~'); TMP = os.path.join(os.environ.get('TEMP', ''), 'claude')
RULES = [(os.path.join(H, 'Documents', 'GitHub', 'NewMetacomp_a0_exec'), '<repo>'), (os.path.join(H, 'Documents', 'GitHub', 'NewMetacomp_wt_b2_1'), '<worktree>'),
         (os.path.join(TMP, '61f3ac85b1644fe0', '75739d96-b960-4e42-b123-4027d342405f', 'scratchpad'), '<scratch>'), (TMP, '<temp>'), (os.path.join(H, 'Documents', 'NewMetacomp_LP1_archive_backup'), '<backup>'), (r'C:\Program Files\Polyspace\R2023a', '<matlabroot>'), (H, '<home>')]
def forms(p):
    f = {p, p.replace('\\', '\\\\'), p.replace('\\', '/')}
    if len(p) > 2 and p[1] == ':':
        f.add('/' + p[0].lower() + p[2:].replace('\\', '/'))
    return sorted(f, key=len, reverse=True)
rec = json.load(open(SJ, encoding='utf-8')) if os.path.isfile(SJ) else {'schema': 'NewMetacomp.G2.LP2B2_1.Sanitization.w3', 'rule': __doc__.split('\n')[0], 'files': []}
for src, dst in PAIRS:
    out = os.path.join(WT, 'docs', 'research', 'G2_LP2B2_1_evidence', *dst.split('/')); os.makedirs(os.path.dirname(out), exist_ok=True)
    raw = open(src, 'rb').read(); rep = {}
    if src.lower().endswith(('.json', '.log', '.m', '.txt', '.md', '.csv')):
        enc = 'utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8'; t = raw.decode(enc)
        if src.lower().endswith('.log'):
            t = re.sub(r'\[\x08?Warning: Name is nonexistent or not a directory:[^\]]*\]\x08?[ \t]*\r?\n?', '', t)
        for p, tag in RULES:
            for f in forms(p):
                n = t.count(f)
                if n:
                    t = t.replace(f, tag); rep[f'{tag}'] = rep.get(tag, 0) + n
        data = t.encode('utf-8')
    else:
        data = raw
    assert not os.path.exists(out), out
    open(out, 'wb').write(data)
    rec['files'].append({'file': dst, 'sourceSHA256': hashlib.sha256(raw).hexdigest(), 'publishedSHA256': hashlib.sha256(data).hexdigest(), 'replacements': rep})
    print('PUBLISHED', dst, rep)
json.dump(rec, open(SJ, 'w', encoding='utf-8', newline='\n'), indent=1)
