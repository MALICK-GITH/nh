#!/bin/bash
# Script d'installation pour Network Scanner
# Compatible Termux et Linux

echo "=========================================="
echo "  INSTALLATION NETWORK SCANNER"
echo "=========================================="
echo ""

# Détection de l'environnement
if [ -d "/data/data/com.termux" ]; then
    echo "Environnement: Termux détecté"
    PKG_MANAGER="pkg"
else
    echo "Environnement: Linux"
    PKG_MANAGER="apt"
fi

echo ""
echo "1/4 - Installation de Nmap..."
if command -v nmap &> /dev/null; then
    echo "✓ Nmap déjà installé"
else
    echo "Installation de Nmap..."
    if [ "$PKG_MANAGER" = "pkg" ]; then
        pkg install -y nmap
    else
        sudo apt install -y nmap
    fi
    
    if command -v nmap &> /dev/null; then
        echo "✓ Nmap installé avec succès"
    else
        echo "✗ Erreur lors de l'installation de Nmap"
        exit 1
    fi
fi

echo ""
echo "2/4 - Installation des dépendances Python..."
if command -v pip3 &> /dev/null; then
    PIP_CMD="pip3"
elif command -v pip &> /dev/null; then
    PIP_CMD="pip"
else
    echo "✗ pip non trouvé. Installation de pip..."
    if [ "$PKG_MANAGER" = "pkg" ]; then
        pkg install -y python
    else
        sudo apt install -y python3-pip
    fi
    PIP_CMD="pip3"
fi

echo "Installation de python-nmap..."
$PIP_CMD install -q python-nmap

if python3 -c "import nmap" 2>/dev/null; then
    echo "✓ python-nmap installé avec succès"
else
    echo "✗ Erreur lors de l'installation de python-nmap"
    exit 1
fi

echo ""
echo "3/4 - Création du répertoire de configuration..."
CONFIG_DIR="$HOME/.network_scanner"
mkdir -p "$CONFIG_DIR"
echo "✓ Répertoire créé: $CONFIG_DIR"

echo ""
echo "4/4 - Configuration des permissions..."
chmod +x main.py 2>/dev/null
chmod +x interactive_scanner_v2.py 2>/dev/null
echo "✓ Permissions configurées"

echo ""
echo "=========================================="
echo "  INSTALLATION TERMINÉE AVEC SUCCÈS"
echo "=========================================="
echo ""
echo "Pour lancer l'application:"
echo "  python3 main.py"
echo ""
echo "Ou utilisez le script de lancement:"
echo "  ./run.sh"
echo ""
