param([Parameter(Mandatory=$true)][string]$Case, [string]$Previous = '')
# LP2-B2.1-WP2-R2 post-candidate sequence (manifest 'afterEachCandidate'): independent audit -> protected check -> acceptance record.
$X='<repo>'; $S='<scratch>\lp2b2'
$W='<worktree>'; $BK='<backup>'; $O="$X\outputs\g2_lp2b2_1_v2\pilot_v2b"
python -P "$W\scripts\g2\lp2b2v2\lp2b2v2_pilot_audit.py" "$O\${Case}_export" "$O\$Case\ATTEMPT.json" "$X\outputs\g2_lp2b2_1_v1\wp0_freeze_v1" $Case "$S\r2\AUDIT_$Case.json" 2>&1 | Select-Object -Last 3
python -I "$X\scripts\g2\lp2b2v2b\lp2b2v2b_protected.py" $X "$S\r2\PILOT_PROTECTED_after_$Case.json" $BK 'D:\' --readiness "$X\matlab\g2\lp2b2v2b\G2_LP2B2_1_V2B_READINESS.json" --previous "$S\r2\PILOT_PROTECTED_PRE.json" | Select-Object -Last 1
$a = @("$W\scripts\g2\lp2b2v2b\lp2b2v2b_pilot_accept.py", $X, $Case, "$S\r2\AUDIT_$Case.json", "$S\r2\PILOT_PROTECTED_after_$Case.json", "$S\r2\s_run_pilot_$Case.log", "$S\r2\ACCEPT_$Case.json")
if ($Previous -ne '') { $a += '--previous'; $a += "$S\r2\ACCEPT_$Previous.json" }
python -I @a
