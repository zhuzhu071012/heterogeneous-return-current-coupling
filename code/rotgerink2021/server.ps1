param([ValidateSet('Prepare','Run','Progress','Download')][string]$Action='Progress')
$ErrorActionPreference='Stop'
$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519'
$taskAccount='DESKTOP-730NDTB\hipeson'
$taskRemote='F:/CodexResearch/nonideal_ground_rotgerink2021_20261111'
$taskPython='C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe'
function Invoke-ResearchRemote([string]$script){
 $encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $encoded"
 if($LASTEXITCODE -ne 0){throw "Remote command failed: $LASTEXITCODE"}
}
switch($Action){
 'Prepare'{
  Invoke-ResearchRemote "`$ErrorActionPreference='Stop'; if(Test-Path '$taskRemote'){throw 'Existing campaign: do not overwrite'}; New-Item -ItemType Directory -Path '$taskRemote' | Out-Null; @{utc=[DateTime]::UtcNow.ToString('o'); os=(Get-CimInstance Win32_OperatingSystem | Select-Object CSName,FreePhysicalMemory,TotalVisibleMemorySize); processes=@(Get-Process | Where-Object {`$_.ProcessName -match 'ansys|hfss|feko|python'} | Select-Object Id,ProcessName,CPU,WorkingSet64)} | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 '$taskRemote/resource_before.json'; Get-Content '$taskRemote/resource_before.json'"
  & scp -i $taskKey -o BatchMode=yes "$PSScriptRoot/baseline.py" "$PSScriptRoot/config.json" "${taskAccount}@10.193.7.34:$taskRemote/"
  if($LASTEXITCODE -ne 0){throw 'Upload failed'}
 }
 'Run'{
  Invoke-ResearchRemote "`$ErrorActionPreference='Stop'; if(Test-Path '$taskRemote/launch.json'){throw 'Already launched'}; `$env:OMP_NUM_THREADS='1'; `$env:MKL_NUM_THREADS='1'; `$env:OPENBLAS_NUM_THREADS='1'; `$p=Start-Process -FilePath '$taskPython' -ArgumentList @('-X','utf8','-u','baseline.py') -WorkingDirectory '$taskRemote' -WindowStyle Hidden -PassThru -RedirectStandardOutput '$taskRemote/run.log' -RedirectStandardError '$taskRemote/run.stderr.log'; @{pid=`$p.Id; utc=[DateTime]::UtcNow.ToString('o'); script='baseline.py'} | ConvertTo-Json | Set-Content -Encoding UTF8 '$taskRemote/launch.json'; `$null=`$p.Handle; `$p.WaitForExit(); Get-Content '$taskRemote/run.log'; Get-Content '$taskRemote/run.stderr.log'; exit `$p.ExitCode"
 }
 'Progress'{Invoke-ResearchRemote "Get-Content '$taskRemote/run.log' -Tail 12; Get-Content '$taskRemote/run.stderr.log' -Tail 18; `$launch=Get-Content '$taskRemote/launch.json' -Raw | ConvertFrom-Json; Get-Process -Id `$launch.pid -ErrorAction SilentlyContinue | Select-Object Id,ProcessName,CPU,WorkingSet64 | ConvertTo-Json; Write-Output ('complete='+(Test-Path '$taskRemote/results_initial/run_manifest.json'))"}
 'Download'{
  Invoke-ResearchRemote "`$ErrorActionPreference='Stop'; if(Test-Path '$taskRemote/evidence.zip'){throw 'Evidence already archived'}; `$items=@(Get-ChildItem -LiteralPath '$taskRemote' | Select-Object -ExpandProperty FullName); Compress-Archive -LiteralPath `$items -DestinationPath '$taskRemote/evidence.zip'; Get-FileHash -Algorithm SHA256 '$taskRemote/evidence.zip' | ConvertTo-Json"
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRemote/evidence.zip" "$PSScriptRoot/evidence.zip"
  if($LASTEXITCODE -ne 0){throw 'Download failed'}
  if(Test-Path "$PSScriptRoot/retrieved"){throw 'Local evidence already exists'}
  Expand-Archive -LiteralPath "$PSScriptRoot/evidence.zip" -DestinationPath "$PSScriptRoot/retrieved"
  Get-FileHash -Algorithm SHA256 "$PSScriptRoot/evidence.zip"
 }
}
