param([ValidateSet('pilot','sweep')][string]$Mode='pilot')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_plate_small_20261116'
Set-Location -LiteralPath $taskRoot
$taskLog="${Mode}_meshimport.log"
if(Test-Path -LiteralPath $taskLog){throw 'Attached run already launched'}
$taskProcess=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','campaign.py',$Mode) -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput $taskLog -RedirectStandardError "${Mode}_meshimport.stderr.log"
@{pid=$taskProcess.Id;utc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json|Set-Content -Encoding UTF8 "${Mode}_attached_launch.json"
Get-Content -LiteralPath "${Mode}_attached_launch.json"
$null=$taskProcess.Handle
$taskProcess.WaitForExit()
Get-Content -LiteralPath $taskLog,"${Mode}_meshimport.stderr.log"
exit $taskProcess.ExitCode
