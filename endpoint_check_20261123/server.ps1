param([ValidateSet('Probe','Upload','Run','Progress','Download')][string]$Action='Progress')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_endpoint_20261123'
$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519'
$taskAccount='DESKTOP-730NDTB\hipeson'
function Remote([string]$Script){
 $taskEncoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("`$ErrorActionPreference='Stop'; `$ProgressPreference='SilentlyContinue'; "+$Script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $taskEncoded"
 if($LASTEXITCODE -ne 0){throw "SSH failed: $LASTEXITCODE"}
}
switch($Action){
 'Probe'{Remote "@{host=`$env:COMPUTERNAME;free_GiB=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB;disk_free_GiB=(Get-PSDrive F).Free/1GB;processes=@(Get-Process runfeko,feko,postfeko,hf3d,python -ErrorAction SilentlyContinue | Select-Object ProcessName,Id,CPU,WorkingSet64)} | ConvertTo-Json -Depth 4"}
 'Upload'{
  Compress-Archive -LiteralPath @("$PSScriptRoot/campaign.py","$PSScriptRoot/PROTOCOL.md","$PSScriptRoot/dependencies") -DestinationPath "$PSScriptRoot/bundle.zip" -Force
  Remote "if(Test-Path '$taskRoot'){throw 'Task directory already exists'}; New-Item -ItemType Directory -Path '$taskRoot' | Out-Null"
  & scp -i $taskKey -o BatchMode=yes "$PSScriptRoot/bundle.zip" "${taskAccount}@10.193.7.34:$taskRoot/bundle.zip"
  if($LASTEXITCODE -ne 0){throw 'SCP upload failed'}
  Remote "Expand-Archive -LiteralPath '$taskRoot/bundle.zip' -DestinationPath '$taskRoot'"
 }
 'Run'{Remote "if(Test-Path '$taskRoot/run.log'){throw 'Already launched'}; Set-Location '$taskRoot'; `$p=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','campaign.py') -WorkingDirectory '$taskRoot' -WindowStyle Hidden -PassThru -RedirectStandardOutput '$taskRoot/run.log' -RedirectStandardError '$taskRoot/run.stderr.log'; @{pid=`$p.Id;utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json | Set-Content '$taskRoot/launch.json'; Get-Content '$taskRoot/launch.json'; `$null=`$p.Handle; `$p.WaitForExit(); exit `$p.ExitCode"}
 'Progress'{Remote "if(Test-Path '$taskRoot/complete.json'){Get-Content '$taskRoot/complete.json'}; if(Test-Path '$taskRoot/attached.log'){Get-Content '$taskRoot/attached.log' -Tail 2; Get-Content '$taskRoot/attached.stderr.log' -Tail 12}; Get-Process feko,postfeko -ErrorAction SilentlyContinue | Group-Object ProcessName | Select-Object Name,Count | ConvertTo-Json; exit 0"}
 'Download'{
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/evidence.zip" "$PSScriptRoot/evidence.zip"
  if($LASTEXITCODE -ne 0){throw 'SCP download failed'}
  Expand-Archive -LiteralPath "$PSScriptRoot/evidence.zip" -DestinationPath "$PSScriptRoot/evidence"
 }
}
