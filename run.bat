@echo off
REM Script de lancement pour Network Scanner - Windows
REM

echo ==========================================
echo   NETWORK SCANNER - LANCEMENT
echo ==========================================
echo.

REM Vérifier si Python est installé
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Erreur: Python n'est pas installé
    echo Telechargez-le depuis https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Vérifier si les modules sont présents
if not exist "main.py" (
    echo Erreur: main.py non trouve
    echo Assurez-vous d'etre dans le repertoire modules/
    pause
    exit /b 1
)

REM Lancer l'application
echo Lancement du systeme...
echo.
python main.py

REM Gérer le code de sortie
if %errorlevel% equ 0 (
    echo.
    echo Systeme arrete normalement
) else (
    echo.
    echo Erreur lors de l'execution
    pause
    exit /b 1
)

pause
