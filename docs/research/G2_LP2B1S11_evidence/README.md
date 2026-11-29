# G2-LP2-B1-S11 evidence (readiness, then the authorized campaign G2-LP2B1-S11-001)

All text evidence below is sanitized: absolute local paths are replaced by placeholders, as recorded in each folder's `SANITIZATION.json`. Binary records (`.mat`, `.f64`) are only in the readiness archive `NewMetacomp_G2_LP2B1S11_Readiness_20261129.zip` (`e0a9e715…`, 80 members, two verified copies); those of the campaign are only in `NewMetacomp_G2_LP2B1S11_Campaign_20261129.zip` (`69ea84ca…`, 167 members, two verified copies).

| Folder | Content |
|---|---|
| `wp0/` | archive copies of the six relevant and seven inherited archives on both devices; the unchanged S10 protected checker (attempt 1 without a previous output, then against `eef3f63`) and its adjudication |
| `controls/` | pre-registration controls on accepted data, with no mesh generated: block checks (S10 vs S9 both ways, rigid motion, six tampered copies), phase-area checks, the 40-check pipeline on the accepted S10 MESH (attempt 1 had a truncated informative field name) |
| `wp1/records/` | WP0 target, WP1 target (QUALIFIED 40/40) and repeat (DETERMINISTIC) records, plus the two ATTEMPT.json files |
| `wp1/logs/` | WP1 driver calls, MATLAB logs, pre-start resource checks |
| `readiness/wp0_v2`, `readiness/wp0_v3` | target qualification under the real preflight (stage 1 and final) |
| `readiness/tests_v1` | 111/112 (G18b; preserved) |
| `readiness/tests_v2` | 113/113, zero FEM; the contract evidence of the GO template |
| `readiness/replay_v1` | geometry-only admission replay: digests, quality and arrays equal the WP1 qualification |
| `readiness/export_v1` | export index of the raw little-endian arrays (the arrays themselves are in the archive) |
| `readiness/closure` | independent hashcheck 16/16; protected records before and after archiving; archive record |
| `readiness/logs` | stage scripts, MATLAB logs (stage 1 attempt 1 preserved), pre-start checks, publisher, archive-tool derivation |
| `campaign/` | the authorized campaign G2-LP2B1-S11-001 (GO `2b86d4f`, revocation `a9386da`): STATE_ACCEPTED, audit 55/55, archive `69ea84ca…`; see `campaign/README.md` |

Reading order:
1. The preregistration `matlab/g2/lp2b1s11/G2_LP2B1S11_PREREG_v1.json` (commit `55829d5`, before any S11 mesh).
2. `wp1/records`.
3. The policy `matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_POLICY_v1.json`.
4. `readiness/closure`.
5. The decision template `docs/research/G2_LP2B1S11_GO_DECISION_TEMPLATE.md`.
6. The Ukrainian memo `docs/research/G2_LP2B1S11_READINESS_MEMO_UA.md`.
