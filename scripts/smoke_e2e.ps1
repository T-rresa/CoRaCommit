# End-to-end mock-mode smoke test: health -> retrieval -> generation ->
# feedback -> leaderboard. Requires ALLOW_MOCK_LLM=true in .env.
#
#   .\scripts\smoke_e2e.ps1
$ErrorActionPreference = "Stop"

function Get-EnvPort([string]$Name, [int]$Default) {
    if (Test-Path ".env") {
        $line = Get-Content ".env" | Where-Object { $_ -match "^$Name=" } | Select-Object -Last 1
        if ($line) { return [int]($line -replace "^$Name=", "").Trim() }
    }
    return $Default
}

$RetrievalPort = Get-EnvPort "RETRIEVAL_PORT" 8000
$EvaluationPort = Get-EnvPort "EVALUATION_PORT" 8001
$NodeApiPort = Get-EnvPort "NODE_API_PORT" 3001
$Api = "http://127.0.0.1:$NodeApiPort/api"

function Check-Url([string]$Name, [string]$Url) {
    try {
        Invoke-RestMethod -Uri $Url -TimeoutSec 10 | Out-Null
        Write-Host "OK   $Name"
    } catch {
        throw "FAIL $Name  $Url"
    }
}

Write-Host "== health =="
Check-Url "retrieval backend" "http://127.0.0.1:$RetrievalPort/api/health"
Check-Url "evaluation backend" "http://127.0.0.1:$EvaluationPort/api/health"
Check-Url "node api" "$Api/health"

Write-Host "== retrieval =="
$searchBody = @{ diff = "diff --git a/a.txt b/a.txt`n+hello" } | ConvertTo-Json
$search = Invoke-RestMethod -Uri "$Api/similarity-search" -Method Post -ContentType "application/json" -Body $searchBody -TimeoutSec 60
if (-not $search.matches) { throw "FAIL similarity-search returned no matches" }
Write-Host "OK   similarity-search"

Write-Host "== generation (mock) =="
$genBody = @{
    diff = "diff --git a/a.txt b/a.txt`n+hello"
    models = @(@{ name = "mock-model" })
    template = "conventional"
    language = "English"
    format = "conventional"
    mockLLM = $true
} | ConvertTo-Json -Depth 5
$generation = Invoke-RestMethod -Uri "$Api/commit-suggestion" -Method Post -ContentType "application/json" -Body $genBody -TimeoutSec 180
if (-not $generation.suggestions) { throw "FAIL generation returned no suggestions" }
if ($generation.suggestions[0].message -notlike "[MOCK:mock-model]*") { throw "FAIL mock prefix missing" }
Write-Host "OK   generation returned a mock suggestion"

Write-Host "== feedback =="
$feedbackBody = @{
    user_id = "smoke-test"
    models_requested = @(@{ name = "mock-model" })
    candidates = @(@{ model = "mock-model"; message = "[MOCK:mock-model] smoke" })
    selected_model = "mock-model"
    final_message = "[MOCK:mock-model] smoke"
    is_edited = $false
    timestamp = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
    example_ids = @()
    diff = "diff --git a/a.txt b/a.txt`n+hello"
} | ConvertTo-Json -Depth 5
$feedback = Invoke-RestMethod -Uri "$Api/feedback/commit" -Method Post -ContentType "application/json" -Body $feedbackBody -TimeoutSec 30
if (-not $feedback.session_id) { throw "FAIL feedback was not saved" }
Write-Host "OK   feedback saved"

Write-Host "== leaderboard =="
$rankings = Invoke-RestMethod -Uri "$Api/models/ranking" -TimeoutSec 15
if ($null -eq $rankings.rankings) { throw "FAIL leaderboard response" }
Write-Host "OK   leaderboard endpoint responded"

Write-Host ""
Write-Host "Mock-mode end-to-end smoke test passed."