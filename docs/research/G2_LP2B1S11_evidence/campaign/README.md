# G2-LP2B1-S11-001 campaign evidence (one soft1 S11 admission and solve at 0.40 mm)

Authorization: https://github.com/mfs9697/NewMetacomp/pull/84#issuecomment-7251379465. Approved head `0d80cc1`, GO commit `2b86d4f`, revocation `a9386da`.
Outcome: `STATE_ACCEPTED`, verifier `VERIFIED_ACCEPTED`, independent audit 55/55 `ACCEPTED_INDEPENDENTLY_CONFIRMED`. Stop: `REVIEW_STOP_LP2B1_S11_DEMONSTRATION`.

Text evidence is sanitized: absolute local paths are replaced by placeholders, as recorded in each folder's `SANITIZATION.json`. Binary records (`.mat`, `.f64`) are only in the campaign archive `NewMetacomp_G2_LP2B1S11_Campaign_20261129.zip` (`69ea84ca…`, 167 members, two verified copies). The archive was built before the protected-record adjudication and the final memo, so those two are only in the repository.

| Folder | Content |
|---|---|
| `pre/` | pre-activation checks with the GO absent: archives (14 on both devices), hashcheck 16/16, protected 945, MATLAB correct-token refusal; the refused `PRESTART_01` (6.25 GiB); GO candidate and its derivation from the authorization record; the cmd.exe activation-commit check; reduced records of the authorization comment and the readiness review |
| `campaign/` | the wrapper's precheck and campaign summary (single `g2_lp2b1s11_external_run` call) |
| `records/` | manifests and ATTEMPT.json of the 11 run files and 4 ledger files, the campaign summary |
| `post/` | post-revocation refusal (zero writes), protected check after the campaign and its adjudication (attempt 1 preserved), archive record, archives after the campaign, revocation tree check, the memo as archived |
| `verify/` | read-only verifier after revocation, MATLAB record dump, parent-chain histories (S0–S11, four architectures), the four TERMINAL records (S12 information-only candidates), the independent audit v2 and the crash notes of the two incomplete audit runs |
| `figures/` | Ukrainian figures (PDF + PNG): F_G and its step increments; lateral offset, mixity and MTS angle; trajectories with the four S12 candidates and their 15 mm guide circles |
| `logs/` | every script and MATLAB log of the campaign, closure, audit, figures and publication |

The scientific memorandum is `docs/research/G2_LP2B1S11_DEMONSTRATION_MEMO_UA.md`.
