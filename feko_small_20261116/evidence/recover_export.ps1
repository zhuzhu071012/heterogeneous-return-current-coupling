$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'F:/CodexResearch/heterogeneous_plate_small_20261116'
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u recover_export.py *> './recover_export.log'
Get-Content -LiteralPath './recover_export.log'
exit $LASTEXITCODE
