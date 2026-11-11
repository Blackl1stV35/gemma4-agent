$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\upload_v10\submission.zip -m "E4B v10: v6 with condensed system prompt (single change from v6)" *> D:\gemma4-agent\scripts\submit_v10.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_v10.log
