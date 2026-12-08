$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\upload_v14\submission.zip -m "E4B v14 (claude 2026-11-20): proposed change, verification gate and repeated-call guard" *> D:\gemma4-agent\scripts\submit_auto_2026-11-20.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_auto_2026-11-20.log
