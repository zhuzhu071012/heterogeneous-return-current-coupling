$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'F:/CodexResearch/rotgerink_paper_feko_20261114'
if(Test-Path -LiteralPath './attempt3_run.log'){throw 'Attempt3 already launched'}
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u run_attempt3.py *> './attempt3_run.log'
Get-Content -LiteralPath './attempt3_run.log'
exit $LASTEXITCODE
