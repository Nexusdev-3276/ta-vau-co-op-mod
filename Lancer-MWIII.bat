@echo off
rem Lance le jeu MW III 1.21 directement (mode co-op actif via settings)
cd /d "%~dp0"
_StartGame_Rel.bat %*
exit /b
