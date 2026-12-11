$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_2p5GHz_4boards_20261116'
Set-Location -LiteralPath $taskRoot
if(Test-Path -LiteralPath './run.log'){throw 'Already launched'}
$taskProcess=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','run_all.py') -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput './run.log' -RedirectStandardError './run.stderr.log'
@{pid=$taskProcess.Id;utc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json|Set-Content -Encoding UTF8 './launch.json'
$null=$taskProcess.Handle
$taskProcess.WaitForExit()
Get-Content -LiteralPath './run.log' -Tail 8
Get-Content -LiteralPath './run.stderr.log' -Tail 15
exit $taskProcess.ExitCode
