$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f E:\gemma4-agent\upload_v8\submission.zip -m "E4B v8: v6 with main-agent thinking_budget 2048 (single change from v6)" *> E:\gemma4-agent\scripts\submit_v8.log
kaggle competitions submissions gemma-4-developer-agent *>> E:\gemma4-agent\scripts\submit_v8.log
