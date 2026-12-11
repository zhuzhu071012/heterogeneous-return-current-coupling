$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_plate_small_20261116'
Set-Location -LiteralPath $taskRoot
if(Test-Path -LiteralPath './currents.log'){throw 'Already launched'}
$taskProcess=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','currents.py') -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput './currents.log' -RedirectStandardError './currents.stderr.log'
@{pid=$taskProcess.Id;utc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json|Set-Content -Encoding UTF8 './currents_launch.json'
$null=$taskProcess.Handle
$taskProcess.WaitForExit()
Get-Content -LiteralPath './currents.log','./currents.stderr.log'
exit $taskProcess.ExitCode
