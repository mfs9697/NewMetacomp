# WP3-CAD operational helper: ONE CAD arm after pre_arm.ps1 passed. Pre-start check, hash-bound launch gate, driver + wrapper instantiation
# (exactly the 8 template placeholders), ONE MATLAB session, independent CAD verification, pinned acceptance. Stops on the first failure.
param([Parameter(Mandatory=$true)][string]$Case)
$ErrorActionPreference='Stop';$env:PYTHONDONTWRITEBYTECODE='1'
$X='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_a0_exec';$C="$X\outputs\g2_lp2b2_1_w3\campaign";$K="$C\checks\$Case"
$RJ="$X\matlab\g2\lp2b2w3\G2_LP2B2_1_W3A_READINESS.json";$REL="$C\release\W3A_RELEASE_CAD.json";$CJ="$X\matlab\g2\lp2b2w3\W3_INPUT_CONTRACT.json"
$DIG='1ed92cf5dacf1c6d1ad084c984bc07d8c477999067a159a033e1891d2d1f7097'
$g=Get-Content "$K\PROTECTED_GUARD.json" -Raw | ConvertFrom-Json;$a=Get-Content "$K\ARCHIVES.json" -Raw | ConvertFrom-Json;$p=Get-Content "$K\PINS.json" -Raw | ConvertFrom-Json
if (-not ($g.pass -and $a.pass -and $p.pass -and $g.baseUnionManifestSHA256 -eq $DIG)) { throw "pre-arm safeguards not all PASS for $Case" }
cd $X
powershell -ExecutionPolicy Bypass -File "$X\scripts\g2\lp2a2\lp2a2_eq_prestart_check.ps1" -Out "$K\PRESTART.json"
if ($LASTEXITCODE -ne 0) { [console]::beep(880,300);[console]::beep(660,300); throw "PRESTART refused for $Case (memory)" }
New-Item -ItemType Directory -Force "$C\gates","$C\verdicts","$C\logs","$C\release\drivers" | Out-Null
python -I scripts\g2\lp2b2w3\lp2b2w3a_gates.py launch $X $RJ $REL CAD $Case $C "$K\PROTECTED_GUARD.json" "$C\gates\CAD_$Case.json"
$gate=Get-Content "$C\gates\CAD_$Case.json" -Raw | ConvertFrom-Json; if (-not $gate.pass) { throw "launch gate HOLD for ${Case}: $($gate.failed -join ',')" }
$h=(git rev-parse HEAD);$rs=(Get-FileHash $RJ -Algorithm SHA256).Hash.ToLower();$rl=(Get-FileHash $REL -Algorithm SHA256).Hash.ToLower();$gs=(Get-FileHash "$C\gates\CAD_$Case.json" -Algorithm SHA256).Hash.ToLower()
$drv="$C\release\drivers\s_cad_$Case.m";$wrp="$C\release\drivers\s_wrap_cad_$Case.m"
$t=Get-Content -Raw "$X\matlab\g2\lp2b2w3\s_lp2b2w3a_template.m"
$t=$t.Replace('__HEAD__',$h).Replace('__RSHA__',$rs).Replace('__RELPATH__',$REL).Replace('__RELSHA__',$rl).Replace('__GATEPATH__',"$C\gates\CAD_$Case.json").Replace('__GATESHA__',$gs).Replace('__ARMKIND__','CAD').Replace('__CASE__',$Case)
Set-Content -NoNewline -Encoding ascii $drv $t
$w=(Get-Content -Raw "$C\release\s_wrap_cad_template.m").Replace('__DRIVER__',$drv).Replace('__OUT__',"$K\PROFILE_DETAIL.json"); Set-Content -NoNewline -Encoding ascii $wrp $w
"DRIVER $Case $((Get-FileHash $drv -Algorithm SHA256).Hash.ToLower()) WRAPPER $((Get-FileHash $wrp -Algorithm SHA256).Hash.ToLower()) GATE $gs"
& 'C:\Program Files\Polyspace\R2023a\bin\matlab.exe' -sd "$C\logs" -logfile "$C\logs\s_cad_$Case.log" -batch "run('$wrp')"
"MATLAB rc $LASTEXITCODE"
Get-Content "$C\logs\s_cad_$Case.log" | Select-String 'ARM_CALLS|PROFILE_DETAIL|ERROR|G2_LP2B2W3A_PILOT'
python -P scripts\g2\lp2b2w3\lp2b2w3a_cad_verify.py $X $CJ $Case "$C\cad\$Case" "$C\verdicts\CAD_VERIFY_$Case.json"
python -P scripts\g2\lp2b2w3\lp2b2w3a_accept.py --cad $X $RJ $REL $Case $C "$C\logs\s_cad_$Case.log" "$C\verdicts\CAD_VERIFY_$Case.json" "$K\PROTECTED_GUARD.json" $DIG "$C\verdicts\CAD_$Case.json"
$v=Get-Content "$C\verdicts\CAD_$Case.json" -Raw | ConvertFrom-Json; "ARM_RESULT $Case $($v.verdict) failed=[$($v.failed -join ',')]"
