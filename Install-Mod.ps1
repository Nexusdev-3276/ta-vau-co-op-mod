# Install Mod "Ta Vau Co-op" + Menu Co-op (hebergeur / rejoindre par code)
# Usage : powershell -ExecutionPolicy Bypass -File Install-Mod.ps1
# 1) Trouve le dossier du jeu tout seul.
# 2) Fusionne les options du mod dans jupiter\settings.json SANS ecraser
#    ton pseudo / ton xuid (backup settings.json.bak la premiere fois).
# 3) Copie le Menu Co-op (server\) + Host-Menu.bat dans le dossier du jeu
#    et cree le raccourci bureau "Menu Co-op MWIII".

$ErrorActionPreference = 'Stop'
$repo = $PSScriptRoot

# --- 1) Recherche du dossier du jeu ---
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
    $found = Get-ChildItem -Path "$env:USERPROFILE\Pictures" -Recurse -Directory -Filter 'Modern Warfare III 1.21' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($found) { $gameRoot = $found.FullName }
}
if (-not $gameRoot) { Write-Output "ERREUR: dossier du jeu introuvable."; exit 1 }
Write-Output "Jeu trouve : $gameRoot"

# --- 2) Fusion settings (garde pseudo/xuid existants) ---
$dest = Join-Path $gameRoot 'jupiter\settings.json'
if (-not (Test-Path $dest)) { Write-Output "ERREUR: $dest introuvable"; exit 1 }
$backup = "$dest.bak"
if (-not (Test-Path $backup)) { Copy-Item $dest $backup; Write-Output "Backup cree : $backup" }

try {
    $mod      = Get-Content (Join-Path $repo 'jupiter\settings.json') -Raw | ConvertFrom-Json
    $existing = Get-Content $dest -Raw | ConvertFrom-Json
    # On ne touche JAMAIS au joueur : pseudo, clan et xuid restent les tiens.
    foreach ($sec in @('server', 'misc')) {
        foreach ($prop in $mod.$sec.PSObject.Properties) {
            $existing.$sec.$($prop.Name) = $prop.Value
        }
    }
    $existing.server.general.sv_cheats      = $true
    $existing.server.general.noclip         = $true
    $existing.server.general.omniMovement   = $true
    $existing.server.general.brJoinInProgress = $true
    $existing.server.mapEnts.customSpawnLists = $true
    $existing.server.mapEnts.customSpawnVars  = $true
    $existing.server.gsc.customGscEnabled     = $true
    $existing.misc.serverBrowser = $true
    $existing.misc.imgui         = $true
    $existing | ConvertTo-Json -Depth 10 | Set-Content $dest -Encoding UTF8
    Write-Output "OK: settings.json fusionne (pseudo conserve : $($existing.player.data.username))."
}
catch {
    Copy-Item (Join-Path $repo 'jupiter\settings.json') $dest -Force
    Write-Output "OK: settings.json remplace (fusion impossible, copie directe)."
}

# --- 3) Menu Co-op + raccourci bureau ---
$serverSrc = Join-Path $repo 'server'
if (Test-Path $serverSrc) {
    $serverDst = Join-Path $gameRoot 'server'
    New-Item -ItemType Directory -Force -Path $serverDst | Out-Null
    Copy-Item (Join-Path $serverSrc '*.py') $serverDst -Force
    Copy-Item (Join-Path $repo 'Host-Menu.bat')  $gameRoot -Force
    if (Test-Path (Join-Path $repo 'StartServer.bat')) {
        Copy-Item (Join-Path $repo 'StartServer.bat') $gameRoot -Force
    }
    $bat = Join-Path $gameRoot 'Host-Menu.bat'
    $lnk = Join-Path ([Environment]::GetFolderPath('Desktop')) 'Menu Co-op MWIII.lnk'
    $shell = New-Object -ComObject WScript.Shell
    $sc = $shell.CreateShortcut($lnk)
    $sc.TargetPath = $bat
    $sc.WorkingDirectory = $gameRoot
    $sc.Description = 'Menu Co-op MWIII - heberger ou rejoindre par code'
    $sc.Save()
    Write-Output "OK: Menu Co-op copie + raccourci bureau cree : $lnk"
}

Write-Output "Termine. Lance le jeu via StartServer.bat, et le menu via Host-Menu.bat."
Write-Output "Guide complet : GUIDE-RADMIN.md (Radmin VPN + code d'invitation)."
