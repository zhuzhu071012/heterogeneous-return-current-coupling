$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'F:/CodexResearch/rotgerink_paper_feko_20261114'
if (Test-Path -LiteralPath 'curve_run.log') { throw 'Existing curve log; refuse automatic rerun' }
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -u sweep.py *> curve_run.log
exit $LASTEXITCODE
