$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f E:\gemma4-agent\upload_v12\submission.zip -m "E4B v12 replicate (autopilot 2026-11-19): challenger replicate run 3 (larger change)" *> E:\gemma4-agent\scripts\submit_auto_2026-11-19.log
kaggle competitions submissions gemma-4-developer-agent *>> E:\gemma4-agent\scripts\submit_auto_2026-11-19.log
