# Ta Vau Co-op — MW III 1.21 + Menu Co-op

Mod simple pour **Modern Warfare III 1.21** (launcher `jupiter`) pour jouer
avec tes potes en **LAN / Radmin VPN**, sans donner ton IP :

- **Menu Co-op** (`Host-Menu.bat`) : l'hôte démarre un serveur et reçoit un
  **code d'invitation à 6 caractères**. Les potes rejoignent avec ce code.
- **Vitesse du serveur réglable par l'hôte** (x0.5 à x3) : elle s'applique
  à **tout le monde** en même temps, personne ne peut la changer seul.
- Réglages de partie par l'hôte : mode, map, joueurs max, durée.
- Mod launcher : `sv_cheats`, `noclip` (touche **N**), `omniMovement`,
  `serverBrowser`, `imgui` actifs dans `jupiter\settings.json`
  (ton pseudo et ton xuid sont conservés, backup `settings.json.bak`).

## Installation (pour toi et pour ton pote)

1. Clone ce repo (ou télécharge le ZIP depuis GitHub).
2. Python 3 est requis pour le menu : https://www.python.org/downloads/
   (coche « Add python.exe to PATH »).
3. Lance l'installation :

```powershell
powershell -ExecutionPolicy Bypass -File Install-Mod.ps1
```

Le script trouve le dossier du jeu tout seul, fusionne le mod dans les
settings, copie le menu et crée le raccourci bureau **« Menu Co-op MWIII »**.

## Jouer ensemble

→ Suis le **[GUIDE-RADMIN.md](GUIDE-RADMIN.md)** (Radmin VPN en 5 étapes) :

1. Vous deux sous Radmin VPN (même réseau privé, en vert).
2. Toi : `Host-Menu.bat` → onglet **HÉBERGER** → « Démarrer le serveur » →
   tu obtiens ton code.
3. Ton pote : `Host-Menu.bat` → onglet **REJOINDRE** → ton IP Radmin
   (`26.x.x.x`) + le code → « Rejoindre la partie ».
4. Toi : règle la **vitesse du serveur**, la map, le mode → « Appliquer ».
5. Lancez le jeu via le raccourci bureau **« Modern Warfare III 1.21 »**.

## Contenu du repo

| Fichier | À quoi ça sert |
|---|---|
| `Install-Mod.ps1` | Installe tout, trouve le jeu, raccourci bureau |
| `Host-Menu.bat` | Ouvre le Menu Co-op (héberger / rejoindre) |
| `server\coop_menu.py` | Interface du menu (Python/Tkinter) |
| `server\coop_server.py` | Serveur d'hôte : lobby, code, diffusion des réglages |
| `server\game_settings.py` | Réglages partagés (vitesse x0.5–x3, map, mode…) |
| `server\test_coop.py` | Tests automatiques (`python server\test_coop.py`) |
| `jupiter\settings.json` | Options du mod pour le launcher |
| `StartServer.bat` / `Lancer-MWIII.bat` | Lancement du jeu |

## Remarque

Le menu est un outil de lobby séparé du jeu : il synchronise les réglages
entre tous les joueurs et enregistre `server\game_settings.json`.
Il ne modifie pas le binaire du jeu.
