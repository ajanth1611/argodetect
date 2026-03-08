$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$GlobalPython = Get-Command python -ErrorAction SilentlyContinue

if (Test-Path $VenvPython) {
    $PythonExe = $VenvPython
} elseif ($GlobalPython) {
    $PythonExe = $GlobalPython.Source
} else {
    Write-Host "Python not found. Install Python, then run this script again." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    & $PythonExe -m venv .venv
    $PythonExe = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
}

Write-Host "Installing/updating dependencies..." -ForegroundColor Yellow
& $PythonExe -m pip install --upgrade pip
& $PythonExe -m pip install -r requirements.txt

$WaitressExe = Join-Path $ProjectRoot ".venv\Scripts\waitress-serve.exe"

Write-Host "Starting AgroDetect AI on http://127.0.0.1:5000" -ForegroundColor Green
if (Test-Path $WaitressExe) {
    & $WaitressExe --listen=0.0.0.0:5000 backend.app:app
} else {
    & $PythonExe -m flask --app backend.app run --host=0.0.0.0 --port=5000
}
