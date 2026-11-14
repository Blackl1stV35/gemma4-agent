$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\upload_v6b\submission.zip -m "E4B v6 replicate (autopilot 2026-11-15): ongoing v6 replicate (noise measurement)" *> D:\gemma4-agent\scripts\submit_auto_2026-11-15.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_auto_2026-11-15.log
