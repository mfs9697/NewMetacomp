"""Post-campaign protected-record adjudication for G2-LP2B1-S11-001: the unchanged readiness checker output (overall flag readiness-only)
plus (a) every protection subcheck, (b) union 945 unchanged since pre-activation, (c) exact post-campaign absence pattern, (d) the 16
LP2-B1-S11 campaign outputs currently on disk equal the members recorded in the campaign archive record and the bytes inside both copies,
(e) the new outputs are disjoint from the protected union.
usage: python -I adjudicate_postcampaign.py <execRepo> <checkerOut.json> <archiveRecord.json> <localBackupDir> <offDeviceDir> <out.json>"""
import hashlib, json, os, sys, zipfile
R, cp, ap, BK, OFF, out = sys.argv[1:7]


def fsha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


d = json.load(open(cp, encoding='utf-8')); ar = json.load(open(ap, encoding='utf-8'))
exp = {'outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1': False, 'outputs/g2_lp2b1_s11_receipts/G2-LP2B1-S11-001': False,
       'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json': True, 'outputs/LP2B1S11_CAMPAIGN.json': False,
       'outputs/g2_lp2b1_s11_v1': False, 'outputs/g2_lp2b1_s11_receipts': False}
cur = {}
for root in ('outputs/g2_lp2b1_s11_v1', 'outputs/g2_lp2b1_s11_receipts'):
    for dd, _, fs in os.walk(os.path.join(R, *root.split('/'))):
        for n in fs:
            p = os.path.join(dd, n); cur[os.path.relpath(p, R).replace('\\', '/')] = fsha(p)
cur['outputs/LP2B1S11_CAMPAIGN.json'] = fsha(os.path.join(R, 'outputs', 'LP2B1S11_CAMPAIGN.json'))
recOut = {k: v for k, v in ar['memberSHA256'].items() if k.startswith('outputs/')}
inZip = {}
for tag, dev in (('local', BK), ('offDevice', OFF)):
    z = os.path.join(dev, ar['archive']); ok = fsha(z) == ar['sha256']
    with zipfile.ZipFile(z) as zz:
        inZip[tag] = ok and all(hashlib.sha256(zz.read(k)).hexdigest() == v for k, v in cur.items())
sub = {'lp2b1s10Subchecks': all(d['lp2b1s10Subchecks'].values()),
       'union918': d['union918Files'] == 918 and d['union918ManifestSHA256'].startswith('e1ed9be0') and d['union918RebuiltEqualsChecker'],
       's10CampaignOutputs16': d['s10CampaignOutputs'] == 16 and d['s10CampaignOutputsEqualRecord'] and not d['s10CampaignOutputsChanged'] and d['s10CampaignOutputsDisjointFrom918'],
       's10CampaignArchives': all(v['pass'] if isinstance(v, dict) and 'pass' in v else bool(v) for v in d['s10CampaignArchiveCopies'].values()),
       'wp1Outputs7': d['wp1Outputs'] == 7 and d['wp1OutputsEqualPolicyPins'] and not d['wp1OutputsChanged'],
       's11Pins': d['s11PolicyPinnedFiles'] == 36 and d['s11PolicyPinnedUnchanged'] and not d['s11PolicyPinnedChanged'] and d['s11PinsNewToUnion'] == 11 and len(d['s11PinsNew']) == 11,   # v2: s11PinsNew is the list (attempt 1 compared the list to 11)
       'union945Unchanged': d['unionFiles'] == 945 and d['unionManifestSHA256'] == 'fdeb3831d07191f9dff837bad932ec85633e10951b38269070c6d601a63e0541' and d['unchangedSincePrevious'],
       'noOverlap': not d['overlapWithProtected'], 'readinessArchiveCopies': all(v['pass'] if isinstance(v, dict) and 'pass' in v else bool(v) for v in d['readinessArchiveCopies'].values()),
       'removable': d['offDeviceRemovable'] and d['backupLocal'],
       'absencePatternPostCampaign': d['s11RootsAndGoAbsent'] == exp,
       's11CampaignOutputs16EqualArchiveRecord': len(cur) == 16 and cur == recOut, 's11CampaignOutputsEqualBytesInBothArchiveCopies': all(inZip.values())}
res = {'schema': 'NewMetacomp.G2.LP2B1S11.ProtectedPostCampaignAdjudication.v1', 'checkerOutput': os.path.basename(cp), 'checkerOutputSHA256': fsha(cp),
       'checkerOverallFlagReadinessOnly': d['pass'], 'archive': ar['archive'], 'archiveSHA256': ar['sha256'], 's11CampaignOutputs': len(cur), 'subchecks': sub,
       'note': 'the readiness predicate "S11 roots absent" is obsolete after the authorized campaign; it is adjudicated, never satisfied by moving records',
       'pass': all(sub.values())}
assert not os.path.exists(out), out
json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), indent=1)
print({k: v for k, v in sub.items()}, 'PASS' if res['pass'] else 'FAIL')
