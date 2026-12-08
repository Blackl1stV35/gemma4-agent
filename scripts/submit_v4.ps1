$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
python validate_submission.py *> D:\gemma4-agent\scripts\submit_v4.log
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\submission.zip -m "E4B v4: v3 prompt with baseline output budget restored (max_output 16384, analyzer 8192/2048)" *>> D:\gemma4-agent\scripts\submit_v4.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_v4.log

