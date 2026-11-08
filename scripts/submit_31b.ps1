$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
python validate_submission.py submission_31b *> D:\gemma4-agent\scripts\submit_31b.log
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\submission_31b.zip -m "31B v1: gemma-4-31b-it-qat-w4a16-ct, v3 prompt + JSON-escape hint, no array-arg tool, 6 min / 30 call caps, thinking 2048" *>> D:\gemma4-agent\scripts\submit_31b.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_31b.log
