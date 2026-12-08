$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\upload_v18\submission.zip -m "E4B v18 (claude 2026-11-21): v14 plus PYTHONPATH retry on ModuleNotFoundError" *> D:\gemma4-agent\scripts\submit_auto_2026-11-21.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_auto_2026-11-21.log