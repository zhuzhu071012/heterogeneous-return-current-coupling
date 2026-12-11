$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'F:/CodexResearch/heterogeneous_2p5GHz_4boards_20261116'
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u audit_mtl.py
exit $LASTEXITCODE
