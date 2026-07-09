# Network Scanner Interactif

Interface interactive pour le NetworkScanner avec navigation au clavier.

## Installation des dépendances

### Termux
```bash
pkg install python nmap
pip install python-nmap
```

### Linux
```bash
sudo apt install nmap
pip install python-nmap
```

## Utilisation

Lancer l'interface interactive:
```bash
python interactive_scanner.py
```

## Contrôles

### Navigation principale
- **↑ / W** : Monter dans le menu
- **↓ / S** : Descendre dans le menu  
- **← / A** : Option précédente
- **→ / D** : Option suivante
- **Entrée** : Sélectionner/Valider
- **Q** : Quitter

### Mode saisie
- **Clavier** : Entrer du texte
- **Backspace** : Effacer
- **Entrée** : Valider
- **Q** : Annuler

## Fonctionnalités

1. **Scanner un réseau** - Scan complet d'un réseau avec détection des hôtes et ports
2. **Scanner des ports spécifiques** - Scan de ports personnalisés sur une cible
3. **Découvrir les hôtes** - Ping sweep pour trouver les hôtes actifs
4. **Infos service détaillées** - Analyse approfondie d'un service spécifique

## Exemples de saisie

- **Réseau**: `192.168.1.0/24` ou `127.0.0.1`
- **Ports**: `22,80,443` ou `1-1024`
- **Port unique**: `80` ou `443`

## Compatibilité

- ✅ Termux (Android)
- ✅ Linux (Ubuntu, Debian, etc.)
- ✅ Windows (avec limitations)
