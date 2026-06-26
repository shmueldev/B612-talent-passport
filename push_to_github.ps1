$ErrorActionPreference = "Stop"

Write-Host "B612 Talent Passport - Push a GitHub" -ForegroundColor Cyan

git init
git branch -m main

"__pycache__/`n*.pyc`n.venv/`n.env`n*.env`n.DS_Store`nThumbs.db" | Set-Content .gitignore -Encoding UTF8

git add -A
git commit -m "feat: B612 Talent Passport Analytics - pipeline ETL + dashboard"

gh repo create "shmueldev/b612-talent-passport" `
    --public `
    --description "AWS ETL pipeline + KPI dashboard de empleabilidad para coders de B612 (Riwi)" `
    --source . `
    --remote origin `
    --push

Write-Host "Listo: https://github.com/shmueldev/b612-talent-passport" -ForegroundColor Green
