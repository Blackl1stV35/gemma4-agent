$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f E:\gemma4-agent\upload_v6b\submission.zip -m "E4B v6 replicate (unchanged, autopilot 2026-11-14): measure noise" *> E:\gemma4-agent\scripts\submit_auto_2026-11-14.log
kaggle competitions submissions gemma-4-developer-agent *>> E:\gemma4-agent\scripts\submit_auto_2026-11-14.log
