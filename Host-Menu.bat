@echo off
rem Menu Co-op MW III : heberger un serveur (ou rejoindre avec un code)
rem Vitesse du serveur reglee par l'hote, appliquee a TOUT le monde.
cd /d "%~dp0"
where py >nul 2>&1
if %errorlevel%==0 (
    py -3 "%~dp0server\coop_menu.py" %*
) else (
    python "%~dp0server\coop_menu.py" %*
)
if %errorlevel% neq 0 (
    echo.
    echo Erreur : Python introuvable ou menu ferme en erreur.
    echo Installe Python depuis https://www.python.org/downloads/ ^(coche "Add to PATH"^)
    pause
)
exit /b
