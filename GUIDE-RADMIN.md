# Jouer avec ton pote — Radmin VPN + Menu Co-op

> En résumé : **Radmin VPN** fait croire aux deux PC qu'ils sont sur le même
> réseau local. **Le Menu Co-op** crée le lobby : l'hôte reçoit un **code
> d'invitation (6 caractères)**, et c'est l'hôte qui règle la **vitesse du
> serveur pour tout le monde**.

## Ce qu'il faut sur les 2 PC

1. Le jeu MW III 1.21 (ce dossier-ci) + le mod installé (`Install-Mod.ps1`).
2. **Radmin VPN** : https://www.radmin-vpn.com
3. **Python 3** (pour le menu) : https://www.python.org/downloads/
   — coche bien **« Add python.exe to PATH »** pendant l'installation.

## Étape 1 — Radmin VPN (une seule fois)

1. **Toi** : ouvre Radmin VPN → **Créer un réseau** → donne un nom + un mot de passe.
2. **Ton pote** : Radmin VPN → **Rejoindre un réseau** → même nom + même mot de passe.
3. Vous devez tous les deux apparaître **en vert** dans Radmin.
4. Note ton IP Radmin : c'est celle qui commence par **`26.`**
   (le Menu Co-op l'affiche automatiquement dans l'onglet HÉBERGER).

## Étape 2 — Pare-feu Windows (une seule fois, sur les 2 PC)

Si la connexion ne passe pas :

1. Panneau de configuration → Pare-feu Windows → **Autoriser une application**.
2. Ajoute `cod23-cod.exe` (dans le dossier du jeu).
3. Coche **Réseaux privés** ET **Réseaux publics**.

## Étape 3 — Toi tu héberges

1. Double-clique **`Host-Menu.bat`**
   (ou le raccourci bureau **« Menu Co-op MWIII »** créé par l'install).
2. Onglet **HÉBERGER** → **« Démarrer le serveur »**.
3. Un **code de 6 caractères** s'affiche → envoie-le à ton pote.
4. Règle la **vitesse du serveur** (curseur, de `x0.5` à `x3`), la map, le mode…
5. Clique **« Appliquer les réglages »** : la nouvelle vitesse est envoyée
   à **tous les joueurs en même temps**.

## Étape 4 — Ton pote rejoint (sans IP à retenir)

1. Il ouvre **`Host-Menu.bat`** sur son PC.
2. Onglet **REJOINDRE** :
   - **Adresse de l'hôte** : ton IP Radmin (`26.x.x.x`) affichée dans ton menu ;
   - **Code d'invitation** : le code de 6 caractères que tu lui as envoyé ;
   - **Ton pseudo** : comme il veut.
3. **« Rejoindre la partie »** → il reçoit la même vitesse, la même map, le même mode que toi.

> Un mauvais code est refusé : personne d'autre ne peut entrer dans votre partie.

## Étape 5 — Lancer le jeu

Lance le jeu normalement (raccourci bureau **« Modern Warfare III 1.21 »**,
qui lance `StartServer.bat` → `_StartGame_Rel.bat`).
Le mod est déjà actif : noclip touche **N**, menu du jeu touche **INS**.

## La vitesse du serveur, concrètement

- Réglée par **l'hôte uniquement** (un joueur ne peut pas la changer seul).
- Appliquée à **tout le monde** dès que l'hôte clique sur « Appliquer ».
- Enregistrée dans `server\game_settings.json`.
- Valeurs autorisées : de **x0.5** (moitié moins vite) à **x3** (3 fois plus vite).

## Problèmes fréquents

| Problème | Solution |
|---|---|
| « Impossible d'ouvrir le port 27015 » | Un autre programme utilise déjà le menu. Ferme l'ancien menu, ou redémarre le PC. |
| Ton pote ne se connecte pas | Vérifie que vous êtes **en vert** dans Radmin, et que l'IP `26.x.x.x` est la bonne. |
| Le code est refusé | Le code change à chaque démarrage du serveur : renvoie le code actuel. |
| `Host-Menu.bat` se ferme tout de suite | Python n'est pas installé ou pas dans le PATH : réinstalle Python en cochant « Add to PATH ». |
| Vous vous voyez dans Radmin mais pas dans le jeu | Pare-feu Windows : autorise `cod23-cod.exe` (voir Étape 2). |
