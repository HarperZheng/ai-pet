$ErrorActionPreference = "Stop"

$env:PYTHONNOUSERSITE = "1"

$Python = "C:\Users\87239\.conda\envs\anygen\python.exe"

& $Python -m pip install --upgrade pip

# 如果 requirements 没有 hash 问题
& $Python -m pip install -r requirements.txt

& $Python -m pip install PyInstaller

& $Python -m PyInstaller packaging\ai_pet_agent.spec