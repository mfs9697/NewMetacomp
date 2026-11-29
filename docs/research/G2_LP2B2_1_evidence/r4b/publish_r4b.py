"""Publish LP2-B2.1-WP2-R4B evidence into docs/research/G2_LP2B2_1_evidence/r4b/ (rule of publish.py: absolute local paths sanitized, UTF-16 logs
to UTF-8, MATLAB startup path warnings removed from logs). Each phase writes its OWN SANITIZATION_<phase>.json (never appends to an existing,
possibly pinned file). Binary files (.mat, .f64, .png, .pdf) are copied byte for byte only when listed explicitly with --binary.
Never overwrites. usage: python -I publish_r2.py <phase> <src> <rel> [<src> <rel> ...]   (rel prefixed with 'bin:' = byte copy)"""
import hashlib, json, os, sys
EX = r'<repo>'
WT = r'<worktree>'
SCR = r'<scratch>'
DST = os.path.join(WT, 'docs', 'research', 'G2_LP2B2_1_evidence', 'r4b')
PAT = [(SCR, '<scratch>'), (r'<temp>', '<temp>'), (EX, '<repo>'), (WT, '<worktree>'),
       (r'<backup>', '<backup>'), (r'<matlabroot>', '<matlabroot>'),
       (r'<matlabroot>', '<matlabroot>'), (r'<drive>', '<drive>'), (r'<home>', '<home>')]


def variants(p):
    v = {p, p.replace('\\', '/'), p.replace('\\', '\\\\'), p.lower(), p.replace('\\', '/').lower(), p.replace('\\', '\\\\').lower()}
    if p.startswith('C:'):
        v |= {'/c' + p[2:].replace('\\', '/'), 'c' + p[1:], ('c' + p[1:]).replace('\\', '\\\\')}
    return sorted(v, key=len, reverse=True)


def sanitize(t):
    n = {}
    for p, r in PAT:
        for v in variants(p):
            k = t.count(v)
            if k:
                t = t.replace(v, r); n[r] = n.get(r, 0) + k
    return t, n


sha = lambda b: hashlib.sha256(b).hexdigest(); ph = sys.argv[1]; a = sys.argv[2:]; rec = []
sp = os.path.join(DST, f'SANITIZATION_{ph}.json'); assert not os.path.exists(sp), sp
for i in range(0, len(a), 2):
    src, rel = a[i], a[i + 1]; b = open(src, 'rb').read()
    if rel.startswith('bin:'):
        rel = rel[4:]; ob = b; n = {}
    else:
        t = b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8-sig')
        t = t.replace('\r\n', '\n'); t, n = sanitize(t)
        if rel.endswith('.log'):
            t = '\n'.join(l for l in t.split('\n') if not l.startswith('[Warning: Name is nonexistent'))
        ob = t.encode('utf-8')
    out = os.path.join(DST, *rel.split('/')); os.makedirs(os.path.dirname(out), exist_ok=True); assert not os.path.exists(out), out
    open(out, 'wb').write(ob); rec.append({'file': rel, 'sourceSHA256': sha(b), 'publishedSHA256': sha(ob), 'replacements': n})
json.dump({'schema': 'NewMetacomp.G2.LP2B2_1.Sanitization.r4b', 'phase': ph, 'rule': 'as publish.py: absolute local paths replaced by <repo>, <worktree>, <temp>, <scratch>, <backup>, <home>, <drive>, <matlabroot>; UTF-16 logs converted to UTF-8; MATLAB startup path warnings removed from logs; RELEASE_ASSIGNMENT.md verbatim; bin: entries byte for byte',
           'files': rec}, open(sp, 'w', encoding='utf-8', newline='\n'), indent=1)
print('published', len(rec), 'files; replacements', sum(sum(r['replacements'].values()) for r in rec))
