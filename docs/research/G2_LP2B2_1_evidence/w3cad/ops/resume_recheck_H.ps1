# Resume recheck for arm H after the preserved prestart refusal (checks\H\PRESTART_REFUSED_ram5p78.json).
# Identical commands to the pinned ops\pre_arm.ps1 (5d0a6165...), only the output folder differs: checks\H_resume1
# (checks\H is a historical record and is not modified).
$ErrorActionPreference='Stop';$env:PYTHONDONTWRITEBYTECODE='1'
$X='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_a0_exec';$C="$X\outputs\g2_lp2b2_1_w3\campaign";$K="$C\checks\H_resume1";$BK='C:\Users\Mikhailo\Documents\NewMetacomp_LP1_archive_backup'
$OPS='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_wt_b2_1\docs\research\G2_LP2B2_1_evidence\w3cad\ops'
if (Test-Path $K) { throw "checks folder exists: $K" }; New-Item -ItemType Directory $K | Out-Null; cd $X
python -I scripts\g2\lp2b2w3\lp2b2w3_archives.py $X $BK 'D:\' "$K\ARCHIVES.json" NewMetacomp_G2_LP2B2_1_WP3Prep_20261201.zip=8f2dc0cd2e6dd53b738f5bbcb3f5f6b724aa70dccc8e2a6fe38d1385e67e4149 NewMetacomp_G2_LP2B2_1_WP3ReleaseGuards_20261201.zip=83e5e7488456a6dc8093896a3bca7f3069f0be552e54909902fa30fc534b219e
python -I "$OPS\pins_check.py" $X "$K\PINS.json"
python -I scripts\g2\lp2b2w3\lp2b2w3a_protected.py guard $X "\\?\$K\PROTECTED_GUARD.json" $BK 'D:\' 309dcd462a02d4d7617f64c29654ec213379b8fa "$X\docs\research\G2_LP2B2_1_evidence\w3a\final\W3A_ARCHIVE_RECORD.json"
$a=Get-Content "$K\ARCHIVES.json" -Raw | ConvertFrom-Json;$p=Get-Content "$K\PINS.json" -Raw | ConvertFrom-Json;$g=Get-Content "$K\PROTECTED_GUARD.json" -Raw | ConvertFrom-Json
"RECHECK H archives=$($a.pass) pins=$($p.pass) guard=$($g.pass) base=$($g.baseUnionFiles) $($g.baseUnionManifestSHA256) campaignFiles=$($g.campaignFiles)"
