"""Write docs/research/G2_LP2B1S11_GO_DECISION_TEMPLATE.md from the committed LP2-B1-S11 policy, the committed sanitized zero-FEM
test evidence, the independent hashcheck and the protected check (values copied mechanically). The template is NOT a GO and creates
no GO file; its JSON block contains investigator-only placeholders that the validator rejects.
usage: python -I lp2b1s11_go_template.py <repo> <testsJson(committed)> <hashcheckJson> <protectedJson> <sourceCommit>"""
import hashlib, json, os, sys
R, tj, hj, pj, commit = sys.argv[1:6]
pf = os.path.join(R, 'matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json')
P = json.load(open(pf, encoding='utf-8')); T = json.load(open(tj, encoding='utf-8')); H = json.load(open(hj, encoding='utf-8')); Q = json.load(open(pj, encoding='utf-8'))
sh = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
ps, ts, hs, qs = sh(pf), sh(tj), sh(hj), sh(pj)
assert ps == T['policySHA256'] == H['policySHA256'] and T['passed'] == T['total'] and T['physicalSolves'] == 0 and H['pass'] and Q['pass']
rel = lambda p: os.path.relpath(p, R).replace(os.sep, '/')
tok = T['token']; au = P['authorization']; sp = P['sourcePins']; tg = P['target']; pa = P['parent']; q = P['qualification']; ex = P['meshFamily']['expected']
esc = lambda s: s.replace('|', chr(92) + '|')
L = ['# G2-LP2-B1-S11 — one soft1 S11 admission and solve at 0.40 mm: authorization decision record (TEMPLATE, NOT A GO)\n',
     'Prepared under https://github.com/mfs9697/NewMetacomp/issues/83 (draft PR #84, stacked on #82). **Only the principal investigator may complete this '
     'record, in a separate PR comment after an independent exact-head readiness review, and decide `GO_LP2B1_S11` or `HOLD_LP2B1_S11`.** No GO file exists.\n',
     'Refusals that apply without a valid GO, each before any folder, mesh or solve:',
     '- `g2_lp2b1s11_run(\'Run\',true,...)` without the GO file refuses with `G2LP2B1S11:HOLD_UNAUTHORIZED`.',
     '- A physical call without the normal preflight refuses with `G2LP2B1S11:HOLD_PREFLIGHT_REQUIRED`.',
     '- A physical call that does not come through `g2_lp2b1s11_external_run` refuses with `G2LP2B1S11:HOLD_NO_RECEIPT`.',
     '- An existing soft1 case folder or ledger admission refuses with `G2LP2B1S11:HOLD_ONE_ATTEMPT`.',
     '- Any change to a pinned source, policy, parent, WP1 qualification or S10 campaign evidence file changes the token or fails the context closed (`G2LP2B1S11:HOLD_SOURCE`).\n',
     'All earlier authorizations (LP2-A3, LP2-B1-EQ, LP2-B1-S10) are consumed and revoked and cannot authorize this campaign. '
     'A `GO_LP2B1_S11` would NOT authorize any S12 mesh, admission or solve, any other spacing, or LP2-B2.\n',
     '## 1. Pins\n', '| Field | Value |\n|---|---|',
     f'| source commit of the evidence | {commit} |', f'| policy `matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json` | `{ps}` |',
     f"| WP1 preregistration `{q['prereg']['path']}` | `{q['prereg']['sha256']}` |"]
for k in ('g2SourceSHA256', 'lp2SourceSHA256', 'lp2a2SourceSHA256', 'lp2a3SourceSHA256', 'lp2b1SourceSHA256', 'lp2b1eqSourceSHA256', 'closureSourceSHA256',
          'lp2b1s10SourceSHA256', 'lp2b1s11SourceSHA256', 'lp2b1s11CampaignSourceSHA256'):
    L.append(f'| `{k}` | `{sp[k]}` |')
L += [f"| sole parent: accepted soft1 S10 of G2-LP2B1-S10-001: STATE / MESH / PHASE / SOLUTION | `{pa['STATE']['record']['sha256']}` / `{pa['MESH']['sha256']}` / `{pa['PHASE']['record']['sha256']}` / `{pa['SOLUTION']['record']['sha256']}` |",
      f"| S10 TERMINAL / ADMIT / RECEIPT | `{pa['TERMINAL']['record']['sha256']}` / `{pa['ADMIT']['record']['sha256']}` / `{pa['RECEIPT']['record']['sha256']}` |",
      f"| target: soft1 S11, mask 100, ratio 0.5, s = {tg['arc_mm']} mm, tip (mm) | `{tg['expectedTip_mm'][0]!r}, {tg['expectedTip_mm'][1]!r}` (signed-MTS forecast of the accepted S10, bitwise = S10 TERMINAL candidate) |",
      f"| parent signed MTS / parent heading | `{tg['parentMTS_deg']!r}` deg / `{tg['parentHeading_deg']!r}` deg |",
      f"| guide-to-ring gaps | `{tg['guideRingGap_mm'][0]!r}`, `{tg['guideRingGap_mm'][1]!r}`, `{tg['guideRingGap_mm'][2]!r}` mm (>= 1 mm required) |",
      f"| ring-1 distance: nominal circle / actual polygon | `{tg['nominalRing1Distance_mm']!r}` mm / `{tg['actualArchivedRing1PolygonDistance_mm']!r}` mm |",
      f"| WP1 qualified 0.40 mm canonical digest / metadata digest / arrays file | `{q['canonicalSHA256']}` / `{q['metadataSHA256']}` / `{q['arrays']['sha256']}` |",
      f"| expected T3 / minimum angle / maximum neighbour ratio | {ex['T3']} / `{ex['minAngle_deg']!r}` deg / `{ex['maxNeighborRatio']!r}` (limits 20 deg / 1.8 / 40000 unchanged) |",
      f"| S10 campaign archive | `{P['s10Evidence']['archiveSHA256']}` |",
      f"| zero-FEM test evidence (committed, sanitized) `{rel(tj)}` | `{ts}` ({T['passed']}/{T['total']}, `physicalSolves` 0) |",
      f"| independent hashcheck `{rel(hj)}` | `{hs}` (PASS, {sum(H['checks'].values())}/{len(H['checks'])}) |",
      f"| protected records `{rel(pj)}` | `{qs}` (PASS; unique union {Q['unionFiles']} = 918 + 16 + {Q['s11PinsNewToUnion']} new S11 pins; manifest `{Q['unionManifestSHA256'][:16]}…`) |",
      f'| token | `{esc(tok)}` |', f"| GO file path (fixed) | `{au['goPath']}` |",
      f"| campaign / scope / run | `{au['campaignId']}` / `{au['campaignScope']}` / `{au['runName']}` |",
      f"| run root / receipt (ledger) root / summary (fresh; must not exist) | `{au['runRoot']}` / `{au['receiptRoot']}` / `{au['summaryPath']}` |\n",
      '## 2. Decision record (investigator completes; the JSON below is inside Markdown and its placeholders are rejected)\n']
G = {'decision': '<INVESTIGATOR ONLY: GO_LP2B1_S11, or do not create the file (HOLD_LP2B1_S11)>',
     'decisionUrl': '<INVESTIGATOR ONLY: https://github.com/mfs9697/NewMetacomp/pull/<n>#issuecomment-<n> (or issues/<n>, or #pullrequestreview-<n>)>',
     'approvedHead': '<INVESTIGATOR ONLY: full 40-character reviewed head; the activation commit must add ONLY this GO file directly on it>',
     'token': tok, 'campaignId': au['campaignId'], 'campaignScope': au['campaignScope'], 'runName': au['runName'], 'target': 'soft1-S11',
     'admissions': 1, 'physicalSolves': 1, 'attemptsPerSolve': 1, 'seedSpacing_mm': 0.4, 'contractEvidenceFile': rel(tj), 'contractEvidenceSHA256': ts}
L += ['```json', json.dumps(G, indent=1), '```\n',
      '## 3. What a GO_LP2B1_S11 would authorize, and what it would not\n', '| Authorized | Not authorized |\n|---|---|',
      '| Exactly ONE admission and ONE physical solve: soft1 S11, continuing the accepted soft1 S10 STATE of G2-LP2B1-S10-001. The mesh is the 0.40 mm mesh whose canonical digest, metadata digest and 14 arrays equal the WP1 qualification. There is no same-geometry baseline; the accepted S10 MESH serves only as a rigid-motion reference in the local tip frame. Original BVP, materials, the unchanged solver and its 16 gates. A new STATE only if every acceptance gate passes. A TERMINAL `CAMPAIGN_LIMIT_REACHED` with an S12 candidate for information only | Any S12 mesh, admission or solve; any retry, resumption or fallback; another spacing; a same-geometry baseline or reference-equivalence experiment; any alteration of a historical record; LP2-B2; merges |',
      '| A local HOLD (mesh, clearance, gates, MTS) preserves the partial records and ends the campaign | Any claim of arrest, interface encounter, general numerical accuracy or convergence |\n',
      '## 4. Acceptance (fixed before any solve)\n']
L += [f'{i + 1}. {a}' for i, a in enumerate(P['acceptance'])]
L += ['\nS11 has no same-geometry baseline. Its mesh was qualified prospectively by the committed WP1 preregistration: 40 checks, a deterministic repeat, and pins written after WP1. This is geometric qualification only. It is not a proof of numerical equivalence or convergence of the S11 solution.\n',
      '## 5. Pre-GO protocol (investigator review)\n',
      '1. Review the exact head of draft PR #84. Check that:',
      '   - the WP1 preregistration commit (`55829d5`) predates every S11 mesh;',
      '   - WP1 shows QUALIFIED 40/40 and DETERMINISTIC;',
      '   - the zero-FEM tests, the hashcheck and the protected check pass at the reviewed head;',
      '   - the readiness archive is present on two physical devices.',
      '2. Decide in a separate PR comment, and give its URL in the GO record. A HOLD decision needs no file.\n',
      '## 6. Execution protocol after a GO\n',
      '1. At the approved head, in the single clean execution clone:',
      '   - run `scripts/g2/lp2b1s11/lp2b1s11_hashcheck.py` and `scripts/g2/lp2b1s11/lp2b1s11_protected.py`, with the backup locations as arguments;',
      '   - confirm that the GO file, run root, receipt root and summary are absent;',
      '   - check that the removable backup drive is attached and stable (connection log) and holds every archive copy.',
      '2. Before activation, under the normal preflight, show the real correct-token refusal (`G2LP2B1S11:HOLD_UNAUTHORIZED`, no writes).',
      '3. Activation commit: add ONLY `matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json`, directly on the approved head. Verify HEAD~1, the committed bytes and the sole changed file independently, also through cmd.exe.',
      '4. Immediately before each MATLAB start, run `scripts/g2/lp2a2/lp2a2_eq_prestart_check.ps1` at its default: at least 8.2 GiB available, no MATLAB process, removable backup drive attached. Then:',
      '   - use one MATLAB R2023a / PDE 3.10 process, under the normal preflight (5 GiB guard unchanged);',
      '   - `g2_lp2a2_eq_memgate` must show at least 7 GiB before the admission and again before the solve;',
      '   - no automatic retry.',
      '5. Run `g2_lp2b1s11_external_run(approvedHead, tok, outDir)` once, with a fresh outDir outside the worktree. In order it performs:',
      '   - the parent/changed-file check;',
      '   - checks that the roots and summary are fresh;',
      '   - the context, token, PDE 3.10 and memory-gate checks;',
      '   - GO validation, then the ledger RECEIPT;',
      '   - exactly one `g2_lp2b1s11_run(\'Run\',true)`;',
      '   - `g2_lp2b1s11_verify` (read-only).',
      '   Never re-run the wrapper after any failure.\n',
      '## 7. Post-revocation protocol (whatever the outcome)\n',
      '1. Run an independent read-only audit beyond the verifier, and the protected-record check after the run (the union must contain the new records only under the S11 roots).',
      '2. Archive the campaign records on two physical devices, with a committed archive record.',
      '3. Revoke the GO in a separate commit that restores the reviewed tree. Show the correct-token refusal afterwards and that the tree equals the approved head apart from the evidence.',
      '4. Known limitation: the one-attempt guard is the local case folder and ledger. Deleting them, or using an independent clone, would defeat it; both are excluded by protocol.\n',
      '## 8. Scientific analysis after an accepted S11 (separately reviewed)\n',
      'The analysis covers:',
      '- how the soft1 amplification evolves from S10, without presupposing a sign or trend;',
      '- absolute G and F_G;',
      '- signed K_I, K_II and mixity;',
      '- the local MTS angle and global heading;',
      '- the lateral offset relative to H;',
      '- distances to all three rings;',
      '- the completed fourth trajectory up to s = 69.4 mm (S9–S11);',
      '- the S12 candidate geometry and guide clearance, for information only.']
out = os.path.join(R, 'docs', 'research', 'G2_LP2B1S11_GO_DECISION_TEMPLATE.md')
open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')
print('template written', sh(out))
