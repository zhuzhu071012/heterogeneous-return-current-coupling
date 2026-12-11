$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/rotgerink_feko_full200_10ghz_20261116'
Set-Location -LiteralPath $taskRoot
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u run_sweep.py *> campaign.driver.log
$taskExit=$LASTEXITCODE
Get-Content campaign.driver.log -Tail 8
exit $taskExit
