$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$VenvDirectory = Join-Path $ProjectRoot ".venv"
$VenvPython = Join-Path $VenvDirectory "Scripts\python.exe"
$Requirements = Join-Path $ProjectRoot "requirements.txt"

if (-not (Test-Path $Requirements)) {
    throw "Cannot find requirements.txt in $ProjectRoot"
}

if (-not (Test-Path $VenvPython)) {
    $BootstrapPython = $null
    $PythonCommand = Get-Command python -ErrorAction SilentlyContinue

    if ($PythonCommand) {
        & $PythonCommand.Source -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) {
            $BootstrapPython = $PythonCommand.Source
        }
    }

    if ($BootstrapPython) {
        & $BootstrapPython -m venv $VenvDirectory
    }
    else {
        $PythonLauncher = Get-Command py -ErrorAction SilentlyContinue
        if (-not $PythonLauncher) {
            throw "Python 3.11 or newer is required. Install Python, then run this script again."
        }
        & $PythonLauncher.Source -3.11 -m venv $VenvDirectory
    }

    if ($LASTEXITCODE -ne 0) {
        throw "Failed to create the virtual environment."
    }
}

if (-not (Test-Path $VenvPython)) {
    throw "Virtual environment Python was not created at $VenvPython"
}

$PythonVersion = & $VenvPython -c "import sys; print('%d.%d' % sys.version_info[:2])"
if ($LASTEXITCODE -ne 0 -or [version]$PythonVersion -lt [version]"3.11") {
    throw "The project requires Python 3.11 or newer; found Python $PythonVersion."
}

$RequirementsHash = (Get-FileHash -LiteralPath $Requirements -Algorithm SHA256).Hash
$RequirementsStamp = Join-Path $VenvDirectory "requirements.sha256"
$InstalledHash = ""
if (Test-Path $RequirementsStamp) {
    $InstalledHash = (Get-Content -LiteralPath $RequirementsStamp -Raw).Trim()
}

$Modules = "fastapi,pydantic,uvicorn,numpy,pandas,scipy,reportlab,jinja2,multipart,plotly"
& $VenvPython -c "import importlib.util, sys; modules = '$Modules'.split(','); sys.exit(1 if any(importlib.util.find_spec(name) is None for name in modules) else 0)"
$DependenciesMissing = $LASTEXITCODE -ne 0

if ($DependenciesMissing -or $InstalledHash -ne $RequirementsHash) {
    Write-Host "Installing project dependencies..."
    & $VenvPython -m pip install -r $Requirements
    if ($LASTEXITCODE -ne 0) {
        throw "Dependency installation failed. Check your internet connection and requirements.txt."
    }
    Set-Content -LiteralPath $RequirementsStamp -Value $RequirementsHash
}

$Url = "http://127.0.0.1:8040"
Write-Host "Starting AU-QUASAR at $Url (press Ctrl+C to stop)"
& $VenvPython -m uvicorn app.main:app --host 127.0.0.1 --port 8040 --reload
if ($LASTEXITCODE -ne 0) {
    throw "The local server stopped with an error."
}
