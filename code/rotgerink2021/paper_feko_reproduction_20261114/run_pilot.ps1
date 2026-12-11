$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/rotgerink_paper_feko_20261114'
Set-Location -LiteralPath $taskRoot
if(Test-Path -LiteralPath './pilot_run.log'){throw 'Pilot already launched'}
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u campaign.py prepare *> './prepare.log'
Get-Content -LiteralPath './prepare.log'
if($LASTEXITCODE -ne 0){exit $LASTEXITCODE}
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u campaign.py pilot *> './pilot_run.log'
Get-Content -LiteralPath './pilot_run.log'
exit $LASTEXITCODE
