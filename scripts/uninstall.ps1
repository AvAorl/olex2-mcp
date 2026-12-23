$ErrorActionPreference='Stop'
$envPath=Join-Path (Split-Path $PSScriptRoot) '.venv'
if((Get-Item -LiteralPath $envPath).Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Linked environment'}
if((Get-Content -LiteralPath "$envPath\.olex2-install" -Raw).Trim() -ne 'olex2-mcp'){throw 'Unmanaged environment'}
if(Test-Path -LiteralPath "$envPath\.hook.json"){
    & "$envPath\Scripts\python.exe" -X utf8 "$PSScriptRoot\hook.py" remove
    if($LASTEXITCODE){throw 'Check the hook before uninstalling'}
}
Remove-Item -LiteralPath $envPath -Recurse -Force
Write-Output 'Removed local environment. Private data and client configuration retained.'
