# Install Mod "Ta Vau Co-op"
# Run from GitHub clone folder: powershell -ExecutionPolicy Bypass -File Install-Mod.ps1
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$gameRoot = Join-Path $root 'C:\Users\hazem\Pictures\Modern Warfare III 1.21\Modern Warfare III 1.21'
$dest = Join-Path $gameRoot 'jupiter\settings.json'

if (-not (Test-Path $dest)) { Write-Output "ERREUR: $dest introuvable"; exit 1 }

# Backup de l'original
$backup = "$dest.bak"
if (-not (Test-Path $backup)) { Copy-Item $dest $backup; Write-Output "Backup cree: $backup" }

# Copie du settings modifie
Copy-Item "$root\jupiter\settings.json" $dest -Force
Write-Output "OK: settings.json modifie (noclip, sv_cheats actives, cheats + fly actifs)"
Write-Output "Le mod est installe. Relance le jeu."
