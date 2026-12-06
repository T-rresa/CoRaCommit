# Materialize the experiment inputs referenced by docs/REPRODUCE.md from the
# tracked files under experiment/results/p2_495/.
#
#   .\scripts\prepare_repro.ps1
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$Src = Join-Path $Root "experiment\results\p2_495"
$Leak = Join-Path $Root "experiment\outputs\leakage"
$Plugin = Join-Path $Root "experiment\outputs\plugin_comparison"

New-Item -ItemType Directory -Force -Path $Leak, $Plugin | Out-Null

foreach ($f in @("leakage_test_495.jsonl", "p2_tool_495_5ex.jsonl", "p2_tool_495_noretrieval.jsonl")) {
    $srcFile = Join-Path $Src $f
    if (-not (Test-Path $srcFile)) { throw "Missing tracked input: $srcFile" }
    Copy-Item $srcFile (Join-Path $Leak $f) -Force
}

$gz = Join-Path $Src "top5_p2_strict_495.jsonl.gz"
if (-not (Test-Path $gz)) { throw "Missing tracked input: $gz" }
& tar -xzf $gz -C $Leak
if ($LASTEXITCODE -ne 0) { throw "Failed to extract $gz" }

Copy-Item (Join-Path $Src "merged_aligned_945_scored_hf.jsonl") `
          (Join-Path $Plugin "merged_aligned_945_scored_hf.jsonl") -Force

$files = @(
    (Join-Path $Leak "leakage_test_495.jsonl"),
    (Join-Path $Leak "top5_p2_strict_495.jsonl"),
    (Join-Path $Leak "p2_tool_495_5ex.jsonl"),
    (Join-Path $Leak "p2_tool_495_noretrieval.jsonl"),
    (Join-Path $Plugin "merged_aligned_945_scored_hf.jsonl")
)
foreach ($f in $files) {
    $lines = (Get-Content $f | Measure-Object -Line).Lines
    Write-Host ("{0,-72} {1} lines" -f $f.Substring($Root.Length + 1), $lines)
}

Write-Host ""
Write-Host "Inputs prepared. Next:"
Write-Host "  conda activate coracommit_env"
Write-Host "  python experiment/scripts/score_p2_test_plugins_coracmg.py"
Write-Host "  python experiment/scripts/score_p2_ablation_coracmg.py"