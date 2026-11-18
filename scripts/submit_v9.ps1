$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f E:\gemma4-agent\upload_v9\submission.zip -m "E4B v9: v6 without code_analyzer sub-agent (single change from v6)" *> E:\gemma4-agent\scripts\submit_v9.log
kaggle competitions submissions gemma-4-developer-agent *>> E:\gemma4-agent\scripts\submit_v9.log
