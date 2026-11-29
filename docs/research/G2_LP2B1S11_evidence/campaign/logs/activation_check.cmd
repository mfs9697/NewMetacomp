@echo off
rem Independent Windows (cmd.exe) check of the activation commit: HEAD, HEAD~1, sole changed path, committed bytes.
cd /d <repo>
echo HEAD:
git rev-parse HEAD
echo HEAD~1:
git rev-parse HEAD~1
echo CHANGED:
git diff --name-only 0d80cc17a7f6f717676c2d99006fce14f8388bae HEAD
echo DIFFSTAT:
git diff --stat 0d80cc17a7f6f717676c2d99006fce14f8388bae HEAD
echo COMMITTED_BLOB:
git rev-parse HEAD:matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json
echo WORKTREE_BLOB:
git hash-object matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json
echo CANDIDATE_BLOB:
git hash-object <scratch>\lp2b1s11run\pre\GO_candidate.json
echo COMMITTED_SHA256:
git show HEAD:matlab/g2/lp2b1s11/campaign/G2_LP2B1S11_GO.json > %TEMP%\s11_go_committed.json
certutil -hashfile %TEMP%\s11_go_committed.json SHA256
del %TEMP%\s11_go_committed.json
certutil -hashfile <scratch>\lp2b1s11run\pre\GO_candidate.json SHA256
echo STATUS:
git status --porcelain --untracked-files=all
echo END
