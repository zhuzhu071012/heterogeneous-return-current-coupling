param([string]$Action='Progress',[string]$Program='run_s0_exact_feko_points.py')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/heterogeneous_mtl_scope_ladder_20261126'
$taskAccount='DESKTOP-730NDTB\hipeson';$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519'
function Remote([string]$Script){
 $taskEncoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("`$ErrorActionPreference='Stop'; `$ProgressPreference='SilentlyContinue'; "+$Script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $taskEncoded"
 if($LASTEXITCODE -ne 0){throw "SSH failed: $LASTEXITCODE"}
}
switch($Action){
 'Send'{
  & scp -i $taskKey -o BatchMode=yes (Join-Path $PSScriptRoot $Program) "${taskAccount}@10.193.7.34:$taskRoot/$Program"
  if($LASTEXITCODE -ne 0){throw 'Single file upload failed'}
 }
 'Upload'{
  $taskFiles=@(Get-ChildItem -LiteralPath $PSScriptRoot -File | Where-Object {$_.Extension -in '.py','.json','.md','.csv','.cfm','.npz'} | ForEach-Object {$_.FullName})
  Compress-Archive -Path ($taskFiles+@("$PSScriptRoot/dependencies")) -DestinationPath "$PSScriptRoot/source.zip" -Force
  Remote "if(!(Test-Path '$taskRoot')){New-Item -ItemType Directory -Path '$taskRoot'|Out-Null}"
  & scp -i $taskKey -o BatchMode=yes "$PSScriptRoot/source.zip" "${taskAccount}@10.193.7.34:$taskRoot/source.zip"
  if($LASTEXITCODE -ne 0){throw 'Upload failed'}
  Remote "Expand-Archive -LiteralPath '$taskRoot/source.zip' -DestinationPath '$taskRoot' -Force"
 }
 'Run'{Remote "if(Test-Path '$taskRoot/$Program.log'){throw 'Already launched'}; `$p=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','$Program') -WorkingDirectory '$taskRoot' -WindowStyle Hidden -PassThru -RedirectStandardOutput '$taskRoot/$Program.log' -RedirectStandardError '$taskRoot/$Program.err'; Write-Output `$p.Id; `$null=`$p.Handle; `$p.WaitForExit(); Get-Content '$taskRoot/$Program.log' -Tail 8; Get-Content '$taskRoot/$Program.err' -Tail 8; exit `$p.ExitCode"}
 'Progress'{Remote "Get-Content '$taskRoot/$Program.log' -Tail 6; Get-Content '$taskRoot/$Program.err' -Tail 8"}
 'Fetch'{
  $taskDestination=Join-Path $PSScriptRoot $Program
  New-Item -ItemType Directory -Path (Split-Path -Parent $taskDestination) -Force|Out-Null
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/$Program" $taskDestination
  if($LASTEXITCODE -ne 0){throw 'Fetch failed'}
 }
}
