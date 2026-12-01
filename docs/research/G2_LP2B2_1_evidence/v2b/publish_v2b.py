"""Publish the LP2-B2.1-WP2-R1 recovery evidence into docs/research/G2_LP2B2_1_evidence/v2b/ (rule of publish.py: absolute local paths
sanitized, UTF-16 logs to UTF-8, MATLAB startup path warnings removed from logs; SANITIZATION.json pins source and published SHA-256).
Phase 'pre' = assignment, controls, replay, drivers, logs, pre-checks. Phase 'final' = files given on the command line (final checks).
Never overwrites. usage: python -I publish_v2b.py pre | final <src> <rel> [<src> <rel> ...]"""
import hashlib, json, os, sys
EX = r'<repo>'
WT = r'<worktree>'
SCR = r'<scratch>'
SD = os.path.join(SCR, 'lp2b2', 'v2b'); O = os.path.join(EX, 'outputs', 'g2_lp2b2_1_v2', 'recovery_v2b')
DST = os.path.join(WT, 'docs', 'research', 'G2_LP2B2_1_evidence', 'v2b')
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


sha = lambda b: hashlib.sha256(b).hexdigest(); J = os.path.join; rec = []
plan = []
if sys.argv[1] == 'pre':
    raw = open(J(SD, 'RECOVERY_ASSIGNMENT_raw.txt'), encoding='utf-8').read()
    a, b = raw.index('<pasted_content'), raw.index('</pasted_content')
    body = raw[raw.index('>', a) + 1:b].strip('\n') + '\n'
    plan.append(('TEXT', body, 'RECOVERY_ASSIGNMENT.md'))
    for m, d in (('C1_missingPath', 'C1_missingPath'), ('C2_corrected', 'C2_corrected'), ('C3_competing', 'C3_competing'), ('C4_block', 'C4_block_run2')):
        plan.append((J(O, d, m + '.json'), f'controls/{d}/{m}.json'))
    for r in ('READINESS_REPLAY.json', 'analysis/V2_ANALYSIS.json', 'controls/LP2B2V2_TESTS.json'):
        plan.append((J(O, 'readiness_replay', *r.split('/')), 'readiness_replay/' + r))
    for f in sorted(os.listdir(SD)):
        if f.endswith(('.m', '.log')) or f in ('V2B_PROTECTED_PRE.json', 'V2B_ARCHIVES_PRE.json'):
            plan.append((J(SD, f), f))
    for f in sorted(os.listdir(J(SD, 'logs'))):
        plan.append((J(SD, 'logs', f), 'logs/' + f))
    plan.append((J(SCR, 'lp2b2', 'publish_v2b.py'), 'publish_v2b.py'))
else:
    a = sys.argv[2:]; plan += [(a[i], a[i + 1]) for i in range(0, len(a), 2)]
for it in plan:
    if it[0] == 'TEXT':
        _, t, rel = it; b = t.encode('utf-8')
    else:
        src, rel = it; b = open(src, 'rb').read()
        t = b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8-sig')
    t = t.replace('\r\n', '\n'); t, n = sanitize(t)
    if rel.endswith('.log'):
        t = '\n'.join(l for l in t.split('\n') if not l.startswith('[Warning: Name is nonexistent'))
    ob = t.encode('utf-8'); out = os.path.join(DST, *rel.split('/')); os.makedirs(os.path.dirname(out), exist_ok=True)
    assert not os.path.exists(out), out
    open(out, 'wb').write(ob); rec.append({'file': rel, 'sourceSHA256': sha(b), 'publishedSHA256': sha(ob), 'replacements': n})
p = J(DST, 'SANITIZATION.json')
if os.path.exists(p):
    S = json.load(open(p, encoding='utf-8')); S['files'] += rec
else:
    S = {'schema': 'NewMetacomp.G2.LP2B2_1.Sanitization.v2b', 'rule': 'as publish.py: absolute local paths replaced by <repo>, <worktree>, <temp>, <scratch>, <backup>, <home>, <drive>, <matlabroot>; UTF-16 logs converted to UTF-8; MATLAB startup path warnings removed from logs; RECOVERY_ASSIGNMENT.md = the pasted assignment text verbatim', 'files': rec}
json.dump(S, open(p, 'w', encoding='utf-8', newline='\n'), indent=1)
print('published', len(rec), 'files; replacements', sum(sum(r['replacements'].values()) for r in rec))
