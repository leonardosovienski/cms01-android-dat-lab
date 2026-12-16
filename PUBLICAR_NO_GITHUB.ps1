# CMS-01: cria repositório *privado*, publica código e aciona GitHub Actions via push.
# Execute no PowerShell dentro desta pasta. Exige Git e GitHub CLI ('gh').
$ErrorActionPreference = 'Stop'
$Repo = 'cms01-android-dat-lab'
$Owner = 'leonardosovienski'
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Instale Git para Windows: https://git-scm.com/downloads/win' }
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { throw 'Instale GitHub CLI: https://cli.github.com/' }
& gh auth status
if ($LASTEXITCODE -ne 0) { throw 'Faca login com: gh auth login' }
if (-not (Test-Path '.git')) { & git init -b main }
& git add README.md android backend docs .github .gitignore PUBLICAR_NO_GITHUB.ps1 run_local_tests.sh
if ($LASTEXITCODE -ne 0) { throw 'Falha ao selecionar arquivos para commit' }
& git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
  & git -c user.name='CMS-01 Lab' -c user.email='cms01-lab@users.noreply.github.com' commit -m 'Initial CMS-01 DAT lab with CI validation'
  if ($LASTEXITCODE -ne 0) { throw 'Falha ao criar o commit' }
}
& gh repo view "$Owner/$Repo" --json name,visibility *> $null
if ($LASTEXITCODE -eq 0) {
  throw "Repositorio $Owner/$Repo ja existe. Pare e confira o destino antes de publicar."
}
& gh repo create "$Owner/$Repo" --private --description 'CMS-01 DAT LAB: authorized training and defensive research' --source . --remote origin --push
if ($LASTEXITCODE -ne 0) { throw 'Falha ao criar o repositorio privado ou enviar codigo' }
Write-Host "Publicado em https://github.com/$Owner/$Repo"
Write-Host "Actions: https://github.com/$Owner/$Repo/actions"
Write-Host 'O workflow foi configurado para iniciar automaticamente no primeiro push para main.'
