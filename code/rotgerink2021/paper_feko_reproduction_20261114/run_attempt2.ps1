$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'F:/CodexResearch/rotgerink_paper_feko_20261114'
if(Test-Path -LiteralPath './attempt2_run.log'){throw 'Attempt2 already launched'}
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u retry_imported_mesh.py *> './attempt2_run.log'
Get-Content -LiteralPath './attempt2_run.log'
exit $LASTEXITCODE
