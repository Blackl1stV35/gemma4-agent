$ErrorActionPreference = "Continue"
$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
python validate_submission.py *> E:\gemma4-agent\scripts\submit_v6.log
kaggle competitions submit gemma-4-developer-agent -f E:\gemma4-agent\submission.zip -m "E4B v6: no array-arg tool (parser-loop risk), 6 min / 40 call caps, JSON-escape hint, v3 prompt, baseline output budget" *>> E:\gemma4-agent\scripts\submit_v6.log
kaggle competitions submissions gemma-4-developer-agent *>> E:\gemma4-agent\scripts\submit_v6.log


