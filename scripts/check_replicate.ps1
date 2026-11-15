$ErrorActionPreference = "Continue"
$log = "D:\gemma4-agent\scripts\check_replicate.log"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN", "User")
$stamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$rows = kaggle competitions submissions gemma-4-developer-agent -v 2>$null
$row = $rows | Where-Object { $_ -like "58360927,*" }
if (-not $row) { $row = "ref 58360927 not found" }
Add-Content -Path $log -Value "$stamp $row" -Encoding utf8
