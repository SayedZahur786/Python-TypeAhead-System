param(
    [Parameter(Position=0)]
    [ValidateSet("setup", "run", "test", "validate", "performance")]
    [string]$Command = "setup"
)

$Root = $PSScriptRoot
$Venv = Join-Path $Root ".venv"
$Py = Join-Path $Venv "Scripts\python.exe"
$Pip = Join-Path $Venv "Scripts\pip.exe"

function Setup {
    python -m venv $Venv
    & $Pip install -r (Join-Path $Root "backend\requirements.txt")
    Push-Location (Join-Path $Root "frontend")
    npm install
    Pop-Location
    & $Py (Join-Path $Root "scripts\generate_dataset.py")
    & $Py (Join-Path $Root "scripts\load_database.py")
    & $Py (Join-Path $Root "scripts\generate_dataset_report.py")
    & $Py (Join-Path $Root "scripts\generate_batch_report.py")
    & $Py (Join-Path $Root "scripts\generate_hash_report.py")
    & $Py (Join-Path $Root "scripts\generate_trending_report.py")
    Write-Host "Setup complete."
}

function Run {
    Start-Process -FilePath $Py -ArgumentList "-m","uvicorn","app.main:app","--host","0.0.0.0","--port","8000","--app-dir",(Join-Path $Root "backend") -NoNewWindow
    Push-Location (Join-Path $Root "frontend")
    npm run dev
    Pop-Location
}

function Test-All {
    Push-Location (Join-Path $Root "backend")
    & $Py -m pytest tests/ -v
    Pop-Location
    Push-Location (Join-Path $Root "frontend")
    npm test
    Pop-Location
}

switch ($Command) {
    "setup" { Setup }
    "run" { Run }
    "test" { Test-All }
    "validate" { & $Py (Join-Path $Root "scripts\validate_project.py") }
    "performance" { & $Py (Join-Path $Root "scripts\performance_test.py") }
}
