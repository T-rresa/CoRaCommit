$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

& "$Root/scripts/package_extension.ps1"

$Bundle = Join-Path $Root "release/coracommit-2.1.0-bundle.zip"
if (Test-Path $Bundle) { Remove-Item $Bundle -Force }

$Items = @(
    "release/coracommit-2.1.0.vsix",
    "docker-compose.deploy.yml",
    "docker-compose.release.yml",
    ".env.deploy.example",
    "README.md",
    "DEPLOY.md",
    "LICENSE",
    "docs",
    "scripts",
    "resource_demo",
    "experiment/README.md",
    "experiment/requirements.txt",
    "experiment/results/p2_495",
    "experiment/configs/score_config.json"
) | ForEach-Object { Join-Path $Root $_ }

$PlanDoc = Join-Path $Root "docs/PACKAGING_AND_DOCS_PLAN.md"
$Hidden = $false
if (Test-Path $PlanDoc) {
    Move-Item $PlanDoc "$PlanDoc.tmp" -Force
    $Hidden = $true
}
try {
    Compress-Archive -Path $Items -DestinationPath $Bundle -Force
}
finally {
    if ($Hidden) { Move-Item "$PlanDoc.tmp" $PlanDoc -Force }
}

$Vsix = Join-Path $Root "release/coracommit-2.1.0.vsix"
Get-FileHash $Vsix -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower()) *$(Split-Path -Leaf $Vsix)" } |
    Set-Content (Join-Path $Root "release/checksums.txt")
Get-FileHash $Bundle -Algorithm SHA256 | ForEach-Object { "$($_.Hash.ToLower()) *$(Split-Path -Leaf $Bundle)" } |
    Add-Content (Join-Path $Root "release/checksums.txt")

Write-Host "Release bundle: $Bundle"
Get-Content (Join-Path $Root "release/checksums.txt")