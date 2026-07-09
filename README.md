# Network Scanner - Système Complet

Système de scan réseau interactif et avancé pour professionnels de la sécurité.

## 🚀 Installation Rapide

### Linux/Termux
```bash
# Installation automatique
chmod +x install.sh
./install.sh

# Lancement
./run.sh
```

### Windows
```bash
# Installation manuelle
pip install -r requirements.txt

# Lancement
run.bat
```

### Manuel
```bash
# Installer les dépendances
pip install python-nmap

# Installer Nmap
# Termux: pkg install nmap
# Linux: sudo apt install nmap
# Windows: https://nmap.org/download.html

# Lancer
python main.py
```

## 📁 Structure du Système

```
modules/
├── main.py                      # Point d'entrée principal
├── network_scanner.py           # Moteur de scan
├── interactive_scanner_v2.py    # Interface interactive v2.0
├── interactive_scanner.py       # Interface interactive v1.0 (legacy)
├── network_scanner_example.py    # Exemples d'utilisation
├── install.sh                    # Script d'installation (Linux/Termux)
├── run.sh                        # Script de lancement (Linux/Termux)
├── run.bat                       # Script de lancement (Windows)
├── requirements.txt              # Dépendances Python
├── README.md                     # Ce fichier
├── README_V2.md                  # Documentation v2.0
├── README_INTERACTIVE.md         # Documentation interface
└── SUGGESTIONS_AMELIORATION.md   # Suggestions d'améliorations
```

## 🎯 Fonctionnalités Principales

### Moteur de Scan (`network_scanner.py`)
- Scan de réseau avec détection d'hôtes
- Scan de ports personnalisés
- Découverte d'hôtes (ping sweep)
- Analyse détaillée de services
- Validation des entrées
- Logging structuré
- Gestion d'erreurs avancée

### Interface Interactive v2.0 (`interactive_scanner_v2.py`)
- Interface colorée avec ANSI
- Navigation au clavier (flèches, WASD, raccourcis numériques)
- Historique des saisies
- Favoris automatiques
- Pagination des résultats
- Export multi-format (JSON, CSV, TXT, HTML)
- Filtrage et tri des résultats
- Comparaison de scans
- Scan de vulnérabilités
- Détection d'OS
- Configuration utilisateur
- Cache des résultats

## 🔧 Configuration

Le système crée automatiquement un répertoire de configuration:
```
~/.network_scanner/
├── config.json      # Configuration utilisateur
└── scanner.log      # Logs d'activité
```

### Configuration par défaut
```json
{
  "default_port_range": "1-1024",
  "default_timeout": 30,
  "max_threads": 10,
  "enable_colors": true,
  "log_level": "INFO",
  "favorite_targets": [],
  "scan_profiles": {
    "quick": "1-100",
    "common": "1-1024",
    "full": "1-65535"
  }
}
```

## 🎮 Utilisation

### Lancement du système complet
```bash
python main.py
```

Le système vérifie automatiquement:
- Version Python (3.7+ requis)
- Modules requis
- Dépendances Python
- Installation Nmap
- Configuration

### Contrôles de l'interface
- **↑↓ ou W/S** - Navigation
- **←→ ou A/D** - Navigation alternative
- **1-9** - Raccourcis numériques
- **Entrée** - Sélectionner
- **Q** - Quitter
- **↑/↓ en saisie** - Historique

## 📊 Scans Disponibles

1. **Scanner un réseau** - Scan complet avec hôtes et ports
2. **Scanner des ports spécifiques** - Ports personnalisés
3. **Découvrir les hôtes** - Ping sweep
4. **Infos service détaillées** - Analyse approfondie
5. **Scanner vulnérabilités** - Détection basique
6. **Détection OS** - OS fingerprinting
7. **Historique & Favoris** - Gestion des cibles
8. **Configuration** - Paramètres

## 💾 Export des Résultats

- **JSON** - Intégration avec d'autres outils
- **CSV** - Analyse dans Excel/Google Sheets
- **TXT** - Documentation
- **HTML** - Rapports stylisés avec graphiques

## 🔒 Sécurité

- Validation stricte des entrées
- Sanitization des commandes
- Logging des actions
- Pas d'exécution de code arbitraire
- Limitation de la portée des scans

## 📱 Compatibilité

- ✅ **Termux** (Android)
- ✅ **Linux** (Ubuntu, Debian, Arch, etc.)
- ✅ **Windows** (10, 11)
- ✅ **macOS**

## 🐛 Dépannage

### Problèmes courants

**Nmap non trouvé**
```bash
# Termux
pkg install nmap

# Linux
sudo apt install nmap

# Windows
# Télécharger depuis https://nmap.org/download.html
```

**Permissions refusées**
```bash
# Certains scans nécessitent des droits root
sudo python main.py
```

**Couleurs ne s'affichent pas**
```bash
export NO_COLOR=1
python main.py
```

**Dépendances manquantes**
```bash
pip install -r requirements.txt
```

## 📝 Logs

Les logs sont stockés dans `~/.network_scanner/scanner.log`:
```bash
# Voir les logs en temps réel
tail -f ~/.network_scanner/scanner.log
```

## 🔄 Mise à jour

Pour mettre à jour le système:
```bash
# Mettre à jour les dépendances
pip install --upgrade python-nmap

# Mettre à jour Nmap
pkg upgrade nmap  # Termux
sudo apt upgrade nmap  # Linux
```

## 📚 Documentation Supplémentaire

- `README_V2.md` - Documentation complète de la v2.0
- `README_INTERACTIVE.md` - Guide de l'interface
- `SUGGESTIONS_AMELIORATION.md` - Suggestions d'améliorations
- `network_scanner_example.py` - Exemples d'utilisation

## 🎓 Pour les Hackers

### Tips avancés
1. Utilisez les profils de scan pour gagner du temps
2. Activez le logging pour documenter vos tests
3. Exportez en HTML pour des rapports professionnels
4. Comparez les scans pour détecter les changements
5. Utilisez les favoris pour les cibles récurrentes
6. Filtrez les résultats pour focus sur ce qui compte
7. Cachez les résultats pour éviter les scans répétés

### Workflows typiques

**Reconnaissance initiale**
1. Scanner le réseau: `192.168.1.0/24`
2. Découvrir les hôtes actifs
3. Scanner les ports communs sur les hôtes trouvés
4. Analyser les services intéressants

**Test de vulnérabilités**
1. Scanner les ports ouverts
2. Identifier les services vulnérables
3. Scanner les vulnérabilités spécifiques
4. Exporter les résultats en HTML

**Surveillance continue**
1. Effectuer un scan initial
2. Programmer des scans réguliers
3. Comparer les résultats pour détecter les changements
4. Alertes sur nouveaux services/ports

## ⚠️ Avertissement Légal

Ce logiciel est fourni à des fins éducatives et de test de sécurité uniquement. L'utilisateur est entièrement responsable de l'utilisation légale de ces outils. L'utilisation non autorisée de ce logiciel sur des réseaux dont vous n'êtes pas propriétaire ou sans permission explicite est illégale.

## 🤝 Support

Pour les bugs et suggestions:
- Consultez `SUGGESTIONS_AMELIORATION.md`
- Vérifiez les logs dans `~/.network_scanner/scanner.log`
- Assurez-vous que toutes les dépendances sont installées

## 📄 Licence

Ce projet est open-source et disponible à des fins éducatives.

---

**Version:** 2.0  
**Date:** 2026-07-09  
**Compatibilité:** Termux, Linux, Windows, macOS  
**Python:** 3.7+
