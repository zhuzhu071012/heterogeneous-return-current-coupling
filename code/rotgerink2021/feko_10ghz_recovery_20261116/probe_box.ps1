$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/rotgerink_feko_10ghz_recovery_20261116'
$p=Start-Process -FilePath 'E:/software/Altair/2020/feko/bin/cadfeko.exe' -ArgumentList @('--non-interactive','--run-script','probe_box.lua') -WorkingDirectory $taskRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput "$taskRoot/box_probe.log" -RedirectStandardError "$taskRoot/box_probe.stderr.log"
$null=$p.Handle
if(-not $p.WaitForExit(90000)){Stop-Process -Id $p.Id;throw 'Syntax probe timeout'}
Get-Content "$taskRoot/box_probe.log","$taskRoot/box_probe.stderr.log"
Get-Content "$taskRoot/box035_syntax.pre" | Select-String -Pattern '^FM:|^EG:|^CG:|^PS:'
