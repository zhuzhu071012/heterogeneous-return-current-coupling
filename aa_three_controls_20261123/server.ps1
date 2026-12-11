param([ValidateSet('Upload','Run','Progress','Download')][string]$Action='Progress')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_aa_three_controls_20261123'
$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519';$taskAccount='DESKTOP-730NDTB\hipeson'
function Remote([string]$Script){
 $taskEncoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("`$ErrorActionPreference='Stop'; `$ProgressPreference='SilentlyContinue'; "+$Script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -o ServerAliveInterval=30 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $taskEncoded"
 if($LASTEXITCODE -ne 0){throw "SSH failed: $LASTEXITCODE"}
}
switch($Action){
 'Upload'{
  Compress-Archive -LiteralPath @("$PSScriptRoot/run_study.py","$PSScriptRoot/PROTOCOL.md","$PSScriptRoot/end_network.py","$PSScriptRoot/frozen_bridge.csv","$PSScriptRoot/dependencies") -DestinationPath "$PSScriptRoot/bundle.zip" -Force
  Remote "if(Test-Path '$taskRoot'){throw 'Task directory exists'}; New-Item -ItemType Directory -Path '$taskRoot' | Out-Null"
  & scp -i $taskKey -o BatchMode=yes "$PSScriptRoot/bundle.zip" "${taskAccount}@10.193.7.34:$taskRoot/bundle.zip"
  if($LASTEXITCODE -ne 0){throw 'Upload failed'}
  Remote "Expand-Archive -LiteralPath '$taskRoot/bundle.zip' -DestinationPath '$taskRoot'"
 }
 'Run'{Remote "if(Test-Path '$taskRoot/run.log'){throw 'Already launched'}; `$p=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','run_study.py') -WorkingDirectory '$taskRoot' -WindowStyle Hidden -PassThru -RedirectStandardOutput '$taskRoot/run.log' -RedirectStandardError '$taskRoot/run.stderr.log'; @{pid=`$p.Id;utc=[DateTime]::UtcNow.ToString('o')}|ConvertTo-Json|Set-Content '$taskRoot/launch.json'; Get-Content '$taskRoot/launch.json'; `$null=`$p.Handle; `$p.WaitForExit(); Get-Content '$taskRoot/run.log' -Tail 2; Get-Content '$taskRoot/run.stderr.log' -Tail 12; exit `$p.ExitCode"}
 'Progress'{Remote "Get-Content '$taskRoot/run.log' -Tail 3; Get-Content '$taskRoot/run.stderr.log' -Tail 10; if(Test-Path '$taskRoot/complete.json'){Get-Content '$taskRoot/complete.json'}"}
 'Download'{
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/evidence.zip" "$PSScriptRoot/evidence.zip"
  if($LASTEXITCODE -ne 0){throw 'Download failed'}
  Expand-Archive -LiteralPath "$PSScriptRoot/evidence.zip" -DestinationPath "$PSScriptRoot/evidence"
 }
}
