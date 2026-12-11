$ErrorActionPreference='Stop'
Set-Location -LiteralPath 'F:/CodexResearch/rotgerink_feko_10ghz_recovery_20261116'
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u probe_gmres.py *> probe_gmres.driver.log
Get-Content probe_gmres.driver.log -Tail 2
Get-Content field/probe_gmres_1GHz.launch.log -Tail 12
