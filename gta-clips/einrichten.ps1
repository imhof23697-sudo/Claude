# Einrichtung für GTA-Clips unter Windows. Aufruf im Ordner GTA-Clips:
#   powershell -ExecutionPolicy Bypass -File .\einrichten.ps1
$ErrorActionPreference = "Continue"
function Hat($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

Write-Host "1/5 Werkzeuge installieren (winget)..."
if (-not (Hat "winget")) { Write-Host "winget fehlt: Microsoft 'App Installer' aus dem Store installieren."; exit 1 }
if (-not (Hat "py"))      { winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements }
if (-not (Hat "ffmpeg"))  { winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements }
if (-not (Hat "yt-dlp"))  { winget install -e --id yt-dlp.yt-dlp --accept-source-agreements --accept-package-agreements }
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")

Write-Host "2/5 Python-Bibliotheken installieren..."
py -m pip install --upgrade -r "$PSScriptRoot\requirements.txt"

Write-Host "3/5 Claude Code und Plugin..."
if (-not (Hat "claude")) { irm https://claude.ai/install.ps1 | iex; $env:Path += ";$env:USERPROFILE\.local\bin" }
if (Hat "claude") {
  claude plugin marketplace add neubauerwilli/gta6-skill
  claude plugin install gta6-skill@gta6-skill --scope user
}

Write-Host "4/5 Ordner anlegen..."
New-Item -ItemType Directory -Force -Path "$PSScriptRoot\gta6\clips", "$PSScriptRoot\gta6\quelle" | Out-Null

Write-Host "5/5 Prüfung:"
foreach ($c in "py","ffmpeg","ffprobe","yt-dlp","claude") {
  if (Hat $c) { Write-Host "  OK      $c" } else { Write-Host "  FEHLT   $c  (Fenster neu öffnen und Skript erneut starten)" }
}
if (Test-Path "$PSScriptRoot\client_secret.json") {
  Write-Host "`nclient_secret.json gefunden. Jetzt anmelden mit:  py hochladen.py anmelden"
} else {
  Write-Host "`nNoch offen: client_secret.json aus der Google Cloud Console hier ablegen (ANLEITUNG.md, Schritt 2)."
}
