"""LP2-B2.1 WP0: record of the immutable supplementary S11 closure archive (read-only on the clone; writes one folder).
The supplement contains the documents that postdate the original campaign archive 69ea84ca... (final Ukrainian memo, post-campaign
and final protected-record adjudications, the final archive recheck, the campaign archive record and the evidence indices), as
committed at the accepted head 94b0f55, plus this record and a reduced record of the scientific acceptance review.
The original campaign ZIP is never rewritten; its SHA-256, size and member count are re-verified on both devices here.
usage: python -I make_supplement_record.py <execRepo> <localBackupDir> <offDeviceDir> <reviewJson> <outDir>"""
import hashlib, json, os, subprocess, sys, zipfile
R, BK, OFF, RV, OUT = sys.argv[1:6]
HEAD = '94b0f554c88bc7a61e1dc828dadbf0b5efb84c80'
ORIG = ('NewMetacomp_G2_LP2B1S11_Campaign_20261129.zip', '69ea84ca4f0a0ad739938be885afce939aa172f987ec22d7034f0eee6569b07f', 11809484, 167)
FILES = ['docs/research/G2_LP2B1S11_DEMONSTRATION_MEMO_UA.md', 'docs/research/G2_LP2B1S11_evidence/README.md',
         'docs/research/G2_LP2B1S11_evidence/campaign/README.md'] + ['docs/research/G2_LP2B1S11_evidence/campaign/post/' + f for f in (
    'LP2B1S11_PROTECTED_POSTCAMPAIGN.json', 'LP2B1S11_PROTECTED_POSTCAMPAIGN_ADJUDICATION.json',
    'LP2B1S11_PROTECTED_POSTCAMPAIGN_ADJUDICATION_attempt1_s11PinsNew_is_list.json', 'LP2B1S11_PROTECTED_FINAL_bfcf31f.json',
    'LP2B1S11_PROTECTED_FINAL_ADJUDICATION_bfcf31f.json', 'LP2B1S11_ARCHIVES_POSTCAMPAIGN.json', 'LP2B1S11_CAMPAIGN_ARCHIVE_RECORD.json',
    'SANITIZATION.json')] + ['docs/research/G2_LP2B1S11_evidence/campaign/logs/' + f for f in ('adjudicate_postcampaign.py', 'publish_append.py')]


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


git = lambda *a: subprocess.run(['git', '-C', R] + list(a), capture_output=True, text=True).stdout.strip()
head = git('rev-parse', 'HEAD'); clean = git('status', '--porcelain', '--untracked-files=all') == ''
blob = {}
for f in FILES:
    committed = subprocess.run(['git', '-C', R, 'show', f'{HEAD}:{f}'], capture_output=True).stdout
    blob[f] = {'sha256': fsha(os.path.join(R, *f.split('/'))), 'committedAtAcceptedHeadSHA256': hashlib.sha256(committed).hexdigest()}
same = all(v['sha256'] == v['committedAtAcceptedHeadSHA256'] for v in blob.values())
orig = {}
for tag, d in (('local', BK), ('offDevice', OFF)):
    z = os.path.join(d, ORIG[0]); e = {'present': os.path.isfile(z)}
    if e['present']:
        e['sha256'] = fsha(z); e['bytes'] = os.path.getsize(z)
        with zipfile.ZipFile(z) as Z:
            e['members'] = len([i for i in Z.infolist() if not i.is_dir()])
        e['pass'] = e['sha256'] == ORIG[1] and e['bytes'] == ORIG[2] and e['members'] == ORIG[3]
    else:
        e['pass'] = False
    orig[tag] = e
ar = json.load(open(os.path.join(R, 'docs/research/G2_LP2B1S11_evidence/campaign/post/LP2B1S11_CAMPAIGN_ARCHIVE_RECORD.json'), encoding='utf-8'))
inOrig = sorted(f for f in FILES if ('logs/' + f.split('/')[-1]) in ar['memberSHA256'])
rv = json.load(open(RV, encoding='utf-8'))
red = {'kind': 'review', 'html_url': rv['html_url'], 'author': rv['user']['login'], 'state': rv['state'], 'commit_id': rv['commit_id'],
       'time': rv['submitted_at'], 'bodySHA256': hashlib.sha256(rv['body'].encode('utf-8')).hexdigest(),
       'decisionLine': rv['body'].split('\n')[2][:200]}
rec = {'schema': 'NewMetacomp.G2.LP2B1S11.ClosureSupplementRecord.v1', 'acceptedHead': HEAD, 'cloneHead': head, 'cloneClean': clean,
       'scientificAcceptance': 'https://github.com/mfs9697/NewMetacomp/pull/84#pullrequestreview-6101782170', 'review': red,
       'originalCampaignArchive': {'name': ORIG[0], 'sha256': ORIG[1], 'bytes': ORIG[2], 'members': ORIG[3], 'copies': orig,
                                   'relation': 'the original ZIP is NOT rewritten; this supplement adds only documents that postdate it'},
       'files': blob, 'filesEqualAcceptedHead': same,
       'filesAlsoInOriginalArchiveByName': inOrig,
       'note': 'the original archive predates the final memo, the protected-record adjudications and the final archive recheck (PR #84 disclosure)'}
rec['pass'] = head == HEAD and clean and same and all(v['pass'] for v in orig.values()) and rv['commit_id'] == HEAD
os.makedirs(OUT, exist_ok=False)
json.dump(rec, open(os.path.join(OUT, 'S11_CLOSURE_SUPPLEMENT_RECORD.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
json.dump(red, open(os.path.join(OUT, 'REVIEW_6101782170.reduced.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print('supplement record', 'PASS' if rec['pass'] else 'FAIL', 'head', head == HEAD, 'clean', clean, 'files', len(FILES), 'equal', same,
      'orig', {k: v['pass'] for k, v in orig.items()}, 'alsoInOriginal', inOrig)
print(','.join(FILES))
