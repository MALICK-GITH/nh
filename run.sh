#!/bin/bash
# Script de lancement pour Network Scanner
# Compatible Termux et Linux

echo "=========================================="
echo "  NETWORK SCANNER - LANCEMENT"
echo "=========================================="
echo ""

# Vérifier si Python est installé
if ! command -v python3 &> /dev/null; then
    echo "Erreur: Python 3 n'est pas installé"
    echo "Installez-le avec: pkg install python (Termux) ou sudo apt install python3 (Linux)"
    exit 1
fi

# Vérifier si les modules sont présents
if [ ! -f "main.py" ]; then
    echo "Erreur: main.py non trouvé"
    echo "Assurez-vous d'être dans le répertoire modules/"
    exit 1
fi

# Lancer l'application
echo "Lancement du système..."
echo ""
python3 main.py

# Gérer le code de sortie
if [ $? -eq 0 ]; then
    echo ""
    echo "Système arrêté normalement"
else
    echo ""
    echo "Erreur lors de l'exécution"
    exit 1
fi
