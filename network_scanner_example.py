"""
Exemple d'utilisation de NetworkScanner
Ce fichier montre comment utiliser les différentes méthodes de la classe NetworkScanner
"""

from network_scanner import NetworkScanner

def main():
    # Initialiser le scanner
    scanner = NetworkScanner()
    
    print("=" * 60)
    print("Exemple 1: Scan d'un réseau pour les hôtes et ports ouverts")
    print("=" * 60)
    
    # Scanner un réseau (remplacez par votre réseau local)
    target = "192.168.1.0/24"  # ou une IP spécifique comme "127.0.0.1"
    scan_result = scanner.scan(target, port_range='1-1024')
    
    if 'error' in scan_result:
        print(f"Erreur: {scan_result['error']}")
    else:
        print(f"Scan terminé pour {scan_result['target']}")
        print(f"Nombre d'hôtes trouvés: {len(scan_result['hosts'])}")
        
        for host in scan_result['hosts']:
            print(f"\nHôte: {host['ip']}")
            print(f"  Hostname: {host['hostname']}")
            print(f"  État: {host['state']}")
            print(f"  Ports ouverts: {len(host['ports'])}")
            
            for port in host['ports']:
                print(f"    - Port {port['port']}/{port['protocol']}: {port['state']}")
                print(f"      Service: {port['service']}")
                if port['version']:
                    print(f"      Version: {port['version']}")
    
    print("\n" + "=" * 60)
    print("Exemple 2: Scan de ports spécifiques sur une cible")
    print("=" * 60)
    
    # Scanner des ports spécifiques
    target = "127.0.0.1"
    ports_result = scanner.scan_ports(target, ports="22,80,443,8080")
    
    if 'error' in ports_result:
        print(f"Erreur: {ports_result['error']}")
    else:
        print(f"Scan des ports terminé pour {ports_result['target']}")
        print(f"Ports trouvés: {len(ports_result['ports'])}")
        
        for port in ports_result['ports']:
            print(f"Port {port['port']}/{port['protocol']}: {port['state']} - {port['service']}")
    
    print("\n" + "=" * 60)
    print("Exemple 3: Découverte d'hôtes sur un réseau (ping sweep)")
    print("=" * 60)
    
    # Découvrir les hôtes sur un réseau
    network = "192.168.1.0/24"
    hosts_result = scanner.discover_hosts(network)
    
    if 'error' in hosts_result:
        print(f"Erreur: {hosts_result['error']}")
    else:
        print(f"Découverte terminée pour {hosts_result['network']}")
        print(f"Hôtes actifs trouvés: {len(hosts_result['hosts'])}")
        
        for host in hosts_result['hosts']:
            print(f"  - {host['ip']} ({host['hostname']}) - {host['state']}")
    
    print("\n" + "=" * 60)
    print("Exemple 4: Informations détaillées sur un service spécifique")
    print("=" * 60)
    
    # Obtenir des informations détaillées sur un port
    target = "127.0.0.1"
    port = 80
    service_result = scanner.get_service_info(target, port)
    
    if 'error' in service_result:
        print(f"Erreur: {service_result['error']}")
    else:
        print(f"Informations pour {service_result['target']}:{service_result['port']}")
        if 'service' in service_result:
            svc = service_result['service']
            print(f"  Nom: {svc['name']}")
            print(f"  Produit: {svc['product']}")
            print(f"  Version: {svc['version']}")
            print(f"  Info extra: {svc['extrainfo']}")
            print(f"  État: {svc['state']}")
        else:
            print("Aucun service détecté sur ce port")

if __name__ == "__main__":
    main()
