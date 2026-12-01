"""LP2-B2.1-WP2-R6: separate, read-only adjudication record of E4 (review 6126198385, authorization 7302904926). NO computation on meshes,
NO MATLAB, NO repetition of E4. The original records, verdicts and code are only READ and hashed; nothing historical is rewritten.
1 identity  the raw exec records (E4 ARM, E4CAD ARM, both ARM_CALLS, historical E3 ARM) hashed; the committed sanitized copies are the published
            versions of exactly these raw files (SANITIZATION_*.json sourceSHA256 / publishedSHA256); E3 = the manifest pin
2 verdicts  pinned E4CAD_PASS and E4_PASS, frozen supplement E4_HOLD with failed == ['s_cadBinding'] (the other 12 true), informative v2 E4_PASS
            (informativeOnly); all verdict files hashed; the frozen and informative supplement sources hashed and the frozen source equal to its
            blob at the safeguard commit 1996ebb (unchanged since it was frozen)
3 decomposition of the frozen s_cadBinding expression, term by term, on the raw records: bool(E4CAD summary); for each of its 14 listed keys
            'present in E4 summary and equal to the E4CAD value'; cad record equality; 7 fields x {ringSubdivision, holeSubdivision} present and equal
4 independent comparison (review): the 13 applicable CAD summary fields exist in BOTH records and are equal; the full cad records are equal;
            all 7 fields of both subdivision records exist and agree; 'controls' is absent from the E4CAD summary and present in E4; E4 controls
            equal E3 controls (Hgrad 1.10, envelope radii 15 / 20.05 mm); the E4CAD summary key set equals the CAD-only key set of the exterior
            source (keys assigned up to the CADOnly return), i.e. a record-domain mismatch, not a geometric one
5 decision  restricted scientific acceptance of E4 as a mesh-construction demonstration on the accepted soft1 S11 fixture; NOT a retroactive
            PASS, NOT physical equivalence, NOT qualification of any S12 geometry; budget 5/5 unchanged
usage: python -I lp2b2w3_r6_adjudicate.py <execRepo> <out.json>"""
import hashlib, json, os, re, subprocess, sys
R, OUT = sys.argv[1:3]
P = lambda *a: os.path.join(R, *a)
EV = P('docs', 'research', 'G2_LP2B2_1_evidence', 'r5b'); EX = P('outputs', 'g2_lp2b2_1_v2')


def fsha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest() if os.path.isfile(p) else None


J = lambda p: json.load(open(p, encoding='utf-8'))
raw = {'E4/ARM.json': os.path.join(EX, 'experiment_v2d_e4', 'E4', 'ARM.json'), 'E4CAD/ARM.json': os.path.join(EX, 'experiment_v2d_e4', 'E4CAD', 'ARM.json'),
       'E4_driver/ARM_CALLS.json': os.path.join(EX, 'experiment_v2d_e4', 'E4_driver', 'ARM_CALLS.json'),
       'E4CAD_driver/ARM_CALLS.json': os.path.join(EX, 'experiment_v2d_e4', 'E4CAD_driver', 'ARM_CALLS.json'),
       'E3/ARM.json': os.path.join(EX, 'experiment_v2c_e3', 'E3', 'ARM.json'), 'E4/ARM_ARRAYS.mat': os.path.join(EX, 'experiment_v2d_e4', 'E4', 'ARM_ARRAYS.mat')}
rawSHA = {k: fsha(v) for k, v in raw.items()}
san = {}
for f in ('SANITIZATION_e4cad.json', 'SANITIZATION_post.json'):
    for e in J(os.path.join(EV, f))['files']:
        san[e['file']] = e
c = {}
pub = {k: {'raw': rawSHA[k[5:]], 'sanitizationSource': san.get(k, {}).get('sourceSHA256'), 'sanitizationPublished': san.get(k, {}).get('publishedSHA256'),
           'committed': fsha(os.path.join(EV, *k.split('/')))} for k in ('arms/E4/ARM.json', 'arms/E4CAD/ARM.json', 'arms/E4_driver/ARM_CALLS.json', 'arms/E4CAD_driver/ARM_CALLS.json')}
MAN = J(os.path.join(EV, 'E4_MANIFEST.json'))
c['identity_committedCopiesArePublishedRaw'] = all(v['raw'] and v['raw'] == v['sanitizationSource'] and v['committed'] == v['sanitizationPublished'] for v in pub.values())
c['identity_E3EqualsManifestPin'] = rawSHA['E3/ARM.json'] == MAN['historicalComparatorE3']['sha256']
A4 = J(raw['E4/ARM.json']); AC = J(raw['E4CAD/ARM.json']); A3 = J(raw['E3/ARM.json'])
c['identity_E4ArraysEqualArmRecord'] = rawSHA['E4/ARM_ARRAYS.mat'] == A4.get('arraysFileSHA256')
VER = {'pinnedE4CAD': ('e4cad', 'PINNED_E4CAD.json'), 'verifyE4CAD': ('e4cad', 'VERIFY_E4CAD.json'), 'launchGateE4': ('e4cad', 'E4_LAUNCH_GATE.json'),
       'pinnedE4': ('post', 'PINNED_E4.json'), 'frozenSupplementE4': ('post', 'SUPPLEMENT_E4.json'), 'informativeSupplementE4v2': ('post', 'SUPPLEMENT_E4_v2_informative.json'),
       'auditE4': ('post', 'AUDIT_E4.json'), 'verifyE4': ('post', 'VERIFY_E4.json'), 'holeVerifyE4': ('post', 'HOLE_VERIFY_E4.json')}
vr = {k: J(os.path.join(EV, a, b)) for k, (a, b) in VER.items()}; vsha = {k: fsha(os.path.join(EV, a, b)) for k, (a, b) in VER.items()}
FS = vr['frozenSupplementE4']; IS = vr['informativeSupplementE4v2']
c['verdict_pinnedE4CADPass'] = vr['pinnedE4CAD'].get('verdict') == 'E4CAD_PASS'
c['verdict_launchGatePass'] = vr['launchGateE4'].get('pass') is True and vr['launchGateE4'].get('e4Permitted') is True
c['verdict_pinnedE4Pass'] = vr['pinnedE4'].get('verdict') == 'E4_PASS' and vr['pinnedE4'].get('failed') == []
c['verdict_frozenSupplementHoldOnlyCadBinding'] = FS.get('verdict') == 'E4_HOLD' and FS.get('failed') == ['s_cadBinding'] and sum(FS['checks'].values()) == 12 and len(FS['checks']) == 13
c['verdict_informativeV2PassInformativeOnly'] = IS.get('verdict') == 'E4_PASS' and IS.get('informativeOnly') is True and IS.get('failed') == []
src = {'frozen': P('scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_e4_supplement.py'), 'informativeV2': P('scripts', 'g2', 'lp2b2v2d', 'lp2b2v2d_e4_supplement_v2_informative.py'),
       'exterior': P('matlab', 'g2', 'lp2b2v2d', 'g2_lp2b2v2d_exterior_mesh.m')}
blob = subprocess.run(['git', '-C', R, 'show', '1996ebb:scripts/g2/lp2b2v2d/lp2b2v2d_e4_supplement.py'], capture_output=True).stdout
c['code_frozenSupplementUnchangedSinceFrozen'] = hashlib.sha256(blob).hexdigest() == fsha(src['frozen'])
# 3 term-by-term decomposition of the frozen expression (the code text is parsed, not retyped: the key lists are read from the frozen source)
ft = open(src['frozen'], encoding='utf-8').read()
CADK = eval(re.search(r"^CADK = (\[.*?\])$", ft, re.M).group(1)); SUBK = eval(re.search(r"^SUBK = (\[.*?\])$", ft, re.M).group(1))
s4 = A4['exterior']['summary']; sc = AC['v2d']['summary']; ex = A4['exterior']; cd = AC['v2d']
terms = {'bool(E4CAD summary)': bool(sc)}
for k in CADK:
    terms[f'summary.{k}: in E4 and equal to E4CAD'] = k in s4 and s4.get(k) == sc.get(k)
terms['cad record equal and not None'] = ex.get('cad') == cd.get('cad') and ex.get('cad') is not None
for n in ('ringSubdivision', 'holeSubdivision'):
    for k in SUBK:
        terms[f'{n}.{k}: equal and not None'] = (ex.get(n) or {}).get(k) == (cd.get(n) or {}).get(k) and (cd.get(n) or {}).get(k) is not None
falseTerms = [k for k, v in terms.items() if not v]
c['decomposition_onlyControlsTermFalse'] = falseTerms == ['summary.controls: in E4 and equal to E4CAD'] and len(CADK) == 14 and len(SUBK) == 7
# 4 independent comparison
CAD13 = [k for k in CADK if k != 'controls']
per = {k: {'inE4': k in s4, 'inE4CAD': k in sc, 'equal': k in s4 and k in sc and s4[k] == sc[k]} for k in CAD13}
c['compare_13CadFieldsPresentBothAndEqual'] = len(CAD13) == 13 and all(v['inE4'] and v['inE4CAD'] and v['equal'] for v in per.values())
c['compare_fullCadRecordsEqual'] = ex.get('cad') is not None and ex.get('cad') == cd.get('cad')
sub = {n: {k: {'inE4': k in (ex.get(n) or {}), 'inE4CAD': k in (cd.get(n) or {}), 'equal': (ex.get(n) or {}).get(k) == (cd.get(n) or {}).get(k)} for k in SUBK} for n in ('ringSubdivision', 'holeSubdivision')}
c['compare_subdivision7x2PresentAndEqual'] = all(v['inE4'] and v['inE4CAD'] and v['equal'] for n in sub.values() for v in n.values())
c['compare_controlsAbsentInCADOnlyPresentInMesh'] = 'controls' not in sc and isinstance(s4.get('controls'), dict)
c3 = A3['exterior']['summary']['controls']; c4 = s4['controls']
c['compare_E4ControlsEqualE3'] = c4 == c3 and c4.get('Hgrad') == 1.1 and c4.get('envelopeRadii_mm') == [15, 20.05] and c4.get('envelopeBuffer_mm') == [0, 1]
# the CAD-only key domain of the exterior source: summary fields assigned before the CADOnly return line
xt = open(src['exterior'], encoding='utf-8').read().splitlines()
ret = next(i for i, l in enumerate(xt) if l.startswith('if o.CADOnly'))
assigned = lambda lines: sorted(set(re.findall(r"R\.summary\.([A-Za-z0-9_]+)\s*=", '\n'.join(lines))) | set(re.findall(r"R\.summary=struct\('([A-Za-z0-9_]+)'", '\n'.join(lines))))
before = assigned(xt[:ret]); after = sorted(set(assigned(xt[ret + 1:])) - set(before))
domain = {'cadOnlyReturnLine': ret + 1, 'summaryFieldsAssignedBeforeReturn': before, 'summaryFieldsAssignedOnlyAfterReturn': after,
          'controlsAssignedOnlyAfterReturn': 'controls' in after and 'controls' not in before, 'E4CADSummaryKeys': sorted(sc), 'E4SummaryKeys': sorted(s4)}
c['domain_controlsDefinedOnlyAfterCadOnlyReturn'] = domain['controlsAssignedOnlyAfterReturn']
c['domain_E4CADKeysWithinCadOnlyDomain'] = set(sc) <= set(before) and 'controls' not in before
ok = all(c.values())
res = {'schema': 'NewMetacomp.G2.LP2B2_1.E4Adjudication.r6', 'stop': 'REVIEW_STOP_LP2B2_1_E4_ADJUDICATED' if ok else 'HOLD_LP2B2_1_R6_ADJUDICATION_RECORD',
       'authority': {'review': 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-6126198385', 'reviewedHead': 'ab1bba443f4426d38f9eced3f86c3e4df96c8209',
                     'authorization': 'https://github.com/mfs9697/NewMetacomp/pull/86#issuecomment-7302904926', 'authorizationDate': '2026-12-01',
                     'sourceCommit': subprocess.run(['git', '-C', R, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()},
       'checks': c, 'failed': [k for k, v in c.items() if not v],
       'originalRecords': {'rawSHA256': rawSHA, 'publishedCopies': pub, 'verdictFilesSHA256': vsha, 'sourcesSHA256': {k: fsha(v) for k, v in src.items()},
                           'readinessE4SHA256': MAN['readiness']['sha256'], 'manifestE4': {'path': 'docs/research/G2_LP2B2_1_evidence/r5b/E4_MANIFEST.json', 'sha256': fsha(os.path.join(EV, 'E4_MANIFEST.json'))}},
       'verdictsPreserved': {'E4CAD_pinned': vr['pinnedE4CAD'].get('verdict'), 'E4_pinned': vr['pinnedE4'].get('verdict'), 'E4_frozenSupplement': FS.get('verdict'),
                             'E4_frozenSupplementFailed': FS.get('failed'), 'E4_informativeSupplementV2': IS.get('verdict'), 'historicalStatus': 'HOLD_LP2B2_1_V2D_E4_SUPPLEMENT_CAD_BINDING_RECORD (unchanged)'},
       'frozenExpressionTerms': terms, 'frozenExpressionFalseTerms': falseTerms, 'cad13': per, 'subdivision': sub, 'controlsE4': c4, 'controlsE3': c3, 'exteriorDomain': domain,
       'failureExplanation': ("The frozen supplement lists 'controls' among the CAD-binding keys and requires it to be present in the E4 summary AND equal to the E4CAD value. "
                              "g2_lp2b2v2d_exterior_mesh returns at the CADOnly branch (line %d) before R.summary.controls is assigned, so the CAD-only E4CAD record never "
                              "has that field; sc.get('controls') is None while the E4 value is a struct, and the term is false by construction. Every other term "
                              "(13 CAD summary fields, the full cad record, 7 + 7 subdivision fields) is true. Specification / record-domain mismatch, not a demonstrated "
                              "geometric or mesh mismatch." % (ret + 1)),
       'decision': {'scientific': 'RESTRICTED_ACCEPTANCE: E4 accepted as a restricted mesh-construction demonstration on the accepted soft1 S11 fixture',
                    'notRetroactive': 'the frozen supplement verdict E4_HOLD and the historical HOLD status remain the recorded results; this record is a separate prospective adjudication',
                    'doesNotEstablish': ['physical equivalence of the E4 mesh and the accepted soft1 S11 mesh', 'general boundary-node preservation on S12 geometries',
                                         'acceptance or qualification of any S12 state or geometry'],
                    'safeguardCorrection': 'prospective only, in the isolated WP3 namespace (scripts/g2/lp2b2w3, matlab/g2/lp2b2w3)',
                    'e4Repeat': 'not authorized, not performed', 'meshBudget': {'consumed': 5, 'cap': 5}},
       'noComputation': {'matlab': 0, 'cad': 0, 'meshes': 0, 'solves': 0, 'rawMatRerun': False}}
assert not os.path.exists(OUT), OUT
json.dump(res, open(OUT, 'x', encoding='utf-8', newline='\n'), indent=1, default=str)
print('R6 ADJUDICATION', res['stop'], res['failed'], 'false terms:', falseTerms)
