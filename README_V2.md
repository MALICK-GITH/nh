# Network Scanner Interactif v2.0

Version améliorée avec toutes les fonctionnalités avancées pour les hackers professionnels.

## 🚀 Nouveautés de la v2.0

### Interface Améliorée
- **Interface colorée** avec support ANSI (désactivable via NO_COLOR)
- **Caractères Unicode** pour une meilleure présentation
- **Barre de progression** en temps réel pendant les scans
- **Pagination** des résultats pour les grands scans
- **Raccourcis numériques** (1-9) pour sélection rapide

### Fonctionnalités de Scan
- **Scans asynchrones** avec threading
- **Scan de vulnérabilités** basique avec scripts Nmap
- **Détection d'OS** (OS fingerprinting)
- **Cache des résultats** pour éviter les scans répétés
- **Comparaison de scans** pour détecter les changements

### Gestion des Entrées
- **Historique des saisies** (navigation avec ↑/↓)
- **Auto-complétion** avec favoris
- **Validation stricte** des IP, réseaux et ports
- **Sanitization** des entrées pour la sécurité

### Export des Résultats
- **Export JSON** pour l'intégration avec d'autres outils
- **Export CSV** pour l'analyse dans Excel/Google Sheets
- **Export TXT** pour la documentation
- **Export HTML** avec rapport stylisé et graphiques

### Analyse Avancée
- **Filtrage** par IP, port ou service
- **Tri** des résultats par différents critères
- **Comparaison** entre deux scans
- **Statistiques** et résumés automatiques

### Configuration
- **Fichier de configuration** utilisateur (`~/.network_scanner/config.json`)
- **Profils de scan** prédéfinis (quick, common, full)
- **Favoris** pour les cibles fréquentes
- **Personnalisation** des paramètres

### Logging
- **Journalisation** complète des actions
- **Logs structurés** avec timestamps
- **Rotation automatique** des logs
- **Fichier de log** dans `~/.network_scanner/scanner.log`

## 📦 Installation

### Dépendances
```bash
pip install python-nmap
```

### Nmap
```bash
# Termux
pkg install nmap

# Linux/Debian
sudo apt install nmap

# Arch Linux
sudo pacman -S nmap
```

## 🎮 Utilisation

### Lancement
```bash
python interactive_scanner_v2.py
```

### Contrôles
- **↑↓ ou W/S** - Navigation dans le menu
- **←→ ou A/D** - Navigation alternative
- **1-9** - Raccourcis numériques
- **Entrée** - Sélectionner/Valider
- **Q** - Quitter
- **↑/↓ en saisie** - Historique
- **Backspace** - Effacer

### Menu Principal
1. **Scanner un réseau** - Scan complet avec détection d'hôtes et ports
2. **Scanner des ports spécifiques** - Scan de ports personnalisés
3. **Découvrir les hôtes** - Ping sweep pour trouver les hôtes actifs
4. **Infos service détaillées** - Analyse approfondie d'un service
5. **Scanner vulnérabilités** - Détection de vulnérabilités basique
6. **Détection OS** - Identification du système d'exploitation
7. **Historique & Favoris** - Gestion des cibles fréquentes
8. **Configuration** - Paramètres et profils
9. **Quitter** - Sortir de l'application

### Actions sur les Résultats
- **[E]** - Exporter (JSON, CSV, TXT, HTML)
- **[N/P]** - Page suivante/précédente
- **[F]** - Filtrer (par IP, port, service)
- **[T]** - Trier (par IP, port, état)
- **[C]** - Comparer avec un scan précédent
- **[R]** - Retour au menu
- **[Q]** - Quitter

## 🔧 Configuration

Le fichier de configuration se trouve dans `~/.network_scanner/config.json`:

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

## 📊 Exemples d'Utilisation

### Scan Rapide d'un Réseau
1. Sélectionner "Scanner un réseau"
2. Entrer: `192.168.1.0/24`
3. Attendre les résultats
4. Naviguer avec N/P pour pagination
5. Exporter avec E

### Analyse de Vulnérabilités
1. Sélectionner "Scanner vulnérabilités"
2. Entrer la cible: `127.0.0.1`
3. Examiner les résultats
4. Exporter en HTML pour un rapport

### Comparaison de Scans
1. Effectuer un scan initial
2. Effectuer un deuxième scan après modifications
3. Sélectionner "Comparer" dans les résultats
4. Choisir les deux scans à comparer
5. Voir les différences (nouveaux hôtes, ports ouverts/fermés)

## 🔒 Sécurité

- **Validation stricte** de toutes les entrées
- **Sanitization** des commandes
- **Logging** des actions pour audit
- **Limitation** de la portée des scans
- **Pas d'exécution** de code arbitraire

## 📱 Compatibilité

- ✅ **Termux** (Android) - Détection automatique
- ✅ **Linux** (Ubuntu, Debian, Arch, etc.)
- ✅ **Windows** (avec msvcrt)
- ✅ **macOS** (avec tty/termios)

## 🐛 Dépannage

### Couleurs ne s'affichent pas
```bash
export NO_COLOR=1
python interactive_scanner_v2.py
```

### Nmap non trouvé
```bash
# Vérifier l'installation
which nmap

# Installer si nécessaire
pkg install nmap  # Termux
sudo apt install nmap  # Linux
```

### Permissions refusées
```bash
# Certains scans nécessitent des droits root
sudo python interactive_scanner_v2.py
```

## 📝 Logs

Les logs sont stockés dans `~/.network_scanner/scanner.log`:

```bash
# Voir les logs en temps réel
tail -f ~/.network_scanner/scanner.log
```

## 🎯 Tips pour Hackers

1. **Utilisez les profils de scan** pour gagner du temps
2. **Activez le logging** pour documenter vos tests
3. **Exportez en HTML** pour des rapports professionnels
4. **Comparez les scans** pour détecter les changements
5. **Utilisez les favoris** pour les cibles récurrentes
6. **Filtrez les résultats** pour focus sur ce qui compte
7. **Cachez les résultats** pour éviter les scans répétés

## 🔄 Migration depuis v1.0

La v2.0 est rétrocompatible. Vous pouvez continuer à utiliser `network_scanner.py` et `interactive_scanner.py` pour les fonctionnalités de base.

Pour migrer:
1. Copiez vos favoris manuellement
2. Ajustez votre configuration si nécessaire
3. Profitez des nouvelles fonctionnalités!

## 📄 Licence

Ce projet est fourni à des fins éducatives et de test de sécurité uniquement. L'utilisateur est responsable de l'utilisation légale de ces outils.

## 🤝 Contribution

Pour reporter des bugs ou suggérer des améliorations, consultez le fichier `SUGGESTIONS_AMELIORATION.md`.

---

**Version:** 2.0  
**Date:** 2026-07-09  
**Auteur:** Cascade AI Assistant  
**Compatibilité:** Termux, Linux, Windows, macOS
