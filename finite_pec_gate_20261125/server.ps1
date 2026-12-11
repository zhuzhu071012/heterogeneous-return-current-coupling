param([string]$Action='Progress',[string]$Program='audit_legacy_static.py')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_finite_pec_gate_20261125'
$taskAccount='DESKTOP-730NDTB\hipeson';$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519'
function Remote([string]$Script){
 $taskEncoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("`$ErrorActionPreference='Stop'; `$ProgressPreference='SilentlyContinue'; "+$Script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -o ServerAliveInterval=30 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $taskEncoded"
 if($LASTEXITCODE -ne 0){throw "SSH failed: $LASTEXITCODE"}
}
switch($Action){
 'UploadReview'{
  $taskFiles=@('pilot_comparison.csv','GHz_M4_comparison.csv','reference_audit.csv','reference_isolation_comparison.csv','CM_GHz_PEC_gate.png','CM_PEC_pilot.png') | ForEach-Object {Join-Path $PSScriptRoot $_}
  & scp -i $taskKey -o BatchMode=yes @taskFiles "${taskAccount}@10.193.7.34:$taskRoot/"
  if($LASTEXITCODE -ne 0){throw 'Review artifact upload failed'}
 }
 'ComputeStatus'{Remote "Get-CimInstance Win32_Process | Where-Object {(`$_.Name -like '*feko*' -and `$_.CommandLine -like '*PEC_slab_M4_*') -or `$_.ProcessId -eq 38540} | ForEach-Object {`$p=Get-Process -Id `$_.ProcessId -ErrorAction SilentlyContinue; [pscustomobject]@{pid=`$_.ProcessId;name=`$_.Name;CPU_s=`$p.CPU;GiB=[math]::Round(`$p.WorkingSet64/1GB,2)} } | ConvertTo-Json; Write-Output ('Available GiB: '+[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB,1))"}
 'M4Status'{Remote "Get-ChildItem '$taskRoot/field/PEC_slab_M4_i*.launch.log' | ForEach-Object {`$t=Get-Content -LiteralPath `$_.FullName -Raw; `$m=[regex]::Matches(`$t,'[0-9]+%'); [pscustomobject]@{name=`$_.Name;last_percent=if(`$m.Count){`$m[`$m.Count-1].Value}else{'starting'};written=`$_.LastWriteTime} } | ConvertTo-Json"}
 'FekoHelp'{Remote "& 'E:/software/Altair/2020/feko/bin/runfeko.exe' --help 2>&1 | Select-Object -First 100; Write-Output 'HELP_READ_FINISHED'; exit 0"}
 'Status'{Remote "Get-CimInstance Win32_Process | Where-Object {`$_.CommandLine -like '*heterogeneous_finite_pec_gate_20261125*' -and `$_.Name -like '*python*'} | Select-Object ProcessId,Name; Get-ChildItem '$taskRoot/field/PEC_cfie_M3_i*.launch.log' | ForEach-Object {Write-Output `$_.Name; Get-Content -LiteralPath `$_.FullName -Tail 4}; if(Test-Path '$taskRoot/plate_refined/static_progress.json'){Get-Content '$taskRoot/plate_refined/static_progress.json'}; Get-Date"}
 'Upload'{
  Compress-Archive -Path "$PSScriptRoot/*.py","$PSScriptRoot/*.md","$PSScriptRoot/*.json","$PSScriptRoot/*.txt","$PSScriptRoot/legacy","$PSScriptRoot/feko_ref" -DestinationPath "$PSScriptRoot/bundle.zip" -Force
  Remote "if(!(Test-Path '$taskRoot')){New-Item -ItemType Directory -Path '$taskRoot'|Out-Null}"
  & scp -i $taskKey -o BatchMode=yes "$PSScriptRoot/bundle.zip" "${taskAccount}@10.193.7.34:$taskRoot/bundle.zip"
  if($LASTEXITCODE -ne 0){throw 'Upload failed'}
  Remote "Expand-Archive -LiteralPath '$taskRoot/bundle.zip' -DestinationPath '$taskRoot' -Force"
 }
 'Run'{Remote "if(Test-Path '$taskRoot/$Program.log'){throw 'Already launched'}; `$p=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','$Program') -WorkingDirectory '$taskRoot' -WindowStyle Hidden -PassThru -RedirectStandardOutput '$taskRoot/$Program.log' -RedirectStandardError '$taskRoot/$Program.err'; Write-Output `$p.Id; `$null=`$p.Handle; `$p.WaitForExit(); Get-Content '$taskRoot/$Program.log' -Tail 4; Get-Content '$taskRoot/$Program.err' -Tail 12; exit `$p.ExitCode"}
 'Progress'{Remote "Get-Content '$taskRoot/$Program.log' -Tail 3; Get-Content '$taskRoot/$Program.err' -Tail 6; if(Test-Path '$taskRoot/progress.json'){Get-Content '$taskRoot/progress.json'}"}
 'Probe'{Remote "Get-Content '$taskRoot/probe/run.log' -Tail 12; if(Test-Path '$taskRoot/probe/field/AA_SP_probe.out'){Get-Content '$taskRoot/probe/field/AA_SP_probe.out' -Tail 85}"}
 'Read'{Remote "Get-Content '$taskRoot/$Program' -Raw"}
 'Fetch'{
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/$Program" "$PSScriptRoot/$Program"
  if($LASTEXITCODE -ne 0){throw 'Fetch failed'}
 }
 'Download'{
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/results.zip" "$PSScriptRoot/results.zip"
  if($LASTEXITCODE -ne 0){throw 'Download failed'}
  Expand-Archive -LiteralPath "$PSScriptRoot/results.zip" -DestinationPath "$PSScriptRoot/results" -Force
 }
}











