#!/usr/bin/env python3
"""
Interface interactive pour NetworkScanner
Navigation au clavier: Flèches (↑↓←→), Entrée pour sélectionner, Q pour quitter
Compatible Termux et Linux
"""

import sys
import os
from network_scanner import NetworkScanner

# Détection de l'environnement pour choisir la bonne méthode de lecture des touches
IS_TERMUX = os.path.exists('/data/data/com.termux')
IS_LINUX = sys.platform.startswith('linux')

class InteractiveScanner:
    def __init__(self):
        self.scanner = NetworkScanner()
        self.current_menu = 'main'
        self.main_options = [
            "Scanner un réseau",
            "Scanner des ports spécifiques",
            "Découvrir les hôtes (ping sweep)",
            "Infos service détaillées",
            "Quitter"
        ]
        self.selected_index = 0
        self.input_mode = False
        self.current_input = ""
        self.input_prompt = ""
        self.input_callback = None
        
    def clear_screen(self):
        """Efface l'écran de manière compatible"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def get_key(self):
        """Lit une touche au clavier de manière compatible Termux/Linux"""
        try:
            if IS_TERMUX or IS_LINUX:
                import tty
                import termios
                fd = sys.stdin.fileno()
                old_settings = termios.tcgetattr(fd)
                try:
                    tty.setraw(sys.stdin.fileno())
                    ch = sys.stdin.read(1)
                    if ch == '\x1b':  # Séquence escape
                        ch += sys.stdin.read(2)
                    return ch
                finally:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
            else:
                import msvcrt
                return msvcrt.getch().decode('utf-8')
        except:
            # Fallback: input simple
            return input("Appuyez sur Entrée...")
    
    def parse_key(self, key):
        """Interprète les touches pressées"""
        if key == '\x1b[A' or key == 'w':  # Flèche haut ou W
            return 'up'
        elif key == '\x1b[B' or key == 's':  # Flèche bas ou S
            return 'down'
        elif key == '\x1b[C' or key == 'd':  # Flèche droite ou D
            return 'right'
        elif key == '\x1b[D' or key == 'a':  # Flèche gauche ou A
            return 'left'
        elif key == '\r' or key == '\n':  # Entrée
            return 'enter'
        elif key == 'q' or key == 'Q':  # Quitter
            return 'quit'
        elif key == '\x03':  # Ctrl+C
            return 'quit'
        elif key == '\x7f' or key == '\b':  # Backspace
            return 'backspace'
        else:
            return key
    
    def draw_header(self):
        """Affiche l'en-tête"""
        print("=" * 60)
        print("     NETWORK SCANNER INTERACTIF")
        print("=" * 60)
        print()
    
    def draw_main_menu(self):
        """Affiche le menu principal"""
        self.draw_header()
        print("Navigation: ↑↓ ou W/S | Sélectionner: Entrée | Quitter: Q")
        print()
        
        for i, option in enumerate(self.main_options):
            if i == self.selected_index:
                print(f"► {option} ◄")
            else:
                print(f"  {option}")
        
        print()
        print("Contrôles alternatifs:")
        print("  ←/A : Précédent")
        print("  →/D : Suivant")
        print("  Entrée : OK")
    
    def draw_input_screen(self):
        """Affiche l'écran de saisie"""
        self.draw_header()
        print(f"{self.input_prompt}")
        print()
        print(f"> {self.current_input}_")
        print()
        print("Entrée: Valider | Backspace: Effacer | Q: Annuler")
    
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
        elif action == 'quit':
            return False
        return True
    
    def execute_menu_selection(self):
        """Exécute la sélection du menu"""
        selection = self.main_options[self.selected_index]
        
        if selection == "Scanner un réseau":
            self.start_input("Entrez la cible (ex: 192.168.1.0/24):", self.scan_network)
        elif selection == "Scanner des ports spécifiques":
            self.start_input("Entrez la cible (ex: 127.0.0.1):", self.scan_ports_step1)
        elif selection == "Découvrir les hôtes (ping sweep)":
            self.start_input("Entrez le réseau (ex: 192.168.1.0/24):", self.discover_hosts)
        elif selection == "Infos service détaillées":
            self.start_input("Entrez la cible (ex: 127.0.0.1):", self.service_info_step1)
        elif selection == "Quitter":
            sys.exit(0)
    
    def start_input(self, prompt, callback):
        """Démarre la mode saisie"""
        self.input_mode = True
        self.input_prompt = prompt
        self.current_input = ""
        self.input_callback = callback
    
    def handle_input(self, action):
        """Gère la saisie utilisateur"""
        if action == 'enter':
            if self.current_input:
                self.input_mode = False
                if self.input_callback:
                    self.input_callback(self.current_input)
        elif action == 'backspace':
            self.current_input = self.current_input[:-1]
        elif action == 'quit':
            self.input_mode = False
            self.current_menu = 'main'
        elif len(action) == 1 and action.isprintable():
            self.current_input += action
    
    def scan_network(self, target):
        """Effectue un scan de réseau"""
        self.clear_screen()
        self.draw_header()
        print(f"Scan de {target} en cours...")
        print("Veuillez patienter...")
        
        result = self.scanner.scan(target, port_range='1-1024')
        self.display_result(result)
    
    def scan_ports_step1(self, target):
        """Première étape: demande la cible"""
        self.start_input("Entrez les ports (ex: 22,80,443 ou 1-1024):", 
                        lambda ports: self.scan_ports(target, ports))
    
    def scan_ports(self, target, ports):
        """Effectue un scan de ports"""
        self.clear_screen()
        self.draw_header()
        print(f"Scan des ports {ports} sur {target} en cours...")
        print("Veuillez patienter...")
        
        result = self.scanner.scan_ports(target, ports)
        self.display_result(result)
    
    def discover_hosts(self, network):
        """Découvre les hôtes sur un réseau"""
        self.clear_screen()
        self.draw_header()
        print(f"Découverte des hôtes sur {network} en cours...")
        print("Veuillez patienter...")
        
        result = self.scanner.discover_hosts(network)
        self.display_result(result)
    
    def service_info_step1(self, target):
        """Première étape: demande la cible"""
        self.start_input("Entrez le port (ex: 80):", 
                        lambda port: self.service_info(target, port))
    
    def service_info(self, target, port):
        """Obtient les infos d'un service"""
        self.clear_screen()
        self.draw_header()
        print(f"Analyse du service sur {target}:{port} en cours...")
        print("Veuillez patienter...")
        
        try:
            port_int = int(port)
            result = self.scanner.get_service_info(target, port_int)
            self.display_result(result)
        except ValueError:
            print("Erreur: Port invalide")
            input("Appuyez sur Entrée pour continuer...")
    
    def display_result(self, result):
        """Affiche les résultats"""
        self.clear_screen()
        self.draw_header()
        
        if 'error' in result:
            print(f"ERREUR: {result['error']}")
        else:
            print("RÉSULTAT:")
            print("-" * 60)
            
            if 'hosts' in result:
                print(f"Cible: {result.get('target', 'N/A')}")
                print(f"Hôtes trouvés: {len(result['hosts'])}")
                print()
                
                for host in result['hosts']:
                    print(f"Hôte: {host['ip']}")
                    print(f"  Hostname: {host['hostname'] or 'N/A'}")
                    print(f"  État: {host['state']}")
                    print(f"  Ports ouverts: {len(host['ports'])}")
                    
                    for port in host['ports'][:5]:  # Affiche max 5 ports
                        print(f"    - Port {port['port']}/{port['protocol']}: {port['state']} ({port['service']})")
                    
                    if len(host['ports']) > 5:
                        print(f"    ... et {len(host['ports']) - 5} autres ports")
                    print()
            
            elif 'ports' in result:
                print(f"Cible: {result.get('target', 'N/A')}")
                print(f"Ports trouvés: {len(result['ports'])}")
                print()
                
                for port in result['ports']:
                    print(f"Port {port['port']}/{port['protocol']}: {port['state']} - {port['service']}")
                    if port['version']:
                        print(f"  Version: {port['version']}")
                    print()
            
            elif 'service' in result:
                print(f"Cible: {result.get('target', 'N/A')}:{result.get('port', 'N/A')}")
                print()
                svc = result['service']
                print(f"Nom: {svc['name']}")
                print(f"Produit: {svc['product'] or 'N/A'}")
                print(f"Version: {svc['version'] or 'N/A'}")
                print(f"Info extra: {svc['extrainfo'] or 'N/A'}")
                print(f"État: {svc['state']}")
        
        print("-" * 60)
        print()
        input("Appuyez sur Entrée pour continuer...")
        self.current_menu = 'main'
    
    def run(self):
        """Boucle principale"""
        print("Initialisation du NetworkScanner...")
        print("Utilisez les flèches ou WASD pour naviguer")
        print("Appuyez sur Entrée pour continuer...")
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
        app = InteractiveScanner()
        app.run()
    except KeyboardInterrupt:
        print("\nAu revoir!")
        sys.exit(0)
