# Ta Vau Co-op Mod

Simple mod for **Modern Warfare III 1.21** (jupiter launcher) that enables game options for co-op with friends:

- `sv_cheats: true` → cheats active
- `noclip: true`, `omniMovement: true` → press **N** for noclip / teleport
- `customSpawnLists`, `customSpawnVars` → custom maps available
- Automatic backup of the original `settings.json` (`settings.json.bak`)

## Installation

1. Git clone this repo (or download the ZIP from GitHub).
2. Open `Install-Mod.ps1` with PowerShell and execute it.
3. The script finds the game folder automatically and copies the modified `jupiter\settings.json`.

## Usage
- Connect via the "Server Browser" option, then create a server.
- Co-op mode works via the standard game + cheats/noclip.

## Note
- This mod is a simple patch of the launcher's `settings.json`. No binary files are modified.
