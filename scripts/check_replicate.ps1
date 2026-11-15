$ErrorActionPreference = "Continue"
$log = "D:\gemma4-agent\scripts\check_replicate.log"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN", "User")
$stamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$rows = kaggle competitions submissions gemma-4-developer-agent -v 2>$null
$row = $rows | Where-Object { $_ -match "^\d+," } | Select-Object -First 1
if (-not $row) { $row = "no submissions returned" }
Add-Content -Path $log -Value "$stamp $row" -Encoding utf8
