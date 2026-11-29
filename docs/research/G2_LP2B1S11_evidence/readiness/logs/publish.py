"""Copy LP2-B1-S11 evidence files into the worktree (docs/research/G2_LP2B1S11_evidence/<dest>/) with absolute local paths
sanitized (same rule as the accepted LP2-B1-S10 publisher). Appends to <dest>/SANITIZATION.json (source SHA-256, published SHA-256,
replacements). UTF-16 logs -> UTF-8; MATLAB startup path warnings removed from logs; only text files (.json .m .py .log .txt .md).
usage: python -I publish.py <dest> <file> [<file> ...]   (dest relative to the evidence root; existing outputs are never overwritten)"""
import hashlib, json, os, sys
EX = r'<repo>'
WT = r'<worktree>'
SCR = r'<scratch>'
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


sha = lambda b: hashlib.sha256(b).hexdigest()
dest = sys.argv[1]; files = sys.argv[2:]
D = os.path.join(WT, 'docs', 'research', 'G2_LP2B1S11_evidence', *dest.split('/')); os.makedirs(D, exist_ok=True)
sp = os.path.join(D, 'SANITIZATION.json')
rec = json.load(open(sp, encoding='utf-8')) if os.path.isfile(sp) else {'schema': 'NewMetacomp.G2.LP2B1S11.Sanitization.v1',
      'rule': 'absolute local paths replaced by <repo>, <worktree>, <temp>, <scratch>, <backup>, <home>, <drive>, <matlabroot>; UTF-16 logs converted to UTF-8; '
              'MATLAB startup path warnings removed from logs; binaries only in the archive', 'files': []}
for src in files:
    assert src.endswith(('.json', '.m', '.py', '.log', '.txt', '.md')), src
    b = open(src, 'rb').read()
    t = b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8')
    t = t.replace('\r\n', '\n'); t, n = sanitize(t)
    if src.endswith('.log'):
        t = '\n'.join(l for l in t.split('\n') if not l.startswith('[Warning: Name is nonexistent'))
    out = os.path.join(D, os.path.basename(src)); assert not os.path.exists(out), out
    ob = t.encode('utf-8'); open(out, 'wb').write(ob)
    rec['files'].append({'file': os.path.basename(src), 'sourceSHA256': sha(b), 'publishedSHA256': sha(ob), 'replacements': n})
    print(dest, os.path.basename(src), n)
open(sp, 'w', encoding='utf-8', newline='\n').write(json.dumps(rec, indent=1) + '\n')
