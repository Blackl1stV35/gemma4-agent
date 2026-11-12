$env:KAGGLE_API_TOKEN = [Environment]::GetEnvironmentVariable("KAGGLE_API_TOKEN","User")
Set-Location D:\gemma4-agent
python D:\gemma4-agent\scripts\autopilot.py *>> D:\gemma4-agent\scripts\autopilot.out
