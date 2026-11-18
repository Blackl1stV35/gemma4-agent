$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
python validate_submission.py *> E:\gemma4-agent\scripts\submit_v3.log
kaggle competitions submit gemma-4-developer-agent -f E:\gemma4-agent\submission.zip -m "E4B v3: text search first, graph neighbors when a symbol is named, bounded outputs, submit_patch alone" *>> E:\gemma4-agent\scripts\submit_v3.log
kaggle competitions submissions gemma-4-developer-agent *>> E:\gemma4-agent\scripts\submit_v3.log
