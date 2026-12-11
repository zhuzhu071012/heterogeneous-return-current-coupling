param([string]$Action='Run',[string]$Program='run_feko_seam_pilot.py')
$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/dg_seam_pilot_20261126'
$taskAccount='DESKTOP-730NDTB\hipeson'
$taskKey='C:/Users/DELL/.ssh/codex_hfss_campaign_ed25519'
function Remote([string]$Script){
 $taskEncoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes("`$ErrorActionPreference='Stop'; `$ProgressPreference='SilentlyContinue'; "+$Script))
 & ssh -i $taskKey -o BatchMode=yes -o ConnectTimeout=12 -o ServerAliveInterval=30 -l $taskAccount 10.193.7.34 "powershell -NoProfile -EncodedCommand $taskEncoded"
 if($LASTEXITCODE -ne 0){throw "SSH failed: $LASTEXITCODE"}
}
switch($Action){
 'Upload'{
  Remote "if(!(Test-Path '$taskRoot')){New-Item -ItemType Directory -Path '$taskRoot'|Out-Null}"
  $files = Get-ChildItem -Path $PSScriptRoot -Filter '*.py' | ForEach-Object {$_.FullName}
  & scp -i $taskKey -o BatchMode=yes @files "${taskAccount}@10.193.7.34:$taskRoot/"
  if($LASTEXITCODE -ne 0){throw 'Upload failed'}
 }
 'Run'{
  Remote "`$log='$taskRoot/$Program.log'; `$err='$taskRoot/$Program.err'; if(Test-Path `$log){Remove-Item `$log -Force}; if(Test-Path `$err){Remove-Item `$err -Force}; `$p=Start-Process -FilePath 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -ArgumentList @('-X','utf8','-u','$Program') -WorkingDirectory '$taskRoot' -WindowStyle Hidden -PassThru -RedirectStandardOutput `$log -RedirectStandardError `$err; Write-Output `$p.Id; `$null=`$p.Handle; `$p.WaitForExit(); Get-Content `$log -Tail 25; Get-Content `$err -Tail 20; exit `$p.ExitCode"
 }
 'Fetch'{
  & scp -i $taskKey -o BatchMode=yes "${taskAccount}@10.193.7.34:$taskRoot/$Program" "$PSScriptRoot/$Program"
  if($LASTEXITCODE -ne 0){throw 'Fetch failed'}
 }
}
