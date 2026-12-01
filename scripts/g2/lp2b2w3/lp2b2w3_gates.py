"""LP2-B2.1-WP3 PROSPECTIVE campaign gates (read-only except the one record each writes; fail closed). NOT RUN in WP3-PREP.
 release       <readiness> <release.json> <armKind> <out>
               the release record is schema NewMetacomp.G2.LP2B2_1.W3Release.v1, released, for THIS readiness SHA-256, cumulative mesh budget
               consumedBefore 5 / cap 9, the arm kind authorized, independent review (PR #86 review URL) and investigator authorization present,
               readiness status W3_PREPARED_NOT_RELEASED
 cad-acceptance <readiness> <campaignRoot> <verdictDir> <out>
               ALL four CAD arms in order H, stiff13, soft2, soft1: arm record pass, pinned verdict verdictDir/CAD_<case>.json = W3_CAD_PASS for the
               readiness SHA, independent dl verification verdictDir/CAD_VERIFY_<case>.json = W3_CAD_VERIFY_PASS; NO mesh folder exists; writes the
               acceptance record (verdict W3_CAD_ALL_PASS or W3_CAD_HOLD) with every input hash; this record is reviewed and then pinned in the
               MESH release (cadAcceptanceSHA256)
 mesh-gate     <readiness> <release.json> <campaignRoot> <case> <verdictDir> <out>
               release valid for MESH; CAD acceptance file = the release pin and W3_CAD_ALL_PASS; fixed order (previous case W3_MESH_PASS by its
               pinned verdict, own and later folders absent); budget 5 + existing meshes + 1 <= 9
usage: python -I lp2b2w3_gates.py <mode> ..."""
import hashlib, json, os, sys
J = lambda p: json.load(open(p, encoding='utf-8')) if p and os.path.isfile(p) else None
fsha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest() if p and os.path.isfile(p) else None
REV = 'https://github.com/mfs9697/NewMetacomp/pull/86#pullrequestreview-'; AUTH = 'https://github.com/mfs9697/NewMetacomp/'


def release_ok(RD, RSHA, rel, kind):
    rel = rel or {}; mb = rel.get('meshBudget') or {}
    c = {'schema': rel.get('schema') == 'NewMetacomp.G2.LP2B2_1.W3Release.v1', 'released': rel.get('released') is True, 'readiness': rel.get('readinessSHA256') == RSHA,
         'budget': mb.get('consumedBefore') == 5 and mb.get('cap') == 9, 'arm': kind in (rel.get('authorizedArms') or []),
         'review': str(rel.get('independentReview', '')).startswith(REV), 'authorization': str(rel.get('investigatorAuthorization', '')).startswith(AUTH),
         'readinessStatus': (RD or {}).get('status') == 'W3_PREPARED_NOT_RELEASED'}
    return all(c.values()), c


def write(out, res):
    assert not os.path.exists(out), out
    json.dump(res, open(out, 'x', encoding='utf-8', newline='\n'), indent=1); print('W3 GATE', res['mode'], res.get('verdict', res.get('pass')), res.get('failed'))


mode = sys.argv[1]
if mode == 'release':
    RJ, LJ, KIND, OUT = sys.argv[2:6]; ok, c = release_ok(J(RJ), fsha(RJ), J(LJ), KIND)
    write(OUT, {'schema': 'NewMetacomp.G2.LP2B2_1.W3Gate.v1', 'mode': mode, 'armKind': KIND, 'checks': c, 'failed': [k for k, v in c.items() if not v], 'pass': ok,
                'releaseSHA256': fsha(LJ), 'readinessSHA256': fsha(RJ)})
elif mode == 'cad-acceptance':
    RJ, ROOT, VD, OUT = sys.argv[2:6]; RD = J(RJ); RSHA = fsha(RJ); order = RD['campaign']['order']; per = {}; hashes = {}
    for cs in order:
        a = os.path.join(ROOT, 'cad', cs, 'ARM.json'); v = os.path.join(VD, f'CAD_{cs}.json'); w = os.path.join(VD, f'CAD_VERIFY_{cs}.json')
        A, V, W = J(a), J(v), J(w)
        per[cs] = {'armPass': bool(A and A.get('pass') is True and A.get('armKind') == 'CAD' and A.get('readinessSHA256') == RSHA),
                   'pinnedVerdict': bool(V and V.get('verdict') == 'W3_CAD_PASS' and V.get('case') == cs and V.get('readinessSHA256') == RSHA),
                   'independentVerify': bool(W and W.get('verdict') == 'W3_CAD_VERIFY_PASS' and W.get('case') == cs)}
        hashes[cs] = {'arm': fsha(a), 'verdict': fsha(v), 'verify': fsha(w)}
    noMesh = not os.path.isdir(os.path.join(ROOT, 'mesh')) or not os.listdir(os.path.join(ROOT, 'mesh'))
    ok = all(all(x.values()) for x in per.values()) and len(per) == 4 and noMesh
    write(OUT, {'schema': 'NewMetacomp.G2.LP2B2_1.W3CadAcceptance.v1', 'mode': mode, 'cases': order, 'perCase': per, 'noMeshFolder': noMesh, 'inputSHA256': hashes,
                'readinessSHA256': RSHA, 'failed': [cs for cs, x in per.items() if not all(x.values())] + ([] if noMesh else ['meshFolderExists']),
                'verdict': 'W3_CAD_ALL_PASS' if ok else 'W3_CAD_HOLD', 'note': 'requires independent review; its SHA-256 is then pinned in the MESH release'})
elif mode == 'mesh-gate':
    RJ, LJ, ROOT, CASE, VD, OUT = sys.argv[2:8]; RD = J(RJ); RSHA = fsha(RJ); rel = J(LJ) or {}; order = RD['campaign']['order']
    okR, cr = release_ok(RD, RSHA, rel, 'MESH'); af = os.path.join(ROOT, 'cad', 'CAD_ACCEPTANCE.json'); AF = J(af) or {}
    c = {'release': okR, 'cadAcceptance': bool(fsha(af) and fsha(af) == rel.get('cadAcceptanceSHA256') and AF.get('verdict') == 'W3_CAD_ALL_PASS' and sorted(AF.get('cases') or []) == sorted(order))}
    i = order.index(CASE) if CASE in order else -1; md = os.path.join(ROOT, 'mesh')
    c['knownCase'] = i >= 0
    c['ownAbsent'] = i >= 0 and not os.path.isdir(os.path.join(md, CASE)) and not os.path.isdir(os.path.join(md, CASE + '_driver'))
    c['laterAbsent'] = i >= 0 and all(not os.path.isdir(os.path.join(md, o)) for o in order[i + 1:])
    prev = J(os.path.join(VD, f'MESH_{order[i - 1]}.json')) if i > 0 else None
    c['previousPassed'] = i == 0 or bool(prev and prev.get('verdict') == 'W3_MESH_PASS' and prev.get('case') == order[i - 1] and prev.get('readinessSHA256') == RSHA)
    n = sum(os.path.isdir(os.path.join(md, o)) for o in order); c['budget'] = 5 + n + 1 <= 9 and n == max(i, 0)
    ok = all(c.values())
    write(OUT, {'schema': 'NewMetacomp.G2.LP2B2_1.W3Gate.v1', 'mode': mode, 'case': CASE, 'checks': c, 'releaseChecks': cr, 'failed': [k for k, v in c.items() if not v], 'pass': ok,
                'meshesBefore': 5 + n, 'meshAfterIfRun': 5 + n + 1, 'cap': 9, 'releaseSHA256': fsha(LJ), 'readinessSHA256': RSHA, 'cadAcceptanceSHA256': fsha(af)})
else:
    raise SystemExit('unknown mode ' + mode)
