# G2-LP2-B1-S11 — one soft1 S11 admission and solve at 0.40 mm: authorization decision record (TEMPLATE, NOT A GO)

Prepared under https://github.com/mfs9697/NewMetacomp/issues/83 (draft PR #84, stacked on #82). **Only the principal investigator may complete this record, in a separate PR comment after an independent exact-head readiness review, and decide `GO_LP2B1_S11` or `HOLD_LP2B1_S11`.** No GO file exists.

Refusals that apply without a valid GO, each before any folder, mesh or solve:
- `g2_lp2b1s11_run('Run',true,...)` without the GO file refuses with `G2LP2B1S11:HOLD_UNAUTHORIZED`.
- A physical call without the normal preflight refuses with `G2LP2B1S11:HOLD_PREFLIGHT_REQUIRED`.
- A physical call that does not come through `g2_lp2b1s11_external_run` refuses with `G2LP2B1S11:HOLD_NO_RECEIPT`.
- An existing soft1 case folder or ledger admission refuses with `G2LP2B1S11:HOLD_ONE_ATTEMPT`.
- Any change to a pinned source, policy, parent, WP1 qualification or S10 campaign evidence file changes the token or fails the context closed (`G2LP2B1S11:HOLD_SOURCE`).

All earlier authorizations (LP2-A3, LP2-B1-EQ, LP2-B1-S10) are consumed and revoked and cannot authorize this campaign. A `GO_LP2B1_S11` would NOT authorize any S12 mesh, admission or solve, any other spacing, or LP2-B2.

## 1. Pins

| Field | Value |
|---|---|
| source commit of the evidence | 2929f4bd1499dec017f31a5a43104cc2055b3eb2 |
| policy `matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json` | `8f31da2682093282cc17347deea0f4ad194670758d4e61fc87a5629878a278fa` |
| WP1 preregistration `matlab/g2/lp2b1s11/G2_LP2B1S11_PREREG_v1.json` | `166c58e6b02f943b6916ba2ebc6e5c4db0356e53129b8b5beadd12935ef158e2` |
| `g2SourceSHA256` | `7e5683703bd104547ef5d013aa0253ad2819b59dc58693957e2d04b4707f0947` |
| `lp2SourceSHA256` | `357dfdcdb576d2866b9d1b41a14265300a14c30700d6475f995881041ba822ca` |
| `lp2a2SourceSHA256` | `f1d7e4d67b91968e16ebaead13be86667c7776ce48971ed5206c7f136fae7afd` |
| `lp2a3SourceSHA256` | `fa3bcecfa9cd3044253d5a72253e2058bccd044d32345f51650dcd775f42e002` |
| `lp2b1SourceSHA256` | `9c7a1260e3bde5b59e1d93c47bc99cc4d7b89f9b0cc6e874572fb378f1717bee` |
| `lp2b1eqSourceSHA256` | `74a0edd827daca5714a1347705abc1429a7a573116ad3c438f9e5a1c12dfbf1f` |
| `closureSourceSHA256` | `76614f269810c6970544bca0c1c0f84ebf9131935554ebd75e57e24f819f65f7` |
| `lp2b1s10SourceSHA256` | `d544fcfde1cfaa1e7118e0c5959551bdddb1cd477739bcf55376c45fe8388ab9` |
| `lp2b1s11SourceSHA256` | `f8e4af867c0ff7001276e851f705a58c5fd96eebc7a82c7d90ed0cae670f3f6b` |
| `lp2b1s11CampaignSourceSHA256` | `b3d2e65b0ce3c6cb30edda1c3636145520086f48e972113db02296a98c9c667a` |
| sole parent: accepted soft1 S10 of G2-LP2B1-S10-001: STATE / MESH / PHASE / SOLUTION | `58705b2db430caf5eb98224153445da131a9a2af8a3622373a72b5a9f5cb50f3` / `25de8c89aa60f0e6845540abfccf9e5e537accf0c7d7022404d401564264e481` / `7e857c7257541438e35e29aff3606f33d9c1b7842ea511790b92cb9eecfcd30f` / `143f37175121af8633791f736b7b74ea700052800529b925b00899f8fb6091f4` |
| S10 TERMINAL / ADMIT / RECEIPT | `c27e75ed6d896a8158b37a40ffcd96936a62a334e3b82d2c87afec113e4eefef` / `477378641d525a59085e3f62769976d3eeb23813c9ac42f2f2a1c6b7b770d14a` / `8d3073771c62e498f002c318120305ee6f7f30469ce6b7767edcbb8052d27b47` |
| target: soft1 S11, mask 100, ratio 0.5, s = 69.4 mm, tip (mm) | `116.16893588019792, 66.71972087185763` (signed-MTS forecast of the accepted S10, bitwise = S10 TERMINAL candidate) |
| parent signed MTS / parent heading | `-1.8166691157234713` deg / `63.88801331915678` deg |
| guide-to-ring gaps | `2.3160371043270764`, `30.92049341118289`, `76.77022095949738` mm (>= 1 mm required) |
| ring-1 distance: nominal circle / actual polygon | `17.316037104327076` mm / `17.316493911489047` mm |
| WP1 qualified 0.40 mm canonical digest / metadata digest / arrays file | `74f80a50d9b174854745419a38302ca38b1071e2f8440bdc15129fb3730fb69f` / `54b202dd67dd76ee4b700d6b544af62572ad7153a6c2f941820a2f2fc74b9562` / `3b444ba318aa390c8225f3f2fb13b211ddd5ea1a1699355755e94609fb87c33f` |
| expected T3 / minimum angle / maximum neighbour ratio | 30561 / `23.247398698222614` deg / `1.7641171511502325` (limits 20 deg / 1.8 / 40000 unchanged) |
| S10 campaign archive | `78a17e5bce134ac14ea5babb1facb3c08ee424da3221bb78c1b081472ceae966` |
| zero-FEM test evidence (committed, sanitized) `docs/research/G2_LP2B1S11_evidence/readiness/tests_v2/LP2B1S11_TESTS.json` | `acccbbf026e64c2795e95a474cdfadc9438867dc1b11e6eed04cc6df0337d1f7` (113/113, `physicalSolves` 0) |
| independent hashcheck `docs/research/G2_LP2B1S11_evidence/readiness/closure/LP2B1S11_HASHCHECK_v1.json` | `45306351304d7f28a8b6f690d356b9c78d9aa42d54b084fcf235fbafe1a48e78` (PASS, 16/16) |
| protected records `docs/research/G2_LP2B1S11_evidence/readiness/closure/LP2B1S11_PROTECTED_AFTER.json` | `f2440ff00d5a1b8e950149659d901d9d1d441394c618afe167338bad5fc8bb40` (PASS; unique union 945 = 918 + 16 + 11 new S11 pins; manifest `fdeb3831d07191f9…`) |
| token | `G2LP2B1S11\|policy=8f31da2682093282cc17347deea0f4ad194670758d4e61fc87a5629878a278fa\|g2source=7e5683703bd104547ef5d013aa0253ad2819b59dc58693957e2d04b4707f0947\|lp2source=357dfdcdb576d2866b9d1b41a14265300a14c30700d6475f995881041ba822ca\|lp2a2source=f1d7e4d67b91968e16ebaead13be86667c7776ce48971ed5206c7f136fae7afd\|lp2a3source=fa3bcecfa9cd3044253d5a72253e2058bccd044d32345f51650dcd775f42e002\|lp2b1source=9c7a1260e3bde5b59e1d93c47bc99cc4d7b89f9b0cc6e874572fb378f1717bee\|lp2b1eqsource=74a0edd827daca5714a1347705abc1429a7a573116ad3c438f9e5a1c12dfbf1f\|closure=76614f269810c6970544bca0c1c0f84ebf9131935554ebd75e57e24f819f65f7\|lp2b1s10source=d544fcfde1cfaa1e7118e0c5959551bdddb1cd477739bcf55376c45fe8388ab9\|lp2b1s11source=f8e4af867c0ff7001276e851f705a58c5fd96eebc7a82c7d90ed0cae670f3f6b\|campaignsource=b3d2e65b0ce3c6cb30edda1c3636145520086f48e972113db02296a98c9c667a\|parent=1d0a8e23de1932e246bd02824a9bdd0a210f54ef384f8d77acfaf12d7086ed22\|qualification=c5e484c07ab8c9bfdf2cdf70737ecf3f9bb3ea038f27a619f3dea5af96c2464f\|s10campaign=76a082d123e9a058d5f6c20c20415400bbeae2c1e569bb93b88373bbe5ac75c9\|case=soft1\|state=S11\|admissions=1\|seed=0.40\|campaign=G2-LP2B1-S11-001\|run=run_lp2b1_s11_v1` |
| GO file path (fixed) | `matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json` |
| campaign / scope / run | `G2-LP2B1-S11-001` / `LP2B1_S11_SOFT1_SINGLE_STATE_0p40` / `run_lp2b1_s11_v1` |
| run root / receipt (ledger) root / summary (fresh; must not exist) | `outputs/g2_lp2b1_s11_v1/run_lp2b1_s11_v1` / `outputs/g2_lp2b1_s11_receipts/G2-LP2B1-S11-001` / `outputs/LP2B1S11_CAMPAIGN.json` |

## 2. Decision record (investigator completes; the JSON below is inside Markdown and its placeholders are rejected)

```json
{
 "decision": "<INVESTIGATOR ONLY: GO_LP2B1_S11, or do not create the file (HOLD_LP2B1_S11)>",
 "decisionUrl": "<INVESTIGATOR ONLY: https://github.com/mfs9697/NewMetacomp/pull/<n>#issuecomment-<n> (or issues/<n>, or #pullrequestreview-<n>)>",
 "approvedHead": "<INVESTIGATOR ONLY: full 40-character reviewed head; the activation commit must add ONLY this GO file directly on it>",
 "token": "G2LP2B1S11|policy=8f31da2682093282cc17347deea0f4ad194670758d4e61fc87a5629878a278fa|g2source=7e5683703bd104547ef5d013aa0253ad2819b59dc58693957e2d04b4707f0947|lp2source=357dfdcdb576d2866b9d1b41a14265300a14c30700d6475f995881041ba822ca|lp2a2source=f1d7e4d67b91968e16ebaead13be86667c7776ce48971ed5206c7f136fae7afd|lp2a3source=fa3bcecfa9cd3044253d5a72253e2058bccd044d32345f51650dcd775f42e002|lp2b1source=9c7a1260e3bde5b59e1d93c47bc99cc4d7b89f9b0cc6e874572fb378f1717bee|lp2b1eqsource=74a0edd827daca5714a1347705abc1429a7a573116ad3c438f9e5a1c12dfbf1f|closure=76614f269810c6970544bca0c1c0f84ebf9131935554ebd75e57e24f819f65f7|lp2b1s10source=d544fcfde1cfaa1e7118e0c5959551bdddb1cd477739bcf55376c45fe8388ab9|lp2b1s11source=f8e4af867c0ff7001276e851f705a58c5fd96eebc7a82c7d90ed0cae670f3f6b|campaignsource=b3d2e65b0ce3c6cb30edda1c3636145520086f48e972113db02296a98c9c667a|parent=1d0a8e23de1932e246bd02824a9bdd0a210f54ef384f8d77acfaf12d7086ed22|qualification=c5e484c07ab8c9bfdf2cdf70737ecf3f9bb3ea038f27a619f3dea5af96c2464f|s10campaign=76a082d123e9a058d5f6c20c20415400bbeae2c1e569bb93b88373bbe5ac75c9|case=soft1|state=S11|admissions=1|seed=0.40|campaign=G2-LP2B1-S11-001|run=run_lp2b1_s11_v1",
 "campaignId": "G2-LP2B1-S11-001",
 "campaignScope": "LP2B1_S11_SOFT1_SINGLE_STATE_0p40",
 "runName": "run_lp2b1_s11_v1",
 "target": "soft1-S11",
 "admissions": 1,
 "physicalSolves": 1,
 "attemptsPerSolve": 1,
 "seedSpacing_mm": 0.4,
 "contractEvidenceFile": "docs/research/G2_LP2B1S11_evidence/readiness/tests_v2/LP2B1S11_TESTS.json",
 "contractEvidenceSHA256": "acccbbf026e64c2795e95a474cdfadc9438867dc1b11e6eed04cc6df0337d1f7"
}
```

## 3. What a GO_LP2B1_S11 would authorize, and what it would not

| Authorized | Not authorized |
|---|---|
| Exactly ONE admission and ONE physical solve: soft1 S11, continuing the accepted soft1 S10 STATE of G2-LP2B1-S10-001. The mesh is the 0.40 mm mesh whose canonical digest, metadata digest and 14 arrays equal the WP1 qualification. There is no same-geometry baseline; the accepted S10 MESH serves only as a rigid-motion reference in the local tip frame. Original BVP, materials, the unchanged solver and its 16 gates. A new STATE only if every acceptance gate passes. A TERMINAL `CAMPAIGN_LIMIT_REACHED` with an S12 candidate for information only | Any S12 mesh, admission or solve; any retry, resumption or fallback; another spacing; a same-geometry baseline or reference-equivalence experiment; any alteration of a historical record; LP2-B2; merges |
| A local HOLD (mesh, clearance, gates, MTS) preserves the partial records and ends the campaign | Any claim of arrest, interface encounter, general numerical accuracy or convergence |

## 4. Acceptance (fixed before any solve)

1. target qualification (accepted S10 parent pins/links/identity, independent signed MTS, forecast tip bitwise = pin = S10 TERMINAL candidate, guide gaps and ring distances bitwise = pins, nominal clearance and 1 mm guard MATRIX_ADVANCE)
2. pre-admission 7 GiB memory gate, then g2_lp1_admit_state (5 GiB guard, no partial-state retry) with the campaign ledger ADMIT (exactly one, key soft1_S11)
3. g2_lp2b1s11_admit PASS (WP1 attempt 40/40, canonical and metadata = WP1 pins, 14 arrays = WP1 qualification, pairing 10/10, audit 34/34, four-mask phase audit, 76 chords, protected block 16/16, phase areas, 57 near-tip stations) and expected T3/min angle/max ratio exactly
4. actual-polygon clearance on the 0.40 mm clearance geometry and the 1 mm guide-to-every-ring guard: MATRIX_ADVANCE (as LP2-A3 computeState)
5. 7 GiB and 5 GiB memory gates before the solve
6. all 16 g2_m4b_sif_partial gates (K.pass)
7. KI > 0 and admissible tensile MTS root (status OK, stationarity <= 1e-12)
8. kink admissibility recorded (as LP2-A3)
9. STATE written only after all of the above; TERMINAL with the S12 forecast for information only

S11 has no same-geometry baseline. Its mesh was qualified prospectively by the committed WP1 preregistration: 40 checks, a deterministic repeat, and pins written after WP1. This is geometric qualification only. It is not a proof of numerical equivalence or convergence of the S11 solution.

## 5. Pre-GO protocol (investigator review)

1. Review the exact head of draft PR #84. Check that:
   - the WP1 preregistration commit (`55829d5`) predates every S11 mesh;
   - WP1 shows QUALIFIED 40/40 and DETERMINISTIC;
   - the zero-FEM tests, the hashcheck and the protected check pass at the reviewed head;
   - the readiness archive is present on two physical devices.
2. Decide in a separate PR comment, and give its URL in the GO record. A HOLD decision needs no file.

## 6. Execution protocol after a GO

1. At the approved head, in the single clean execution clone:
   - run `scripts/g2/lp2b1s11/lp2b1s11_hashcheck.py` and `scripts/g2/lp2b1s11/lp2b1s11_protected.py`, with the backup locations as arguments;
   - confirm that the GO file, run root, receipt root and summary are absent;
   - check that the removable backup drive is attached and stable (connection log) and holds every archive copy.
2. Before activation, under the normal preflight, show the real correct-token refusal (`G2LP2B1S11:HOLD_UNAUTHORIZED`, no writes).
3. Activation commit: add ONLY `matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json`, directly on the approved head. Verify HEAD~1, the committed bytes and the sole changed file independently, also through cmd.exe.
4. Immediately before each MATLAB start, run `scripts/g2/lp2a2/lp2a2_eq_prestart_check.ps1` at its default: at least 8.2 GiB available, no MATLAB process, removable backup drive attached. Then:
   - use one MATLAB R2023a / PDE 3.10 process, under the normal preflight (5 GiB guard unchanged);
   - `g2_lp2a2_eq_memgate` must show at least 7 GiB before the admission and again before the solve;
   - no automatic retry.
5. Run `g2_lp2b1s11_external_run(approvedHead, tok, outDir)` once, with a fresh outDir outside the worktree. In order it performs:
   - the parent/changed-file check;
   - checks that the roots and summary are fresh;
   - the context, token, PDE 3.10 and memory-gate checks;
   - GO validation, then the ledger RECEIPT;
   - exactly one `g2_lp2b1s11_run('Run',true)`;
   - `g2_lp2b1s11_verify` (read-only).
   Never re-run the wrapper after any failure.

## 7. Post-revocation protocol (whatever the outcome)

1. Run an independent read-only audit beyond the verifier, and the protected-record check after the run (the union must contain the new records only under the S11 roots).
2. Archive the campaign records on two physical devices, with a committed archive record.
3. Revoke the GO in a separate commit that restores the reviewed tree. Show the correct-token refusal afterwards and that the tree equals the approved head apart from the evidence.
4. Known limitation: the one-attempt guard is the local case folder and ledger. Deleting them, or using an independent clone, would defeat it; both are excluded by protocol.

## 8. Scientific analysis after an accepted S11 (separately reviewed)

The analysis covers:
- how the soft1 amplification evolves from S10, without presupposing a sign or trend;
- absolute G and F_G;
- signed K_I, K_II and mixity;
- the local MTS angle and global heading;
- the lateral offset relative to H;
- distances to all three rings;
- the completed fourth trajectory up to s = 69.4 mm (S9–S11);
- the S12 candidate geometry and guide clearance, for information only.
