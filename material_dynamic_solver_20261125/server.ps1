param([string]$Action='Progress',[string]$Program='validate_solver.py')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_material_dynamic_solver_20261125'
$taskAccount='DESKTOP-730NDTB\hipeson';$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519'
function Remote([string]$Script){
 $taskEncoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("`$ErrorActionPreference='Stop'; `$ProgressPreference='SilentlyContinue'; "+$Script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -o ServerAliveInterval=30 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $taskEncoded"
 if($LASTEXITCODE -ne 0){throw "SSH failed: $LASTEXITCODE"}
}
switch($Action){
 'Upload'{
  Compress-Archive -Path "$PSScriptRoot/*.py","$PSScriptRoot/*.md","$PSScriptRoot/*.json","$PSScriptRoot/*.txt" -DestinationPath "$PSScriptRoot/bundle.zip" -Force
  Remote "if(!(Test-Path '$taskRoot')){New-Item -ItemType Directory -Path '$taskRoot'|Out-Null}"
  & scp -i $taskKey -o BatchMode=yes "$PSScriptRoot/bundle.zip" "${taskAccount}@10.193.7.34:$taskRoot/bundle.zip"
  if($LASTEXITCODE -ne 0){throw 'Upload failed'}
  Remote "Expand-Archive -LiteralPath '$taskRoot/bundle.zip' -DestinationPath '$taskRoot' -Force"
 }
 'Run'{Remote "if(Test-Path '$taskRoot/$Program.log'){throw 'Already launched'}; `$p=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','$Program') -WorkingDirectory '$taskRoot' -WindowStyle Hidden -PassThru -RedirectStandardOutput '$taskRoot/$Program.log' -RedirectStandardError '$taskRoot/$Program.err'; Write-Output `$p.Id; `$null=`$p.Handle; `$p.WaitForExit(); Get-Content '$taskRoot/$Program.log' -Tail 4; Get-Content '$taskRoot/$Program.err' -Tail 12; exit `$p.ExitCode"}
 'Progress'{Remote "Get-Content '$taskRoot/$Program.log' -Tail 3; Get-Content '$taskRoot/$Program.err' -Tail 6; if(Test-Path '$taskRoot/progress.json'){Get-Content '$taskRoot/progress.json'}"}
 'Probe'{Remote "Get-Content '$taskRoot/probe/run.log' -Tail 12; if(Test-Path '$taskRoot/probe/field/AA_SP_probe.out'){Get-Content '$taskRoot/probe/field/AA_SP_probe.out' -Tail 85}"}
 'Download'{
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/results.zip" "$PSScriptRoot/results.zip"
  if($LASTEXITCODE -ne 0){throw 'Download failed'}
  Expand-Archive -LiteralPath "$PSScriptRoot/results.zip" -DestinationPath "$PSScriptRoot/results" -Force
 }
}







