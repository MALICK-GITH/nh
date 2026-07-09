#!/usr/bin/env python3
"""
Point d'entrée principal pour le Network Scanner
Lance tous les systèmes et composants automatiquement
"""

import sys
import os
import subprocess
import logging
from pathlib import Path

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class SystemLauncher:
    def __init__(self):
        self.modules_dir = Path(__file__).parent
        self.config_dir = Path.home() / '.network_scanner'
        self.required_python_version = (3, 7)
        
    def check_python_version(self):
        """Vérifie la version de Python"""
        current_version = sys.version_info[:2]
        if current_version < self.required_python_version:
            logger.error(f"Python {self.required_python_version[0]}.{self.required_python_version[1]}+ requis, version actuelle: {current_version[0]}.{current_version[1]}")
            return False
        logger.info(f"Version Python OK: {current_version[0]}.{current_version[1]}")
        return True
    
    def check_dependencies(self):
        """Vérifie les dépendances Python"""
        required_packages = ['nmap']
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package)
                logger.info(f"Package {package} OK")
            except ImportError:
                missing_packages.append(package)
                logger.warning(f"Package {package} manquant")
        
        if missing_packages:
            logger.error(f"Packages manquants: {', '.join(missing_packages)}")
            logger.info("Installation en cours...")
            self.install_dependencies(missing_packages)
            return False
        
        return True
    
    def install_dependencies(self, packages):
        """Installe les dépendances manquantes"""
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install'
            ] + packages)
            logger.info("Installation terminée avec succès")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Erreur lors de l'installation: {e}")
            logger.info("Veuillez installer manuellement: pip install " + " ".join(packages))
            return False
    
    def check_nmap(self):
        """Vérifie si nmap est installé"""
        try:
            result = subprocess.run(['nmap', '--version'], 
                                  capture_output=True, 
                                  text=True)
            if result.returncode == 0:
                logger.info("Nmap est installé")
                return True
        except FileNotFoundError:
            pass
        
        logger.warning("Nmap n'est pas installé")
        self.offer_nmap_install()
        return False
    
    def offer_nmap_install(self):
        """Propose d'installer nmap"""
        IS_TERMUX = os.path.exists('/data/data/com.termux')
        IS_LINUX = sys.platform.startswith('linux')
        
        logger.info("Installation de Nmap requise")
        
        if IS_TERMUX:
            logger.info("Sur Termux: pkg install nmap")
        elif IS_LINUX:
            logger.info("Sur Linux: sudo apt install nmap")
        elif sys.platform == 'darwin':
            logger.info("Sur macOS: brew install nmap")
        else:
            logger.info("Sur Windows: Téléchargez depuis https://nmap.org/download.html")
        
        response = input("Voulez-vous installer Nmap maintenant? (o/n): ")
        if response.lower() == 'o':
            self.install_nmap()
    
    def install_nmap(self):
        """Installe nmap selon le système"""
        IS_TERMUX = os.path.exists('/data/data/com.termux')
        
        try:
            if IS_TERMUX:
                subprocess.run(['pkg', 'install', '-y', 'nmap'], check=True)
            elif sys.platform.startswith('linux'):
                subprocess.run(['sudo', 'apt', 'install', '-y', 'nmap'], check=True)
            elif sys.platform == 'darwin':
                subprocess.run(['brew', 'install', 'nmap'], check=True)
            else:
                logger.error("Installation automatique non supportée sur ce système")
                return False
            
            logger.info("Nmap installé avec succès")
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Erreur lors de l'installation de Nmap: {e}")
            return False
    
    def setup_config_directory(self):
        """Crée le répertoire de configuration"""
        self.config_dir.mkdir(exist_ok=True)
        logger.info(f"Répertoire de configuration: {self.config_dir}")
        
        # Crée le fichier de configuration par défaut s'il n'existe pas
        config_file = self.config_dir / 'config.json'
        if not config_file.exists():
            default_config = {
                'default_port_range': '1-1024',
                'default_timeout': 30,
                'max_threads': 10,
                'enable_colors': True,
                'log_level': 'INFO',
                'favorite_targets': [],
                'scan_profiles': {
                    'quick': '1-100',
                    'common': '1-1024',
                    'full': '1-65535'
                }
            }
            
            import json
            with open(config_file, 'w') as f:
                json.dump(default_config, f, indent=2)
            logger.info("Configuration par défaut créée")
    
    def check_modules(self):
        """Vérifie que tous les modules sont présents"""
        required_modules = [
            'network_scanner.py',
            'interactive_scanner_v2.py'
        ]
        
        missing_modules = []
        for module in required_modules:
            module_path = self.modules_dir / module
            if not module_path.exists():
                missing_modules.append(module)
                logger.error(f"Module manquant: {module}")
            else:
                logger.info(f"Module OK: {module}")
        
        if missing_modules:
            logger.error(f"Modules manquants: {', '.join(missing_modules)}")
            return False
        
        return True
    
    def launch_interactive_scanner(self):
        """Lance le scanner interactif"""
        try:
            logger.info("Lancement du scanner interactif v2.0...")
            
            # Import du module interactif
            sys.path.insert(0, str(self.modules_dir))
            from interactive_scanner_v2 import InteractiveScannerV2
            
            # Lancement de l'application
            app = InteractiveScannerV2()
            app.run()
            
        except Exception as e:
            logger.error(f"Erreur lors du lancement: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        return True
    
    def run(self):
        """Point d'entrée principal"""
        print("=" * 60)
        print("     NETWORK SCANNER - LANCEMENT DU SYSTÈME")
        print("=" * 60)
        print()
        
        # Vérifications préliminaires
        checks = [
            ("Version Python", self.check_python_version),
            ("Modules requis", self.check_modules),
            ("Dépendances Python", self.check_dependencies),
            ("Installation Nmap", self.check_nmap),
            ("Configuration", self.setup_config_directory)
        ]
        
        all_passed = True
        for check_name, check_func in checks:
            print(f"Vérification: {check_name}...", end=" ")
            try:
                result = check_func()
                if result:
                    print("✓ OK")
                else:
                    print("✗ ÉCHEC")
                    all_passed = False
            except Exception as e:
                print(f"✗ ERREUR: {e}")
                all_passed = False
        
        print()
        
        if not all_passed:
            logger.error("Certaines vérifications ont échoué")
            response = input("Voulez-vous continuer malgré tout? (o/n): ")
            if response.lower() != 'o':
                logger.info("Arrêt du système")
                return
        
        # Lancement de l'application
        print("=" * 60)
        print("     SYSTÈME PRÊT - LANCEMENT DE L'INTERFACE")
        print("=" * 60)
        print()
        
        try:
            self.launch_interactive_scanner()
        except KeyboardInterrupt:
            print("\nInterruption par l'utilisateur")
            logger.info("Arrêt demandé par l'utilisateur")
        except Exception as e:
            logger.error(f"Erreur critique: {e}")
            import traceback
            traceback.print_exc()
        
        logger.info("Système arrêté")

def main():
    """Fonction main"""
    launcher = SystemLauncher()
    launcher.run()

if __name__ == "__main__":
    main()
