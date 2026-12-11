$ErrorActionPreference='Stop'
$taskRoot='F:/CodexResearch/rotgerink_paper_reproduction_20261114'
if(Test-Path -LiteralPath $taskRoot){throw 'Reproduction directory already exists; inspect rather than overwrite'}
New-Item -ItemType Directory -Path $taskRoot | Out-Null
Expand-Archive -LiteralPath 'F:/CodexResearch/rotgerink_paper_reproduction_20261114_input.zip' -DestinationPath $taskRoot
Set-Location -LiteralPath $taskRoot
& 'C:/Program Files/ANSYS Inc/v251/commonfiles/CPython/3_10/winx64/Release/python/python.exe' -X utf8 -u run_reproduction.py *> './run.log'
$taskExit=$LASTEXITCODE
Get-Content -LiteralPath './run.log'
if($taskExit -ne 0){exit $taskExit}
Compress-Archive -LiteralPath @('./results','./dependencies','./sample_frequencies.json','./PROTOCOL.md','./run_reproduction.py','./run.log') -DestinationPath './evidence.zip'
Get-FileHash -LiteralPath './evidence.zip' -Algorithm SHA256 | Select-Object Hash | ConvertTo-Json -Compress
