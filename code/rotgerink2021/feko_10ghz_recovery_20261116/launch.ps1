param([string]$Mode='double')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/rotgerink_feko_10ghz_recovery_20261116'
Set-Location -LiteralPath $taskRoot
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u run_case.py $Mode *> "$Mode.driver.log"
$taskExit=$LASTEXITCODE
Get-Content "$Mode.driver.log" -Tail 3
exit $taskExit
