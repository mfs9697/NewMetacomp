# FA02B: compile the figure sources (src/<name>.tex) with XeLaTeX and copy each PDF to ../../figures/<name>.pdf.
# Compatible with Windows PowerShell 5.1 and PowerShell 7. Uses only the committed data tables in data/;
# the data scripts (fa02b_*.py, fa02b_*.m) are needed only to regenerate those tables from the pinned evidence.
#   .\Build-Figures.ps1                 # all figures
#   .\Build-Figures.ps1 -Name sif_S11   # one figure
[CmdletBinding()]
param([string[]]$Name)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot
$src = Join-Path $here 'src'
$build = Join-Path $here 'build'
$dest = Join-Path (Split-Path -Parent (Split-Path -Parent $here)) 'figures'
$null = New-Item -ItemType Directory -Path $build -Force
$xe = (Get-Command xelatex -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$files = @(Get-ChildItem -LiteralPath $src -Filter '*.tex' | Sort-Object Name)
if ($Name) { $files = @($files | Where-Object { $Name -contains $_.BaseName }) }
if ($files.Count -eq 0) { throw 'No figure sources selected.' }
$outDir = $build.Replace('\', '/')
# fixed PDF dates: a rebuild in the same folder gives byte-identical figures; in another folder only the PDF /ID
# and the font-subset tags (derived from the build path by xdvipdfmx) differ, the page content is identical
$oldEpoch = $env:SOURCE_DATE_EPOCH; $oldForce = $env:FORCE_SOURCE_DATE
$env:SOURCE_DATE_EPOCH = '1795996800'   # 2026-11-30 00:00:00 UTC
$env:FORCE_SOURCE_DATE = '1'
Push-Location $src
try {
    foreach ($f in $files) {
        $n = $f.BaseName
        $pdf = Join-Path $build ($n + '.pdf')
        if (Test-Path -LiteralPath $pdf) { Remove-Item -LiteralPath $pdf -Force }
        Write-Host "XeLaTeX $n"
        & $xe '-interaction=batchmode' '-halt-on-error' '-no-shell-escape' "-output-directory=$outDir" $f.Name | Out-Null
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $pdf)) { throw "XeLaTeX failed for $n. See build/$n.log" }
        $log = Join-Path $build ($n + '.log')
        $bad = Select-String -LiteralPath $log -Pattern 'Missing character', 'Overfull \\hbox'
        if ($bad) { throw "Missing glyph or overfull box in $n. See build/$n.log" }
        Copy-Item -LiteralPath $pdf -Destination (Join-Path $dest ($n + '.pdf')) -Force
    }
} finally {
    Pop-Location
    $env:SOURCE_DATE_EPOCH = $oldEpoch; $env:FORCE_SOURCE_DATE = $oldForce
}
Write-Host "SUCCESS: $($files.Count) figure(s) written to $dest"
