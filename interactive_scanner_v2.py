#!/usr/bin/env python3
"""
Interface interactive avancée pour NetworkScanner
Navigation au clavier: Flèches (↑↓←→), Entrée pour sélectionner, Q pour quitter
Compatible Termux et Linux
Version 2.0 - Toutes les améliorations intégrées
"""

import sys
import os
import json
import csv
import re
import ipaddress
import logging
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from network_scanner import NetworkScanner

# Configuration des couleurs
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'
    
    @staticmethod
    def disable():
        Colors.HEADER = ''
        Colors.BLUE = ''
        Colors.CYAN = ''
        Colors.GREEN = ''
        Colors.YELLOW = ''
        Colors.RED = ''
        Colors.BOLD = ''
        Colors.UNDERLINE = ''
        Colors.END = ''

# Désactiver les couleurs si pas supporté
if not sys.stdout.isatty() or os.environ.get('NO_COLOR'):
    Colors.disable()

# Détection de l'environnement
IS_TERMUX = os.path.exists('/data/data/com.termux')
IS_LINUX = sys.platform.startswith('linux')

# Configuration du logging
def setup_logging():
    log_dir = Path.home() / '.network_scanner'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / 'scanner.log'
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# Validation des entrées
class InputValidator:
    @staticmethod
    def validate_ip(ip: str) -> bool:
        try:
            ipaddress.ip_address(ip)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_network(network: str) -> bool:
        try:
            ipaddress.ip_network(network, strict=False)
            return True
        except ValueError:
            return False
    
    @staticmethod
    def validate_port(port: str) -> bool:
        try:
            port_num = int(port)
            return 1 <= port_num <= 65535
        except ValueError:
            return False
    
    @staticmethod
    def validate_port_range(ports: str) -> bool:
        # Formats acceptés: "80", "22,80,443", "1-1024", "22,80,443,8000-9000"
        parts = ports.split(',')
        for part in parts:
            if '-' in part:
                start, end = part.split('-')
                if not (InputValidator.validate_port(start) and InputValidator.validate_port(end)):
                    return False
            else:
                if not InputValidator.validate_port(part):
                    return False
        return True
    
    @staticmethod
    def sanitize_input(input_str: str) -> str:
        # Supprime les caractères dangereux
        return re.sub(r'[;&|`$()]', '', input_str.strip())

# Gestionnaire de configuration
class ConfigManager:
    def __init__(self):
        self.config_dir = Path.home() / '.network_scanner'
        self.config_file = self.config_dir / 'config.json'
        self.config = self.load_config()
    
    def load_config(self) -> Dict:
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
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                logger.error(f"Erreur chargement config: {e}")
        
        return default_config
    
    def save_config(self):
        self.config_dir.mkdir(exist_ok=True)
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def add_favorite(self, target: str):
        if target not in self.config['favorite_targets']:
            self.config['favorite_targets'].append(target)
            self.save_config()
    
    def get_favorites(self) -> List[str]:
        return self.config['favorite_targets']

# Export des résultats
class ResultExporter:
    @staticmethod
    def export_json(result: Dict, filename: str):
        with open(filename, 'w') as f:
            json.dump(result, f, indent=2)
    
    @staticmethod
    def export_csv(result: Dict, filename: str):
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            
            if 'hosts' in result:
                writer.writerow(['IP', 'Hostname', 'State', 'Ports'])
                for host in result['hosts']:
                    ports = ','.join([f"{p['port']}/{p['protocol']}" for p in host['ports']])
                    writer.writerow([host['ip'], host['hostname'], host['state'], ports])
            
            elif 'ports' in result:
                writer.writerow(['Port', 'Protocol', 'State', 'Service', 'Version'])
                for port in result['ports']:
                    writer.writerow([port['port'], port['protocol'], port['state'], 
                                    port['service'], port['version']])
    
    @staticmethod
    def export_txt(result: Dict, filename: str):
        with open(filename, 'w') as f:
            f.write(f"Network Scanner Result - {datetime.now()}\n")
            f.write("=" * 60 + "\n\n")
            f.write(json.dumps(result, indent=2))
    
    @staticmethod
    def export_html(result: Dict, filename: str):
        """Génère un rapport HTML stylisé"""
        html_template = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Network Scanner Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        h1 {{ color: #333; border-bottom: 3px solid #4CAF50; padding-bottom: 10px; }}
        h2 {{ color: #666; margin-top: 30px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
        .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 15px; margin: 20px 0; }}
        .stat-card {{ background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid #4CAF50; }}
        .stat-value {{ font-size: 24px; font-weight: bold; color: #333; }}
        .stat-label {{ color: #666; font-size: 14px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th {{ background: #4CAF50; color: white; padding: 12px; text-align: left; }}
        td {{ padding: 10px; border-bottom: 1px solid #ddd; }}
        tr:hover {{ background: #f5f5f5; }}
        .port-open {{ color: #4CAF50; font-weight: bold; }}
        .port-closed {{ color: #f44336; }}
        .tag {{ display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 12px; margin: 2px; }}
        .tag-service {{ background: #2196F3; color: white; }}
        .tag-state {{ background: #FF9800; color: white; }}
        .timestamp {{ color: #999; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Network Scanner Report</h1>
            <p class="timestamp">Généré le: {timestamp}</p>
        </div>
        
        <div class="stats">
            <div class="stat-card">
                <div class="stat-value">{total_hosts}</div>
                <div class="stat-label">Hôtes détectés</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{total_ports}</div>
                <div class="stat-label">Ports ouverts</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{scan_duration}</div>
                <div class="stat-label">Durée du scan</div>
            </div>
        </div>
        
        {content}
        
        <div style="margin-top: 40px; padding-top: 20px; border-top: 1px solid #ddd; color: #999; font-size: 12px;">
            <p>Généré par Network Scanner v2.0 - Interface interactive avancée</p>
        </div>
    </div>
</body>
</html>
"""
        
        content = ""
        total_hosts = 0
        total_ports = 0
        
        if 'hosts' in result:
            total_hosts = len(result['hosts'])
            content += "<h2>Hôtes détectés</h2>"
            content += "<table><thead><tr><th>IP</th><th>Hostname</th><th>État</th><th>Ports ouverts</th></tr></thead><tbody>"
            
            for host in result['hosts']:
                total_ports += len(host['ports'])
                ports_html = ", ".join([
                    f'<span class="tag tag-service">{p["port"]}/{p["protocol"]}</span>'
                    for p in host['ports'][:5]
                ])
                if len(host['ports']) > 5:
                    ports_html += f" <span class=\"tag tag-state\">+{len(host['ports']) - 5}</span>"
                
                content += f"""
                <tr>
                    <td><strong>{host['ip']}</strong></td>
                    <td>{host['hostname'] or 'N/A'}</td>
                    <td><span class="tag tag-state">{host['state']}</span></td>
                    <td>{ports_html}</td>
                </tr>
                """
            
            content += "</tbody></table>"
        
        elif 'ports' in result:
            total_ports = len(result['ports'])
            content += "<h2>Ports détectés</h2>"
            content += "<table><thead><tr><th>Port</th><th>Protocole</th><th>État</th><th>Service</th><th>Version</th></tr></thead><tbody>"
            
            for port in result['ports']:
                state_class = "port-open" if port['state'] == 'open' else "port-closed"
                content += f"""
                <tr>
                    <td><strong>{port['port']}</strong></td>
                    <td>{port['protocol']}</td>
                    <td class="{state_class}">{port['state']}</td>
                    <td>{port['service']}</td>
                    <td>{port['version'] or 'N/A'}</td>
                </tr>
                """
            
            content += "</tbody></table>"
        
        html_content = html_template.format(
            timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            total_hosts=total_hosts,
            total_ports=total_ports,
            scan_duration="N/A",
            content=content
        )
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)

# Scanner avec threading et progression
class AdvancedScanner(NetworkScanner):
    def __init__(self, progress_callback=None):
        super().__init__()
        self.progress_callback = progress_callback
        self._stop_flag = False
    
    def stop(self):
        self._stop_flag = True
    
    def scan_async(self, target: str, port_range: str = '1-1024') -> Dict[str, Any]:
        """Scan asynchrone avec callback de progression"""
        def scan_thread():
            if self.progress_callback:
                self.progress_callback(0, "Initialisation...")
            
            result = self.scan(target, port_range)
            
            if self.progress_callback:
                self.progress_callback(100, "Terminé")
            
            return result
        
        thread = threading.Thread(target=scan_thread)
        thread.start()
        return thread

# Interface principale
class InteractiveScannerV2:
    def __init__(self):
        self.scanner = AdvancedScanner(progress_callback=self.update_progress)
        self.config = ConfigManager()
        self.validator = InputValidator()
        self.exporter = ResultExporter()
        
        self.current_menu = 'main'
        self.main_options = [
            "Scanner un réseau",
            "Scanner des ports spécifiques",
            "Découvrir les hôtes (ping sweep)",
            "Infos service détaillées",
            "Scanner vulnérabilités",
            "Détection OS",
            "Historique & Favoris",
            "Configuration",
            "Quitter"
        ]
        
        self.selected_index = 0
        self.input_mode = False
        self.current_input = ""
        self.input_prompt = ""
        self.input_callback = None
        self.input_history = []
        self.history_index = -1
        
        self.result_cache = {}
        self.current_result = None
        self.current_page = 0
        self.page_size = 10
        
        self.progress = 0
        self.progress_message = ""
    
    def update_progress(self, percent: int, message: str):
        """Callback de progression"""
        self.progress = percent
        self.progress_message = message
    
    def clear_screen(self):
        """Efface l'écran"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def get_key(self):
        """Lit une touche au clavier"""
        try:
            if IS_TERMUX or IS_LINUX:
                import tty
                import termios
                fd = sys.stdin.fileno()
                old_settings = termios.tcgetattr(fd)
                try:
                    tty.setraw(sys.stdin.fileno())
                    ch = sys.stdin.read(1)
                    if ch == '\x1b':
                        ch += sys.stdin.read(2)
                    return ch
                finally:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            else:
                import msvcrt
                return msvcrt.getch().decode('utf-8')
        except:
            return input("Appuyez sur Entrée...")
    
    def parse_key(self, key):
        """Interprète les touches"""
        if key == '\x1b[A' or key == 'w':
            return 'up'
        elif key == '\x1b[B' or key == 's':
            return 'down'
        elif key == '\x1b[C' or key == 'd':
            return 'right'
        elif key == '\x1b[D' or key == 'a':
            return 'left'
        elif key == '\r' or key == '\n':
            return 'enter'
        elif key in 'qQ':
            return 'quit'
        elif key == '\x03':
            return 'quit'
        elif key == '\x7f' or key == '\b':
            return 'backspace'
        elif key.isdigit() and 1 <= int(key) <= 9:
            return f'num_{key}'
        else:
            return key
    
    def draw_header(self):
        """Affiche l'en-tête avec couleurs"""
        print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 60}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.GREEN}     NETWORK SCANNER INTERACTIF v2.0{Colors.END}")
        print(f"{Colors.CYAN}{'=' * 60}{Colors.END}")
        print(f"{Colors.YELLOW}📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")
        print()
    
    def draw_progress_bar(self):
        """Affiche la barre de progression"""
        if self.progress > 0 and self.progress < 100:
            bar_length = 40
            filled = int(bar_length * self.progress / 100)
            bar = '█' * filled + '░' * (bar_length - filled)
            print(f"{Colors.CYAN}[{bar}] {self.progress}%{Colors.END}")
            print(f"{Colors.YELLOW}{self.progress_message}{Colors.END}")
            print()
    
    def draw_main_menu(self):
        """Affiche le menu principal avec couleurs et raccourcis"""
        self.draw_header()
        print(f"{Colors.GREEN}Navigation:{Colors.END} ↑↓/W/S | {Colors.GREEN}Sélectionner:{Colors.END} Entrée | {Colors.GREEN}Quitter:{Colors.END} Q")
        print(f"{Colors.GREEN}Raccourcis:{Colors.END} 1-9 | {Colors.GREEN}Contrôles:{Colors.END} ←→/A/D")
        print()
        
        for i, option in enumerate(self.main_options):
            shortcut = f"{Colors.CYAN}[{i+1}]{Colors.END} " if i < 9 else "   "
            if i == self.selected_index:
                print(f"{shortcut}{Colors.BOLD}{Colors.GREEN}▸ {option} ◄{Colors.END}")
            else:
                print(f"{shortcut}  {option}")
        
        print()
        print(f"{Colors.YELLOW}Fonctionnalités avancées:{Colors.END}")
        print(f"  • Scans asynchrones avec progression")
        print(f"  • Export JSON/CSV/TXT")
        print(f"  • Historique et favoris")
        print(f"  • Validation stricte des entrées")
    
    def draw_input_screen(self):
        """Affiche l'écran de saisie avec historique"""
        self.draw_header()
        print(f"{Colors.CYAN}{self.input_prompt}{Colors.END}")
        print()
        
        # Afficher les favoris si disponibles
        favorites = self.config.get_favorites()
        if favorites:
            print(f"{Colors.YELLOW}Favoris récents:{Colors.END}")
            for i, fav in enumerate(favorites[:5], 1):
                print(f"  {Colors.CYAN}[F{i}]{Colors.END} {fav}")
            print()
        
        print(f"{Colors.GREEN}> {self.current_input}_{Colors.END}")
        
        if self.history_index >= 0 and self.history_index < len(self.input_history):
            print(f"{Colors.YELLOW}(Historique: {self.input_history[self.history_index]}){Colors.END}")
        
        print()
        print(f"{Colors.GREEN}Entrée:{Colors.END} Valider | {Colors.GREEN}Backspace:{Colors.END} Effacer")
        print(f"{Colors.GREEN}↑/↓:{Colors.END} Historique | {Colors.GREEN}Q:{Colors.END} Annuler")
    
    def draw_result_screen(self):
        """Affiche les résultats avec pagination"""
        self.clear_screen()
        self.draw_header()
        
        if self.current_result and 'error' in self.current_result:
            print(f"{Colors.RED}ERREUR: {self.current_result['error']}{Colors.END}")
        elif self.current_result:
            print(f"{Colors.GREEN}RÉSULTAT:{Colors.END}")
            print(f"{Colors.CYAN}{'-' * 60}{Colors.END}")
            
            # Pagination pour les hôtes
            if 'hosts' in self.current_result:
                hosts = self.current_result['hosts']
                total_pages = (len(hosts) + self.page_size - 1) // self.page_size
                
                print(f"{Colors.YELLOW}Cible:{Colors.END} {self.current_result.get('target', 'N/A')}")
                print(f"{Colors.YELLOW}Hôtes trouvés:{Colors.END} {len(hosts)}")
                print(f"{Colors.YELLOW}Page:{Colors.END} {self.current_page + 1}/{total_pages}")
                print()
                
                start = self.current_page * self.page_size
                end = start + self.page_size
                
                for host in hosts[start:end]:
                    print(f"{Colors.GREEN}Hôte:{Colors.END} {host['ip']}")
                    print(f"  {Colors.CYAN}Hostname:{Colors.END} {host['hostname'] or 'N/A'}")
                    print(f"  {Colors.CYAN}État:{Colors.END} {host['state']}")
                    print(f"  {Colors.CYAN}Ports ouverts:{Colors.END} {len(host['ports'])}")
                    
                    for port in host['ports'][:5]:
                        state_color = Colors.GREEN if port['state'] == 'open' else Colors.RED
                        print(f"    {state_color}• Port {port['port']}/{port['protocol']}: {port['state']} ({port['service']}){Colors.END}")
                    
                    if len(host['ports']) > 5:
                        print(f"    {Colors.YELLOW}... et {len(host['ports']) - 5} autres ports{Colors.END}")
                    print()
            
            elif 'ports' in self.current_result:
                ports = self.current_result['ports']
                total_pages = (len(ports) + self.page_size - 1) // self.page_size
                
                print(f"{Colors.YELLOW}Cible:{Colors.END} {self.current_result.get('target', 'N/A')}")
                print(f"{Colors.YELLOW}Ports trouvés:{Colors.END} {len(ports)}")
                print(f"{Colors.YELLOW}Page:{Colors.END} {self.current_page + 1}/{total_pages}")
                print()
                
                start = self.current_page * self.page_size
                end = start + self.page_size
                
                for port in ports[start:end]:
                    state_color = Colors.GREEN if port['state'] == 'open' else Colors.RED
                    print(f"{state_color}Port {port['port']}/{port['protocol']}: {port['state']} - {port['service']}{Colors.END}")
                    if port['version']:
                        print(f"  {Colors.CYAN}Version:{Colors.END} {port['version']}")
                    print()
            
            elif 'service' in self.current_result:
                print(f"{Colors.YELLOW}Cible:{Colors.END} {self.current_result.get('target', 'N/A')}:{self.current_result.get('port', 'N/A')}")
                print()
                svc = self.current_result['service']
                print(f"{Colors.GREEN}Nom:{Colors.END} {svc['name']}")
                print(f"{Colors.GREEN}Produit:{Colors.END} {svc['product'] or 'N/A'}")
                print(f"{Colors.GREEN}Version:{Colors.END} {svc['version'] or 'N/A'}")
                print(f"{Colors.GREEN}Info extra:{Colors.END} {svc['extrainfo'] or 'N/A'}")
                print(f"{Colors.GREEN}État:{Colors.END} {svc['state']}")
        
        print(f"{Colors.CYAN}{'-' * 60}{Colors.END}")
        print()
        print(f"{Colors.GREEN}Actions:{Colors.END}")
        print(f"  {Colors.CYAN}[E]{Colors.END} Exporter | {Colors.CYAN}[N/P]{Colors.END} Page suivante/précédente")
        print(f"  {Colors.CYAN}[F]{Colors.END} Filtrer | {Colors.CYAN}[T]{Colors.END} Trier | {Colors.CYAN}[C]{Colors.END} Comparer")
        print(f"  {Colors.CYAN}[R]{Colors.END} Retour | {Colors.CYAN}[Q]{Colors.END} Quitter")
    
    def handle_main_menu(self, action):
        """Gère les actions du menu principal"""
        if action == 'up':
            self.selected_index = (self.selected_index - 1) % len(self.main_options)
        elif action == 'down':
            self.selected_index = (self.selected_index + 1) % len(self.main_options)
        elif action == 'left':
            self.selected_index = (self.selected_index - 1) % len(self.main_options)
        elif action == 'right':
            self.selected_index = (self.selected_index + 1) % len(self.main_options)
        elif action == 'enter':
            self.execute_menu_selection()
        elif action.startswith('num_'):
            num = int(action.split('_')[1])
            if 1 <= num <= len(self.main_options):
                self.selected_index = num - 1
                self.execute_menu_selection()
        elif action == 'quit':
            return False
        return True
    
    def execute_menu_selection(self):
        """Exécute la sélection du menu"""
        selection = self.main_options[self.selected_index]
        logger.info(f"Utilisateur sélectionné: {selection}")
        
        menu_actions = {
            "Scanner un réseau": lambda: self.start_input("Entrez la cible (ex: 192.168.1.0/24):", self.scan_network),
            "Scanner des ports spécifiques": lambda: self.start_input("Entrez la cible (ex: 127.0.0.1):", self.scan_ports_step1),
            "Découvrir les hôtes (ping sweep)": lambda: self.start_input("Entrez le réseau (ex: 192.168.1.0/24):", self.discover_hosts),
            "Infos service détaillées": lambda: self.start_input("Entrez la cible (ex: 127.0.0.1):", self.service_info_step1),
            "Scanner vulnérabilités": lambda: self.start_input("Entrez la cible (ex: 127.0.0.1):", self.scan_vulnerabilities),
            "Détection OS": lambda: self.start_input("Entrez la cible (ex: 127.0.0.1):", self.detect_os),
            "Historique & Favoris": self.show_history,
            "Configuration": self.show_config,
            "Quitter": sys.exit
        }
        
        if selection in menu_actions:
            menu_actions[selection]()
    
    def start_input(self, prompt: str, callback):
        """Démarre le mode saisie"""
        self.input_mode = True
        self.input_prompt = prompt
        self.current_input = ""
        self.input_callback = callback
        self.history_index = -1
    
    def handle_input(self, action):
        """Gère la saisie utilisateur avec historique"""
        if action == 'enter':
            if self.current_input:
                sanitized = self.validator.sanitize_input(self.current_input)
                if sanitized:
                    self.input_history.append(sanitized)
                    self.config.add_favorite(sanitized)
                    self.input_mode = False
                    logger.info(f"Entrée utilisateur: {sanitized}")
                    if self.input_callback:
                        self.input_callback(sanitized)
        elif action == 'backspace':
            self.current_input = self.current_input[:-1]
        elif action == 'up':
            if self.input_history and self.history_index < len(self.input_history) - 1:
                self.history_index += 1
                self.current_input = self.input_history[-(self.history_index + 1)]
        elif action == 'down':
            if self.history_index > 0:
                self.history_index -= 1
                self.current_input = self.input_history[-(self.history_index + 1)]
            elif self.history_index == 0:
                self.history_index = -1
                self.current_input = ""
        elif action == 'quit':
            self.input_mode = False
        elif len(action) == 1 and action.isprintable():
            self.current_input += action
    
    def scan_network(self, target: str):
        """Scan de réseau avec validation"""
        if not self.validator.validate_network(target):
            self.show_error("Format de réseau invalide")
            return
        
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.CYAN}Scan de {target} en cours...{Colors.END}")
        self.draw_progress_bar()
        
        result = self.scanner.scan(target, port_range=self.config.config['default_port_range'])
        self.current_result = result
        self.current_page = 0
        self.result_cache[f"network_{target}"] = result
        
        self.display_result(result)
    
    def scan_ports_step1(self, target: str):
        """Première étape scan ports"""
        if not self.validator.validate_ip(target):
            self.show_error("Adresse IP invalide")
            return
        
        self.start_input("Entrez les ports (ex: 22,80,443 ou 1-1024):", 
                        lambda ports: self.scan_ports(target, ports))
    
    def scan_ports(self, target: str, ports: str):
        """Scan de ports avec validation"""
        if not self.validator.validate_port_range(ports):
            self.show_error("Format de ports invalide")
            return
        
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.CYAN}Scan des ports {ports} sur {target} en cours...{Colors.END}")
        self.draw_progress_bar()
        
        result = self.scanner.scan_ports(target, ports)
        self.current_result = result
        self.current_page = 0
        self.result_cache[f"ports_{target}_{ports}"] = result
        
        self.display_result(result)
    
    def discover_hosts(self, network: str):
        """Découverte d'hôtes"""
        if not self.validator.validate_network(network):
            self.show_error("Format de réseau invalide")
            return
        
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.CYAN}Découverte des hôtes sur {network} en cours...{Colors.END}")
        self.draw_progress_bar()
        
        result = self.scanner.discover_hosts(network)
        self.current_result = result
        self.current_page = 0
        self.result_cache[f"hosts_{network}"] = result
        
        self.display_result(result)
    
    def service_info_step1(self, target: str):
        """Première étape infos service"""
        if not self.validator.validate_ip(target):
            self.show_error("Adresse IP invalide")
            return
        
        self.start_input("Entrez le port (ex: 80):", 
                        lambda port: self.service_info(target, port))
    
    def service_info(self, target: str, port: str):
        """Infos service avec validation"""
        if not self.validator.validate_port(port):
            self.show_error("Port invalide")
            return
        
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.CYAN}Analyse du service sur {target}:{port} en cours...{Colors.END}")
        self.draw_progress_bar()
        
        result = self.scanner.get_service_info(target, int(port))
        self.current_result = result
        self.current_page = 0
        self.result_cache[f"service_{target}_{port}"] = result
        
        self.display_result(result)
    
    def scan_vulnerabilities(self, target: str):
        """Scan de vulnérabilités basique"""
        if not self.validator.validate_ip(target):
            self.show_error("Adresse IP invalide")
            return
        
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.CYAN}Scan de vulnérabilités sur {target} en cours...{Colors.END}")
        print(f"{Colors.YELLOW}Note: Scan basique utilisant les scripts Nmap par défaut{Colors.END}")
        self.draw_progress_bar()
        
        try:
            # Scan avec scripts de vulnérabilité
            self.scanner.nm.scan(target, arguments='--script=vuln')
            result = {
                'target': target,
                'scan_type': 'vulnerability',
                'timestamp': time.time(),
                'hosts': []
            }
            
            for host in self.scanner.nm.all_hosts():
                host_info = {
                    'ip': host,
                    'vulnerabilities': []
                }
                result['hosts'].append(host_info)
            
            self.current_result = result
            self.current_page = 0
            self.display_result(result)
        except Exception as e:
            self.show_error(f"Erreur lors du scan: {str(e)}")
    
    def detect_os(self, target: str):
        """Détection d'OS"""
        if not self.validator.validate_ip(target):
            self.show_error("Adresse IP invalide")
            return
        
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.CYAN}Détection d'OS sur {target} en cours...{Colors.END}")
        self.draw_progress_bar()
        
        try:
            self.scanner.nm.scan(target, arguments='-O')
            result = {
                'target': target,
                'scan_type': 'os_detection',
                'timestamp': time.time(),
                'os_matches': []
            }
            
            if target in self.scanner.nm.all_hosts():
                if 'osmatch' in self.scanner.nm[target]:
                    for osmatch in self.scanner.nm[target]['osmatch']:
                        result['os_matches'].append({
                            'name': osmatch['name'],
                            'accuracy': osmatch['accuracy']
                        })
            
            self.current_result = result
            self.current_page = 0
            self.display_result(result)
        except Exception as e:
            self.show_error(f"Erreur lors de la détection: {str(e)}")
    
    def show_history(self):
        """Affiche l'historique et les favoris"""
        self.clear_screen()
        self.draw_header()
        
        print(f"{Colors.GREEN}HISTORIQUE & FAVORIS{Colors.END}")
        print(f"{Colors.CYAN}{'-' * 60}{Colors.END}")
        print()
        
        print(f"{Colors.YELLOW}Favoris:{Colors.END}")
        favorites = self.config.get_favorites()
        if favorites:
            for i, fav in enumerate(favorites, 1):
                print(f"  {Colors.CYAN}{i}.{Colors.END} {fav}")
        else:
            print("  Aucun favori")
        
        print()
        print(f"{Colors.YELLOW}Historique récent:{Colors.END}")
        if self.input_history:
            for i, item in enumerate(self.input_history[-10:], 1):
                print(f"  {Colors.CYAN}{i}.{Colors.END} {item}")
        else:
            print("  Aucun historique")
        
        print()
        input("Appuyez sur Entrée pour continuer...")
    
    def show_config(self):
        """Affiche la configuration"""
        self.clear_screen()
        self.draw_header()
        
        print(f"{Colors.GREEN}CONFIGURATION{Colors.END}")
        print(f"{Colors.CYAN}{'-' * 60}{Colors.END}")
        print()
        
        for key, value in self.config.config.items():
            print(f"{Colors.YELLOW}{key}:{Colors.END} {value}")
        
        print()
        input("Appuyez sur Entrée pour continuer...")
    
    def show_error(self, message: str):
        """Affiche une erreur"""
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.RED}ERREUR: {message}{Colors.END}")
        print()
        input("Appuyez sur Entrée pour continuer...")
    
    def display_result(self, result):
        """Affiche les résultats avec pagination"""
        self.current_result = result
        self.current_page = 0
        
        while True:
            self.clear_screen()
            self.draw_result_screen()
            
            key = self.get_key()
            action = self.parse_key(key)
            
            if action == 'quit':
                break
            elif action == 'r':
                break
            elif action == 'n':
                self.current_page += 1
            elif action == 'p':
                if self.current_page > 0:
                    self.current_page -= 1
            elif action == 'e':
                self.export_result()
            elif action == 'f':
                self.filter_results()
            elif action == 't':
                self.sort_results()
            elif action == 'c':
                self.compare_results()
    
    def filter_results(self):
        """Filtre les résultats"""
        if not self.current_result or 'hosts' not in self.current_result:
            self.show_error("Aucun résultat à filtrer")
            return
        
        self.start_input("Filtrer par (ip/port/service):", self.do_filter)
    
    def do_filter(self, filter_type: str):
        """Effectue le filtrage"""
        filter_type = filter_type.lower()
        
        if filter_type == 'ip':
            self.start_input("Entrez l'IP à rechercher:", self.filter_by_ip)
        elif filter_type == 'port':
            self.start_input("Entrez le port à rechercher:", self.filter_by_port)
        elif filter_type == 'service':
            self.start_input("Entrez le service à rechercher:", self.filter_by_service)
        else:
            self.show_error("Type de filtre invalide")
    
    def filter_by_ip(self, ip: str):
        """Filtre par IP"""
        if not self.validator.validate_ip(ip):
            self.show_error("IP invalide")
            return
        
        filtered = {
            **self.current_result,
            'hosts': [h for h in self.current_result['hosts'] if h['ip'] == ip]
        }
        self.current_result = filtered
        self.current_page = 0
    
    def filter_by_port(self, port: str):
        """Filtre par port"""
        if not self.validator.validate_port(port):
            self.show_error("Port invalide")
            return
        
        port_int = int(port)
        filtered = {
            **self.current_result,
            'hosts': [
                {**h, 'ports': [p for p in h['ports'] if p['port'] == port_int]}
                for h in self.current_result['hosts']
                if any(p['port'] == port_int for p in h['ports'])
            ]
        }
        self.current_result = filtered
        self.current_page = 0
    
    def filter_by_service(self, service: str):
        """Filtre par service"""
        service = service.lower()
        filtered = {
            **self.current_result,
            'hosts': [
                {**h, 'ports': [p for p in h['ports'] if service in p['service'].lower()]}
                for h in self.current_result['hosts']
                if any(service in p['service'].lower() for p in h['ports'])
            ]
        }
        self.current_result = filtered
        self.current_page = 0
    
    def sort_results(self):
        """Trie les résultats"""
        if not self.current_result:
            self.show_error("Aucun résultat à trier")
            return
        
        self.start_input("Trier par (ip/port/state):", self.do_sort)
    
    def do_sort(self, sort_type: str):
        """Effectue le tri"""
        sort_type = sort_type.lower()
        
        if 'hosts' in self.current_result:
            if sort_type == 'ip':
                self.current_result['hosts'].sort(key=lambda x: x['ip'])
            elif sort_type == 'port':
                self.current_result['hosts'].sort(key=lambda x: len(x['ports']), reverse=True)
            elif sort_type == 'state':
                self.current_result['hosts'].sort(key=lambda x: x['state'])
            else:
                self.show_error("Type de tri invalide")
                return
        elif 'ports' in self.current_result:
            if sort_type == 'port':
                self.current_result['ports'].sort(key=lambda x: x['port'])
            elif sort_type == 'state':
                self.current_result['ports'].sort(key=lambda x: x['state'])
            else:
                self.show_error("Type de tri invalide")
                return
        
        self.current_page = 0
    
    def compare_results(self):
        """Compare avec un résultat précédent"""
        if len(self.result_cache) < 2:
            self.show_error("Pas assez de résultats pour comparer (min. 2)")
            return
        
        self.clear_screen()
        self.draw_header()
        
        print(f"{Colors.GREEN}RÉSULTATS EN CACHE{Colors.END}")
        print(f"{Colors.CYAN}{'-' * 60}{Colors.END}")
        print()
        
        cache_keys = list(self.result_cache.keys())
        for i, key in enumerate(cache_keys, 1):
            print(f"  {Colors.CYAN}[{i}]{Colors.END} {key}")
        
        print()
        self.start_input("Sélectionnez le premier résultat (numéro):", 
                        lambda num1: self.compare_step1(num1, cache_keys))
    
    def compare_step1(self, num1: str, cache_keys: List[str]):
        """Première étape de comparaison"""
        try:
            idx1 = int(num1) - 1
            if idx1 < 0 or idx1 >= len(cache_keys):
                self.show_error("Numéro invalide")
                return
            
            self.start_input("Sélectionnez le deuxième résultat (numéro):", 
                            lambda num2: self.do_compare(cache_keys[idx1], cache_keys[int(num2) - 1]))
        except ValueError:
            self.show_error("Numéro invalide")
    
    def do_compare(self, key1: str, key2: str):
        """Effectue la comparaison"""
        result1 = self.result_cache[key1]
        result2 = self.result_cache[key2]
        
        self.clear_screen()
        self.draw_header()
        
        print(f"{Colors.GREEN}COMPARAISON DE SCANS{Colors.END}")
        print(f"{Colors.CYAN}{'-' * 60}{Colors.END}")
        print()
        print(f"{Colors.YELLOW}Scan 1:{Colors.END} {key1}")
        print(f"{Colors.YELLOW}Scan 2:{Colors.END} {key2}")
        print()
        
        # Comparaison des hôtes
        hosts1 = set(h['ip'] for h in result1.get('hosts', []))
        hosts2 = set(h['ip'] for h in result2.get('hosts', []))
        
        new_hosts = hosts2 - hosts1
        removed_hosts = hosts1 - hosts2
        common_hosts = hosts1 & hosts2
        
        print(f"{Colors.GREEN}Nouveaux hôtes:{Colors.END} {len(new_hosts)}")
        if new_hosts:
            for host in new_hosts:
                print(f"  {Colors.CYAN}+{Colors.END} {host}")
        
        print()
        print(f"{Colors.RED}Hôtes supprimés:{Colors.END} {len(removed_hosts)}")
        if removed_hosts:
            for host in removed_hosts:
                print(f"  {Colors.RED}-{Colors.END} {host}")
        
        print()
        print(f"{Colors.YELLOW}Hôtes communs:{Colors.END} {len(common_hosts)}")
        
        # Comparaison des ports pour les hôtes communs
        if common_hosts:
            print()
            print(f"{Colors.CYAN}Changements de ports:{Colors.END}")
            for host in common_hosts:
                host1_ports = set()
                host2_ports = set()
                
                for h in result1.get('hosts', []):
                    if h['ip'] == host:
                        host1_ports = set(p['port'] for p in h['ports'])
                
                for h in result2.get('hosts', []):
                    if h['ip'] == host:
                        host2_ports = set(p['port'] for p in h['ports'])
                
                new_ports = host2_ports - host1_ports
                closed_ports = host1_ports - host2_ports
                
                if new_ports or closed_ports:
                    print(f"  {Colors.YELLOW}{host}:{Colors.END}")
                    if new_ports:
                        for port in new_ports:
                            print(f"    {Colors.GREEN}+{Colors.END} Port {port}")
                    if closed_ports:
                        for port in closed_ports:
                            print(f"    {Colors.RED}-{Colors.END} Port {port}")
        
        print()
        input("Appuyez sur Entrée pour continuer...")
    
    def export_result(self):
        """Exporte le résultat actuel"""
        if not self.current_result:
            return
        
        self.start_input("Nom du fichier (sans extension):", self.do_export)
    
    def do_export(self, filename: str):
        """Effectue l'export"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_name = f"{filename}_{timestamp}"
        
        # Export JSON
        json_file = f"{base_name}.json"
        self.exporter.export_json(self.current_result, json_file)
        
        # Export CSV
        csv_file = f"{base_name}.csv"
        self.exporter.export_csv(self.current_result, csv_file)
        
        # Export TXT
        txt_file = f"{base_name}.txt"
        self.exporter.export_txt(self.current_result, txt_file)
        
        # Export HTML
        html_file = f"{base_name}.html"
        self.exporter.export_html(self.current_result, html_file)
        
        self.clear_screen()
        self.draw_header()
        print(f"{Colors.GREEN}Export terminé!{Colors.END}")
        print(f"{Colors.CYAN}Fichiers créés:{Colors.END}")
        print(f"  • {json_file}")
        print(f"  • {csv_file}")
        print(f"  • {txt_file}")
        print(f"  • {html_file}")
        print()
        input("Appuyez sur Entrée pour continuer...")
    
    def run(self):
        """Boucle principale"""
        print(f"{Colors.GREEN}Initialisation du NetworkScanner v2.0...{Colors.END}")
        print(f"{Colors.YELLOW}Utilisez les flèches ou WASD pour naviguer{Colors.END}")
        print(f"{Colors.YELLOW}Raccourcis numériques 1-9 disponibles{Colors.END}")
        print(f"{Colors.YELLOW}Appuyez sur Entrée pour continuer...{Colors.END}")
        input()
        
        while True:
            self.clear_screen()
            
            if self.input_mode:
                self.draw_input_screen()
            else:
                self.draw_main_menu()
            
            key = self.get_key()
            action = self.parse_key(key)
            
            if self.input_mode:
                self.handle_input(action)
            else:
                if not self.handle_main_menu(action):
                    break

if __name__ == "__main__":
    try:
        app = InteractiveScannerV2()
        app.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Au revoir!{Colors.END}")
        sys.exit(0)
