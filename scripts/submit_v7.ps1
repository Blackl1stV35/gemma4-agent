$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
python validate_submission.py submission_v7 *> D:\gemma4-agent\scripts\submit_v7.log
kaggle competitions submit gemma-4-developer-agent -f D:\gemma4-agent\upload_v7submission.zip -m "E4B v7: v6 plus external notes, prediction-error statement before retry, chunked reads (working-memory and moth-metamorphosis inspired)" *>> D:\gemma4-agent\scripts\submit_v7.log
kaggle competitions submissions gemma-4-developer-agent *>> D:\gemma4-agent\scripts\submit_v7.log
