$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
kaggle competitions submit gemma-4-developer-agent -f E:\gemma4-agent\upload_v6b\submission.zip -m "E4B v6 replicate (unchanged) to measure run-to-run noise" *> E:\gemma4-agent\scripts\submit_v6b.log
kaggle competitions submissions gemma-4-developer-agent *>> E:\gemma4-agent\scripts\submit_v6b.log
