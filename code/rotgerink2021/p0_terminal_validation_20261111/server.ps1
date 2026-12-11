param([ValidateSet('Prepare','Run','Download')][string]$Action)
$ErrorActionPreference='Stop'
$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519'
$taskAccount='DESKTOP-730NDTB\hipeson'
$taskRoot='F:/CodexResearch/rotgerink_p0_20261111'
$taskPython='C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe'
function Invoke-P0Remote([string]$Script){
 $Script="`$ProgressPreference='SilentlyContinue'; `$ErrorActionPreference='Stop'; "+$Script
 $enc=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($Script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $enc"
 if($LASTEXITCODE -ne 0){throw "Remote exit $LASTEXITCODE"}
}
switch($Action){
 'Prepare'{
  Invoke-P0Remote "if(Test-Path '$taskRoot'){throw 'Do not overwrite campaign'}; New-Item -ItemType Directory '$taskRoot' | Out-Null; @{utc=[DateTime]::UtcNow.ToString('o'); os=(Get-CimInstance Win32_OperatingSystem | Select-Object CSName,FreePhysicalMemory,TotalVisibleMemorySize); processes=@(Get-Process | Where-Object {`$_.ProcessName -match 'ansys|hfss|feko|python'} | Select-Object Id,ProcessName,CPU,WorkingSet64)} | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 '$taskRoot/resource_before.json'"
  & scp -i $taskKey -o BatchMode=yes "$PSScriptRoot/run_validation.py" "$PSScriptRoot/../baseline.py" "$PSScriptRoot/../gi_source.py" "$PSScriptRoot/../config.json" "${taskAccount}@10.193.7.34:$taskRoot/"
  if($LASTEXITCODE -ne 0){throw 'Upload failed'}
 }
 'Run'{
  Invoke-P0Remote "if(Test-Path '$taskRoot/launch.json'){throw 'Already launched'}; `$p=Start-Process -FilePath '$taskPython' -ArgumentList @('-X','utf8','-u','run_validation.py') -WorkingDirectory '$taskRoot' -WindowStyle Hidden -PassThru -RedirectStandardOutput '$taskRoot/run.log' -RedirectStandardError '$taskRoot/run.stderr.log'; `$null=`$p.Handle; @{pid=`$p.Id; utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json | Set-Content -Encoding UTF8 '$taskRoot/launch.json'; `$p.WaitForExit(); @{exit_code=`$p.ExitCode; utc=[DateTime]::UtcNow.ToString('o')} | ConvertTo-Json | Set-Content -Encoding UTF8 '$taskRoot/exit.json'; Get-Content '$taskRoot/run.log'; Get-Content '$taskRoot/run.stderr.log'; exit `$p.ExitCode"
 }
 'Download'{
  Invoke-P0Remote "if(-not(Test-Path '$taskRoot/exit.json')){throw 'Run not finished'}; if(Test-Path '$taskRoot/evidence.zip'){throw 'Already archived'}; `$items=@(Get-ChildItem -LiteralPath '$taskRoot' | Where-Object {`$_.Name -ne '__pycache__'} | Select-Object -ExpandProperty FullName); Compress-Archive -LiteralPath `$items -DestinationPath '$taskRoot/evidence.zip'; Get-FileHash -Algorithm SHA256 '$taskRoot/evidence.zip' | ConvertTo-Json"
  if(Test-Path "$PSScriptRoot/retrieved"){throw 'Local evidence exists'}
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/evidence.zip" "$PSScriptRoot/evidence.zip"
  if($LASTEXITCODE -ne 0){throw 'Download failed'}
  Expand-Archive -LiteralPath "$PSScriptRoot/evidence.zip" -DestinationPath "$PSScriptRoot/retrieved"
  Get-FileHash -Algorithm SHA256 "$PSScriptRoot/evidence.zip"
 }
}
