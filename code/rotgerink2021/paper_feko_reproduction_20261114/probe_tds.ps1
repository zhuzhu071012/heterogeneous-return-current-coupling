$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/rotgerink_paper_feko_20261114'
if(Test-Path -LiteralPath $taskRoot){throw 'Probe directory already exists'}
New-Item -ItemType Directory -Path $taskRoot | Out-Null
Copy-Item -LiteralPath 'F:/CodexResearch/probe_tds.lua' -Destination $taskRoot
Set-Location -LiteralPath $taskRoot
$taskProcess=Start-Process -FilePath 'E:/software/Altair/2020/feko/bin/cadfeko.exe' -ArgumentList @('--non-interactive','--run-script','probe_tds.lua') -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$taskRoot/probe.log" -RedirectStandardError "$taskRoot/probe.stderr.log"
$null=$taskProcess.Handle
$taskProcess.WaitForExit()
Get-Content -LiteralPath './probe.log','./probe.stderr.log'
if(Test-Path -LiteralPath './tds_probe.pre'){Get-Content -LiteralPath './tds_probe.pre' | Select-String -Pattern '^DI:|^DL:|^SK:|^PM:|^PT:|^IP:|^FR:|^CG:'}
exit $taskProcess.ExitCode
