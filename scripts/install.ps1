<#
.SYNOPSIS
Install the local MCP server in a dedicated virtual environment.
.PARAMETER Python
Python 3.12 executable name or full path.
.PARAMETER Bridge
Install a new user hook after closing Olex2. Existing hooks are protected.
.PARAMETER Site
Path to the Olex2 user site-packages folder for a specific profile.
.EXAMPLE
.\scripts\install.ps1 -Bridge -Site 'D:\Profile\site-packages'
#>
param([string]$Python='python',[switch]$Bridge,[string]$Site)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$envPath=Join-Path $root '.venv'
if(Test-Path -LiteralPath $envPath){throw 'Existing .venv. Use a fresh checkout.'}
& $Python -m venv $envPath
if($LASTEXITCODE){throw 'Python venv failed'}
$exe=Join-Path $envPath 'Scripts\python.exe'
Set-Content -LiteralPath "$envPath\.olex2-install" -Value 'olex2-mcp'
$oldTemp=$env:TEMP
try {
$env:TEMP=$envPath
& $exe -m pip install --no-cache-dir 'setuptools>=77' wheel
if($LASTEXITCODE){throw 'Build prerequisites failed'}
& $exe -m pip install --no-cache-dir --no-build-isolation $root
if($LASTEXITCODE){throw 'Installation failed'}
} finally { $env:TEMP=$oldTemp }
& $exe -m pip check
if($LASTEXITCODE){throw 'Dependency check failed'}
& $exe -X utf8 -c 'from olex2_mcp.paths import state; print(state())'
if($LASTEXITCODE){throw 'State initialization failed'}
if($Bridge){
    & $exe -X utf8 "$PSScriptRoot\hook.py" install "$Site"
    if($LASTEXITCODE){throw 'Bridge skipped. Server installed.'}
}
Write-Output "Client command = $exe"
