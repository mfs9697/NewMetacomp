"""LP2-B2.1-WP3 amendment W3A (review 6128611424, corrections 1 and 2): hash-bound gates of the actual launch path (fail closed). NOT RUN in the
preparation except on synthetic folders in the zero-mesh self-test.
 cad-acceptance <repo> <readiness> <cadRelease.json> <campaignRoot> <out>
   for EVERY case in the exact order: the CAD arm record (armKind CAD, caseId, parent STATE pin, readiness and release SHA-256), the pinned
   verdict verdicts/CAD_<case>.json = W3A_CAD_PASS with the same readiness / contract / release identity and state pin, the independent
   verification verdicts/CAD_VERIFY_<case>.json = W3A_CAD_VERIFY_PASS for the contract; every input either verdict declares re-hashes
   (no stale verdict); no mesh folder of any kind exists. The acceptance stores ALL per-arm input hashes (verdict inputs + verdict files) and is
   reviewed; its SHA-256 is then pinned in the MESH release together with the CAD release SHA-256.
 launch <repo> <readiness> <release.json> <armKind> <case> <campaignRoot> <protected.json> <out>
   writes the case-specific launch gate consumed by g2_lp2b2w3a_launch BEFORE any attempt folder: release valid for the arm kind (incl. reviewed
   head = actual clean execution head); fresh W3A campaign guard with the FULL released base digest; MESH: CAD acceptance file = release pin,
   W3A_CAD_ALL_PASS, same readiness / contract / CAD release, all its inputs re-hash; order: every preceding case of the same kind has its arm
   AND driver folders and an independent verdict W3A_<KIND>_PASS whose declared inputs re-hash; the own and every later case have NEITHER an arm
   nor a driver folder (driver-only folders are failed attempts); no unexpected entry in the kind folder; MESH budget counts every started
   attempt (arm or driver folder): 5 + started + 1 <= 9. The gate lists the hash of every preceding record it relied on (precedingFiles).
usage: python -I lp2b2w3a_gates.py <mode> ..."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lp2b2w3a_common import J, ORDER, ab, fsha, head, is64, rel, release_check, verdict_inputs_ok


def write(out, res):
    assert not os.path.exists(out), out
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    json.dump(res, open(out, 'x', encoding='utf-8', newline='\n'), indent=1); print('W3A GATE', res['mode'], res.get('verdict', res.get('pass')), res.get('failed'))


def identity(v, RD, RSHA, CSHA, case, relsha=None):
    return bool(v and v.get('case') == case and v.get('readinessSHA256') == RSHA and v.get('contractSHA256') == CSHA and (relsha is None or v.get('releaseSHA256') == relsha))


mode = sys.argv[1]
if mode == 'cad-acceptance':
    REPO, RJ, LJ, ROOT, OUT = sys.argv[2:7]; RD = J(RJ); RSHA = fsha(RJ); CJ = ab(REPO, RD['contract']['path']); CSHA = fsha(CJ); relsha = fsha(LJ); rel_ = J(LJ) or {}
    per = {}; ins = {}
    for cs in RD['campaign']['order']:
        a = os.path.join(ROOT, 'cad', cs, 'ARM.json'); v = os.path.join(ROOT, 'verdicts', f'CAD_{cs}.json'); w = os.path.join(ROOT, 'verdicts', f'CAD_VERIFY_{cs}.json')
        A, V, W = J(a), J(v), J(w); fv, sv = verdict_inputs_ok(REPO, V); fw, sw = verdict_inputs_ok(REPO, W)
        per[cs] = {'arm': bool(A and A.get('pass') is True and A.get('armKind') == 'CAD' and A.get('caseId') == cs and A.get('readinessSHA256') == RSHA and A.get('releaseSHA256') == relsha
                               and str(A.get('stateSHA256', '')).lower() == RD['campaign']['parentPins'][cs]['state']),
                   'verdict': bool(V and V.get('verdict') == 'W3A_CAD_PASS' and identity(V, RD, RSHA, CSHA, cs, relsha) and str(V.get('stateSHA256', '')).lower() == RD['campaign']['parentPins'][cs]['state']),
                   'verdictFresh': fv, 'verify': bool(W and W.get('verdict') == 'W3A_CAD_VERIFY_PASS' and W.get('case') == cs and W.get('contractSHA256') == CSHA), 'verifyFresh': fw,
                   'staleInputs': sorted(set(sv) | set(sw))}
        for f in (a, v, w):
            ins[rel(REPO, f)] = fsha(f)
        ins.update((V or {}).get('inputsSHA256') or {}); ins.update((W or {}).get('inputsSHA256') or {})
    md = os.path.join(ROOT, 'mesh'); noMesh = not os.path.isdir(md) or not os.listdir(md)
    okRel = rel_.get('kind') == 'CAD' and rel_.get('readinessSHA256') == RSHA and rel_.get('contractSHA256') == CSHA
    ok = len(per) == 4 and all(all(x[k] for k in ('arm', 'verdict', 'verdictFresh', 'verify', 'verifyFresh')) for x in per.values()) and noMesh and okRel and all(is64(x) for x in ins.values())
    write(OUT, {'schema': 'NewMetacomp.G2.LP2B2_1.W3ACadAcceptance.v1', 'mode': mode, 'cases': RD['campaign']['order'], 'perCase': per, 'noMeshFolder': noMesh,
                'readinessSHA256': RSHA, 'contractSHA256': CSHA, 'cadReleaseSHA256': relsha, 'cadReleaseIdentity': okRel, 'inputsSHA256': dict(sorted(ins.items())),
                'failed': [cs for cs, x in per.items() if not all(x[k] for k in ('arm', 'verdict', 'verdictFresh', 'verify', 'verifyFresh'))] + ([] if noMesh else ['meshFolderExists']) + ([] if okRel else ['cadRelease']),
                'verdict': 'W3A_CAD_ALL_PASS' if ok else 'W3A_CAD_HOLD', 'note': 'requires independent review; then pinned in the MESH release'})
elif mode == 'launch':
    REPO, RJ, LJ, KIND, CASE, ROOT, PJ, OUT = sys.argv[2:10]; RD = J(RJ); RSHA = fsha(RJ); REL = J(LJ) or {}; RELSHA = fsha(LJ)
    CJ = ab(REPO, ((RD or {}).get('contract') or {}).get('path', 'x')); CSHA = fsha(CJ); order = ((RD or {}).get('campaign') or {}).get('order') or []
    okR, rc = release_check(REPO, RD, RSHA, REL, RELSHA, KIND); c = {'release': okR}; PR = J(PJ) or {}
    c['protection'] = PR.get('pass') is True and PR.get('campaignOnly') is True and is64(PR.get('baseUnionManifestSHA256')) and PR.get('baseUnionManifestSHA256') == (REL.get('protection') or {}).get('unionManifestSHA256')
    pre = {}
    if KIND == 'MESH':
        af = os.path.join(ROOT, 'cad', 'CAD_ACCEPTANCE.json'); AF = J(af) or {}; fa, sa = verdict_inputs_ok(REPO, AF)
        c['cadAcceptance'] = bool(fsha(af) and fsha(af) == REL.get('cadAcceptanceSHA256') and AF.get('verdict') == 'W3A_CAD_ALL_PASS' and AF.get('readinessSHA256') == RSHA
                                  and AF.get('contractSHA256') == CSHA and AF.get('cadReleaseSHA256') == REL.get('cadReleaseSHA256') and AF.get('cases') == order and fa)
        pre[rel(REPO, af)] = fsha(af); pre.update(AF.get('inputsSHA256') or {})
    i = order.index(CASE) if CASE in order else -1; kd = os.path.join(ROOT, KIND.lower()); c['knownCase'] = i >= 0 and KIND in ('CAD', 'MESH')
    ex = lambda n: os.path.isdir(os.path.join(kd, n))
    prevOK = True; stale = []
    for cs in order[:max(i, 0)]:
        v = os.path.join(ROOT, 'verdicts', f'{KIND}_{cs}.json'); V = J(v); f, s = verdict_inputs_ok(REPO, V); stale += s
        prevOK &= ex(cs) and ex(cs + '_driver') and bool(V and V.get('verdict') == f'W3A_{KIND}_PASS' and identity(V, RD, RSHA, CSHA, cs)) and f
        pre[rel(REPO, v)] = fsha(v); pre.update((V or {}).get('inputsSHA256') or {})
    c['previousIndependentPass'] = bool(prevOK)
    c['ownAndLaterAbsent'] = i >= 0 and all(not ex(cs) and not ex(cs + '_driver') for cs in order[i:])
    allowed = {n for cs in order for n in (cs, cs + '_driver')} | ({'CAD_ACCEPTANCE.json'} if KIND == 'CAD' else set())
    c['noUnexpectedEntries'] = not os.path.isdir(kd) or set(os.listdir(kd)) <= allowed
    started = sum(ex(cs) or ex(cs + '_driver') for cs in order) if KIND == 'MESH' else 0
    c['budget'] = KIND == 'CAD' or (started == max(i, 0) and 5 + started + 1 <= 9)
    c['precedingHashesValid'] = all(is64(v) for v in pre.values())
    h, clean = head(REPO); ok = all(c.values())
    write(OUT, {'schema': 'NewMetacomp.G2.LP2B2_1.W3ALaunchGate.v1', 'mode': mode, 'pass': ok, 'armKind': KIND, 'case': CASE, 'orderIndex': i + 1, 'head': h, 'cleanClone': clean,
                'readinessSHA256': RSHA, 'contractSHA256': CSHA, 'releaseSHA256': RELSHA, 'protectionSHA256': fsha(PJ), 'baseUnionManifestSHA256': PR.get('baseUnionManifestSHA256'),
                'cadAcceptanceSHA256': REL.get('cadAcceptanceSHA256') if KIND == 'MESH' else None, 'preceding': order[:max(i, 0)], 'precedingFiles': [{'path': k, 'sha256': v} for k, v in sorted(pre.items())],
                'startedMeshAttemptsBefore': started, 'meshesAfterIfRun': 5 + started + 1 if KIND == 'MESH' else None, 'checks': c, 'releaseChecks': rc, 'staleInputs': sorted(set(stale)),
                'failed': [k for k, v in c.items() if not v]})
else:
    raise SystemExit('unknown mode ' + mode)
