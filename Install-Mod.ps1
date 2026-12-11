# Install Mod "Ta Vau Co-op"
# Usage: powershell -ExecutionPolicy Bypass -File Install-Mod.ps1
# Le script cherche automatiquement le dossier du jeu (Pictures\Modern Warfare III 1.21 ou Steam) et copie le settings modifie.

$ErrorActionPreference = 'Stop'

# Recherche du dossier du jeu
$candidates = @(
    "$env:USERPROFILE\Pictures\Modern Warfare III 1.21\Modern Warfare III 1.21",
    "$env:USERPROFILE\Pictures\Modern Warfare III 1.21",
    "C:\Program Files (x86)\Steam\steamapps\common\Call of Duty HQ",
    "C:\Program Files\Steam\steamapps\common\Call of Duty HQ"
)

$gameRoot = $null
foreach ($c in $candidates) {
    if (Test-Path (Join-Path $c 'jupiter')) { $gameRoot = $c; break }
}
if (-not $gameRoot) {
    # Recherche recursive simple sous Pictures
    $found = Get-ChildItem -Path "$env:USERPROFILE\Pictures" -Recurse -Directory -Filter 'Modern Warfare III 1.21' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $gameRoot = $found.FullName }
}
if (-not $gameRoot) { Write-Output "ERREUR: dossier du jeu introuvable. Modifiez \$gameRoot dans ce script."; exit 1 }

$dest = Join-Path $gameRoot 'jupiter\settings.json'
if (-not (Test-Path $dest)) { Write-Output "ERREUR: $dest introuvable"; exit 1 }

# Backup de l'original
$backup = "$dest.bak"
if (-not (Test-Path $backup)) { Copy-Item $dest $backup; Write-Output "Backup cree: $backup" }

# Copie du settings modifie (du dossier du repo)
$repo = Split-Path -Parent $PSScriptRoot
Copy-Item (Join-Path $repo 'jupiter\settings.json') $dest -Force
Write-Output "OK: settings.json modifie (noclip, sv_cheats actives)."
Write-Output "Le mod est installe. Relance le jeu."
