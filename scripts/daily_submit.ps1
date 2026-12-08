# Daily submit runner. Submits the candidate in submit_queue.json once per UTC day, if the slot is free.
$ErrorActionPreference = "Stop"
$root = "D:\gemma4-agent\scripts"
$log = Join-Path $root "daily_submit.log"
$queue = Join-Path $root "submit_queue.json"
function Write-Log($msg) { "$(Get-Date -Format s) $msg" | Out-File -Append -Encoding utf8 $log }

if (-not (Test-Path $queue)) { Write-Log "no queue file, nothing to submit"; exit 0 }
$item = Get-Content $queue -Raw -Encoding utf8 | ConvertFrom-Json
if (-not (Test-Path $item.zip)) { Write-Log "zip missing: $($item.zip)"; exit 1 }

$today = (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd")
$rows = & kaggle competitions submissions gemma-4-developer-agent 2>&1 | Select-Object -Skip 2 | Where-Object { $_ -match "^\d{8}" }
$used = $rows | Where-Object { $_ -match $today }
if ($used) { Write-Log "UTC slot $today already used, skipping"; exit 0 }

$out = & kaggle competitions submit gemma-4-developer-agent -f $item.zip -m $item.message 2>&1
Write-Log "submitted $($item.zip): $out"
Remove-Item $queue
