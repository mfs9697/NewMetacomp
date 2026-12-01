"""LP2-B2.1-WP3 amendment W3A (review 6128611424): shared, fail-closed helpers of the hash-bound release chain. No MATLAB, no CAD, no mesh.
 - fsha / rel / sha_ok: hashing with explicit 64-hex validation (a missing file or a missing hash NEVER compares equal: None != None here)
 - release_check: the W3A release record (separate CAD-only and MESH-only records) bound to the readiness amendment SHA, the input-contract
   SHA, the reviewed head (= actual execution head), the exact authorized case order, the budget (consumedBefore 5 / cap 9), the explicit
   independent review (URL + reviewed commit) and the investigator authorization (URL + SHA-256 of its verbatim text file), and the full
   pre-campaign protection digest
 - verdict_inputs_ok: re-hash every input a verdict / acceptance record declares (inputsSHA256) against the files on disk
Layout of the campaign root: <root>/<cad|mesh>/<case> (arm), <root>/<cad|mesh>/<case>_driver (attempt started), <root>/verdicts/*.json,
<root>/gates/<KIND>_<case>.json. All record paths are repo-relative with '/'."""
import hashlib, json, os, re, subprocess
HEX64 = re.compile(r'^[0-9a-f]{64}$'); HEX40 = re.compile(r'^[0-9a-f]{40}$')
REVIEW = 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-'; AUTH = 'https://github.com/mfs9697/NewMetacomp/'
ORDER = ['H', 'stiff13', 'soft2', 'soft1']; RELEASE_SCHEMA = 'NewMetacomp.G2.LP2B2_1.W3ARelease.v1'


def fsha(p):
    if not p or not os.path.isfile(p):
        return None
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def is64(x):
    return isinstance(x, str) and bool(HEX64.match(x))


def sha_ok(path, want):
    """True only if the file exists, the wanted value is a 64-hex string and they agree."""
    got = fsha(path); return got is not None and is64(want) and got == want


def J(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except Exception:
        return None


def rel(repo, p):
    return os.path.relpath(os.path.abspath(p), os.path.abspath(repo)).replace('\\', '/')


def ab(repo, r):
    return os.path.join(repo, *r.split('/'))


def head(repo):
    h = subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    st = subprocess.run(['git', '-C', repo, 'status', '--porcelain', '--untracked-files=all'], capture_output=True, text=True).stdout.strip()
    return h, st == ''


def release_check(repo, RD, rsha, relrec, relsha, kind):
    """returns (ok, checks). RD = readiness amendment dict; rsha its SHA; relrec the release dict; relsha its SHA."""
    r = relrec or {}; mb = r.get('meshBudget') or {}; ir = r.get('independentReview') or {}; ia = r.get('investigatorAuthorization') or {}; pr = r.get('protection') or {}
    h, clean = head(repo)
    c = {'schema': r.get('schema') == RELEASE_SCHEMA, 'released': r.get('released') is True, 'releaseSHA': is64(relsha),
         'kind': r.get('kind') == kind and kind in ('CAD', 'MESH'),
         'readiness': is64(rsha) and r.get('readinessSHA256') == rsha and (RD or {}).get('status') == 'W3A_PREPARED_NOT_RELEASED',
         'contract': is64(r.get('contractSHA256')) and r.get('contractSHA256') == ((RD or {}).get('contract') or {}).get('sha256') and sha_ok(ab(repo, ((RD or {}).get('contract') or {}).get('path', '')), r.get('contractSHA256')),
         'reviewedHead': isinstance(r.get('reviewedHead'), str) and bool(HEX40.match(r['reviewedHead'])) and r['reviewedHead'] == h and clean,
         'order': r.get('authorizedOrder') == ORDER == ((RD or {}).get('campaign') or {}).get('order'),
         'budget': mb.get('consumedBefore') == 5 and mb.get('cap') == 9,
         'review': str(ir.get('url', '')).startswith(REVIEW) and ir.get('reviewedCommit') == r.get('reviewedHead'),
         'authorization': str(ia.get('url', '')).startswith(AUTH) and is64(ia.get('textSHA256')) and sha_ok(ab(repo, ia.get('textPath', '')), ia.get('textSHA256')),
         'protectionDigest': is64(pr.get('unionManifestSHA256')) and isinstance(pr.get('unionFiles'), int)}
    if kind == 'MESH':
        c['cadAcceptancePinned'] = is64(r.get('cadAcceptanceSHA256')) and is64(r.get('cadReleaseSHA256'))
    return all(c.values()), c


def verdict_inputs_ok(repo, rec):
    """every declared input of a verdict / acceptance record exists and re-hashes to its recorded 64-hex value; at least one input"""
    ins = (rec or {}).get('inputsSHA256') or {}
    bad = sorted(k for k, v in ins.items() if not sha_ok(ab(repo, k), v))
    return bool(ins) and not bad, bad


def tree_hashes(repo, d):
    out = {}
    if os.path.isdir(d):
        for dd, _, fs in os.walk(d):
            for n in fs:
                p = os.path.join(dd, n); out[rel(repo, p)] = fsha(p)
    return out
