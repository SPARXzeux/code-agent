$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
py -3 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw "Python 3 installation required on BUILD machine only." }
$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
& $python -m pip install -r requirements-build.txt
if ($LASTEXITCODE -ne 0) { throw "Build dependencies failed." }
& $python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Tests failed." }
& $python -m PyInstaller --noconfirm --clean --onefile --windowed --name ArchitectureCodeAgent desktop.py
if ($LASTEXITCODE -ne 0) { throw "Desktop build failed." }
Write-Host "Windows executable: dist\ArchitectureCodeAgent.exe"
