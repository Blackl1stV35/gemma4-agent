$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location E:\gemma4-agent
python E:\gemma4-agent\scripts\autopilot.py *>> E:\gemma4-agent\scripts\autopilot.out
