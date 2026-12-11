$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_plate_small_20261116'
Set-Location -LiteralPath $taskRoot
if(Test-Path -LiteralPath './pilot.log'){throw 'Pilot already launched'}
$taskProcess=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','campaign.py','pilot') -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput './pilot.log' -RedirectStandardError './pilot.stderr.log'
@{pid=$taskProcess.Id;utc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json|Set-Content -Encoding UTF8 './pilot_launch.json'
Get-Content -LiteralPath './pilot_launch.json'
