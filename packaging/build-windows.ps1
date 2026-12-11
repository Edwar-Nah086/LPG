$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
python -m pip install -r requirements.txt "pyinstaller>=6,<7"
if ($LASTEXITCODE -ne 0) { throw "Unable to install build dependencies." }
python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Combat tests failed." }
python -m lpg.metal --output assets/music
if ($LASTEXITCODE -ne 0) { throw "Could not render original soundtrack." }
python run.py --self-test
if ($LASTEXITCODE -ne 0) { throw "Source rendering test failed." }
python -m PyInstaller --clean --noconfirm --onedir --windowed --name LPG --icon assets/lpg.ico --version-file packaging/windows-version.txt --collect-binaries pygame --collect-data pygame --add-data "assets/music:assets/music" run.py
if ($LASTEXITCODE -ne 0) { throw "Could not build LPG." }
$folder = Join-Path $PWD "dist\LPG"
$exe = Join-Path $folder "LPG.exe"
if (-not (Test-Path $exe)) { throw "Executable missing." }
$meta = (Get-Item $exe).VersionInfo
if ($meta.CompanyName -ne "Nah086" -or $meta.ProductVersion -ne "0.4.0") { throw "Invalid author metadata." }
$reportDir=if ($env:RUNNER_TEMP) { $env:RUNNER_TEMP } else { $env:TEMP }
$report=Join-Path $reportDir "lpg-selftest.txt"
$previews=Join-Path $PWD "dist\previews"
New-Item -ItemType Directory -Path $previews -Force | Out-Null
$process=Start-Process -FilePath $exe -ArgumentList "--self-test --report `"$report`" --preview-dir `"$previews`"" -PassThru -Wait
if (Test-Path $report) { Get-Content $report }
if ($process.ExitCode -ne 0 -or -not (Test-Path $report) -or (Get-Content $report -Raw) -notmatch "^PASS:") { throw "Packaged game self-test failed." }
Copy-Item README.md (Join-Path $folder "LEEME.md")
python packaging/collect-licenses.py $folder
if ($LASTEXITCODE -ne 0) { throw "Unable to copy third-party notices." }
$zip=Join-Path $PWD "dist\LPG-Windows-x64.zip"
Compress-Archive -Path $folder -DestinationPath $zip -Force
$h=Get-FileHash -Path $zip -Algorithm SHA256
"$($h.Hash)  LPG-Windows-x64.zip" | Set-Content -Encoding ascii "dist\SHA256SUMS.txt"
Write-Host "LPG built and verified: $zip"

