$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'F:/CodexResearch/rotgerink_paper_feko_20261114'
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -u tds_formula_check.py
exit $LASTEXITCODE
