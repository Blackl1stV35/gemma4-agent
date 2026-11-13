$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\upload_v10\submission.zip -m "E4B v10 (autopilot 2026-11-14): next in queue" *> D:\gemma4-agent\scripts\submit_auto_2026-11-14.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_auto_2026-11-14.log
