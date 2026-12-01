# Sequencing only: for each remaining case in the authorized order, run the pinned pre_arm.ps1 then run_arm.ps1 unchanged;
# global stop on the first thrown error or any verdict other than W3A_CAD_PASS.
$ErrorActionPreference='Stop'
$OPS='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_wt_b2_1\docs\research\G2_LP2B2_1_evidence\w3cad\ops'
$C='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_a0_exec\outputs\g2_lp2b2_1_w3\campaign'
foreach ($cs in @('stiff13','soft2','soft1')) {
  "=== ARM $cs start $(Get-Date -Format o)"
  powershell -ExecutionPolicy Bypass -File "$OPS\pre_arm.ps1" -Case $cs
  if ($LASTEXITCODE -ne 0) { "CHAIN_STOP pre_arm $cs rc $LASTEXITCODE"; exit 2 }
  powershell -ExecutionPolicy Bypass -File "$OPS\run_arm.ps1" -Case $cs
  if ($LASTEXITCODE -ne 0) { "CHAIN_STOP run_arm $cs rc $LASTEXITCODE"; exit 3 }
  $vf="$C\verdicts\CAD_$cs.json"
  if (-not (Test-Path $vf)) { "CHAIN_STOP no verdict $cs"; exit 4 }
  $v=Get-Content $vf -Raw | ConvertFrom-Json
  if ($v.verdict -ne 'W3A_CAD_PASS') { "CHAIN_STOP verdict $cs $($v.verdict)"; exit 5 }
  "=== ARM $cs end $(Get-Date -Format o) $($v.verdict)"
}
"CHAIN_DONE"
