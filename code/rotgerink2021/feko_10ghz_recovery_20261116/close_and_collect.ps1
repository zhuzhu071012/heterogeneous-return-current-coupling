$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/rotgerink_feko_10ghz_recovery_20261116'
Set-Location -LiteralPath $taskRoot
$taskPython='C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe'
& $taskPython -X utf8 close_check.py
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $taskPython -X utf8 -u collect.py *> collection.log
$taskExit=$LASTEXITCODE
Get-Content collection.log -Tail 3
exit $taskExit
