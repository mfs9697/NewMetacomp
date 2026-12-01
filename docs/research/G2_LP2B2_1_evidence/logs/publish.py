"""Publish the LP2-B2.1 evidence into the worktree (docs/research/G2_LP2B2_1_evidence/{wp0,wp1,logs,figures}) with absolute local paths
sanitized (rule of the accepted LP2-B1-S11 publisher). Each folder gets SANITIZATION.json. Binaries (.mat, .f64) only in the archive;
figures byte for byte (superseded v1 layouts only in the archive); GitHub API dumps reduced. Never overwrites.
usage: python -I publish.py"""
import hashlib, json, os
EX = r'<repo>'
WT = r'<worktree>'
SCR = r'<scratch>'
RD = os.path.join(SCR, 'lp2b2'); O = os.path.join(EX, 'outputs', 'g2_lp2b2_1_v1')
DST = os.path.join(WT, 'docs', 'research', 'G2_LP2B2_1_evidence')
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


sha = lambda b: hashlib.sha256(b).hexdigest(); J = os.path.join; rec = {}
plan = []
for f in ('LP2B2_ARCHIVES_WP0.json', 'LP2B2_PROTECTED_WP0.json', 'LP2B2_PROTECTED_WP0_attempt1_GO_scan_too_broad.json', 'LP2B2_S12_CANDIDATES_INDEPENDENT.json',
          'make_supplement_record.py', 's_wp0_freeze.m', 's_wp0_freeze.log'):
    plan.append((J(RD, 'wp0', f), 'wp0/' + f))
plan.append((J(O, 'wp0_freeze_v1', 'S12_CANDIDATES.json'), 'wp0/S12_CANDIDATES.json'))
plan.append((J(O, 'wp0_freeze_v1', 'raw', 'RAW_INDEX.json'), 'wp0/S12_CANDIDATES_RAW_INDEX.json'))
plan.append((J(O, 'wp1_design_v1', 'DESIGN_RECORDS.json'), 'wp1/DESIGN_RECORDS.json'))
plan.append((J(O, 'wp1_design_independent_v1', 'LP2B2_DESIGN_INDEPENDENT.json'), 'wp1/LP2B2_DESIGN_INDEPENDENT.json'))
plan.append((J(RD, 'wp1', 'LP2B2_DESIGN_INDEPENDENT_draft.json'), 'wp1/LP2B2_DESIGN_INDEPENDENT_draft_uncommitted_script.json'))
plan.append((J(O, 'wp1_tests_v2', 'LP2B2_TESTS.json'), 'wp1/LP2B2_TESTS_v2_16of18_harness_defects.json'))
plan.append((J(O, 'wp1_tests_v3', 'LP2B2_TESTS.json'), 'wp1/LP2B2_TESTS_v3.json'))
for f in sorted(os.listdir(J(RD, 'wp1'))):
    if f.endswith(('.m', '.log', '.py')):
        plan.append((J(RD, 'wp1', f), 'logs/' + f))
for f in sorted(os.listdir(J(RD, 'logs'))):
    plan.append((J(RD, 'logs', f), 'logs/' + f))
for f in ('s_figures.m', 's_figures.log', 'publish.py'):
    p = J(RD, 'figures', f) if f != 'publish.py' else J(RD, f)
    plan.append((p, 'logs/' + f))


def put(rel, ob, srcb, n):
    out = os.path.join(DST, *rel.split('/')); os.makedirs(os.path.dirname(out), exist_ok=True); assert not os.path.exists(out), out
    open(out, 'wb').write(ob)
    rec.setdefault(os.path.dirname(rel), []).append({'file': os.path.basename(rel), 'sourceSHA256': sha(srcb), 'publishedSHA256': sha(ob), 'replacements': n})


for src, rel in plan:
    b = open(src, 'rb').read()
    t = b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8-sig')
    t = t.replace('\r\n', '\n'); t, n = sanitize(t)
    if rel.endswith('.log'):
        t = '\n'.join(l for l in t.split('\n') if not l.startswith('[Warning: Name is nonexistent'))
    put(rel, t.encode('utf-8'), b, n)
for fn, kind in (('ISSUE_85.json', 'issue'),):   # the reduced review record is already committed (WP0)
    b = open(J(RD, 'wp0', fn), 'rb').read(); c = json.loads(b.decode('utf-8'))
    red = {'kind': kind, 'html_url': c['html_url'], 'author': c['user']['login'], 'time': c.get('submitted_at') or c.get('created_at'), 'bodySHA256': sha(c['body'].encode('utf-8'))}
    if kind == 'review':
        red['state'] = c['state']; red['commit_id'] = c['commit_id']
    put('wp0/' + fn.replace('.json', '.reduced.json'), (json.dumps(red, indent=1) + '\n').encode('utf-8'), b, {})
for f in sorted(os.listdir(J(RD, 'figures'))):
    if f.endswith(('.png', '.pdf')):
        b = open(J(RD, 'figures', f), 'rb').read(); put('figures/' + f, b, b, {})
for fold, L in rec.items():
    p = os.path.join(DST, *fold.split('/'), 'SANITIZATION.json')
    if os.path.exists(p):
        S = json.load(open(p, encoding='utf-8')); S['files'] += L
    else:
        S = {'schema': 'NewMetacomp.G2.LP2B2_1.Sanitization.v1', 'rule': 'absolute local paths replaced by <repo>, <worktree>, <temp>, <scratch>, <backup>, <home>, <drive>, <matlabroot>; UTF-16 logs converted to UTF-8; MATLAB startup path warnings removed from logs; binaries (.mat, .f64) only in the archive; figures byte for byte (superseded v1 layouts only in the archive)', 'files': L}
    json.dump(S, open(p, 'w', encoding='utf-8', newline='\n'), indent=1)
print('published', sum(len(v) for v in rec.values()), 'files into', len(rec), 'folders')
