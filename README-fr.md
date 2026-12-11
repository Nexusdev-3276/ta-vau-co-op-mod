# Ta Vau Co-op Mod

Mod simple pour **Modern Warfare III 1.21** (launcher `jupiter`) qui active les options de jeu pour jouer avec des amis :

- `sv_cheats: true` → cheats actifs
- `noclip: true`, `omniMovement: true` → touche **N** pour noclip / téléport
- `customSpawnLists`, `customSpawnVars` → maps personnalisées disponibles
- Backup automatique du `settings.json` original (`settings.json.bak`)

## Installation

1. Git clone ce repo (ou télécharge le ZIP depuis GitHub).
2. Ouvrez `Install-Mod.ps1` avec PowerShell et exécutez-le.
3. Le script copie le `jupiter\settings.json` modifié vers :
   `C:\Users\hazem\Pictures\Modern Warfare III 1.21\Modern Warfare III 1.21\jupiter\settings.json`

## Utilisation
- Connecte-toi avec l'option "Server Browser" puis crée un serveur.
- Le mode co-op fonctionne via le jeu standard + cheats/noclip.

## Remarque
- Ce mod est un simple patch du `settings.json` du launcher. Il n'y a pas de fichiers binaires modifiés.
