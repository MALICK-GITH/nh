import nmap
import time
import logging
from typing import Dict, List, Any, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NetworkScanner:
    def __init__(self) -> None:
        self.nm = nmap.PortScanner()
    
    def scan(self, target: str, port_range: str = '1-1024') -> Dict[str, Any]:
        """Scan network for hosts and open ports
        
        Args:
            target: Target network or host to scan
            port_range: Port range to scan (default: '1-1024')
            
        Returns:
            Dictionary containing scan results with hosts and their open ports
        """
        if not self._validate_target(target):
            return {'error': 'Invalid target format'}
        
        logger.info(f"Scanning target {target} on ports {port_range}")
        try:
            results = {
                'target': target,
                'hosts': [],
                'timestamp': time.time()
            }
            
            # Scan the network
            self.nm.scan(target, port_range)
            
            for host in self.nm.all_hosts():
                host_info = {
                    'ip': host,
                    'hostname': self.nm[host].hostname(),
                    'state': self.nm[host].state(),
                    'ports': []
                }
                
                # Get open ports
                host_info['ports'] = self._extract_port_info(host)
                
                results['hosts'].append(host_info)
            
            return results
            
        except nmap.PortScannerError as e:
            logger.error(f"Nmap scan error: {e}")
            return {'error': f'Nmap scan error: {str(e)}'}
        except Exception as e:
            logger.error(f"Unexpected error during scan: {e}")
            return {'error': f'Unexpected error: {str(e)}'}
    
    def scan_ports(self, target: str, ports: Optional[str] = None) -> Dict[str, Any]:
        """Scan specific ports on a target
        
        Args:
            target: Target host to scan
            ports: Port range or specific ports (default: '1-65535')
            
        Returns:
            Dictionary containing port scan results
        """
        if not self._validate_target(target):
            return {'error': 'Invalid target format'}
        
        if ports is None:
            ports = '1-65535'
        
        logger.info(f"Scanning ports {ports} on target {target}")
        try:
            results = {
                'target': target,
                'ports': [],
                'timestamp': time.time()
            }
            
            self.nm.scan(target, ports)
            
            if target in self.nm.all_hosts():
                results['ports'] = self._extract_port_info(target)
            
            return results
            
        except nmap.PortScannerError as e:
            logger.error(f"Nmap port scan error: {e}")
            return {'error': f'Nmap scan error: {str(e)}'}
        except Exception as e:
            logger.error(f"Unexpected error during port scan: {e}")
            return {'error': f'Unexpected error: {str(e)}'}
    
    def discover_hosts(self, network: str) -> Dict[str, Any]:
        """Discover hosts on a network using ping sweep
        
        Args:
            network: Network range to scan (e.g., '192.168.1.0/24')
            
        Returns:
            Dictionary containing discovered hosts
        """
        if not self._validate_target(network):
            return {'error': 'Invalid network format'}
        
        logger.info(f"Discovering hosts on network {network}")
        try:
            results = {
                'network': network,
                'hosts': [],
                'timestamp': time.time()
            }
            
            self.nm.scan(network, arguments='-sn')
            
            for host in self.nm.all_hosts():
                host_info = {
                    'ip': host,
                    'hostname': self.nm[host].hostname(),
                    'state': self.nm[host].state()
                }
                results['hosts'].append(host_info)
            
            return results
            
        except nmap.PortScannerError as e:
            logger.error(f"Nmap host discovery error: {e}")
            return {'error': f'Nmap scan error: {str(e)}'}
        except Exception as e:
            logger.error(f"Unexpected error during host discovery: {e}")
            return {'error': f'Unexpected error: {str(e)}'}
    
    def get_service_info(self, target: str, port: int) -> Dict[str, Any]:
        """Get detailed service information for a specific port
        
        Args:
            target: Target host to scan
            port: Port number to analyze
            
        Returns:
            Dictionary containing detailed service information
        """
        if not self._validate_target(target):
            return {'error': 'Invalid target format'}
        
        if not isinstance(port, int) or port < 1 or port > 65535:
            return {'error': 'Invalid port number'}
        
        logger.info(f"Getting service info for {target}:{port}")
        try:
            results = {
                'target': target,
                'port': port,
                'timestamp': time.time()
            }
            
            self.nm.scan(target, str(port), arguments='-sV')
            
            if target in self.nm.all_hosts():
                for proto in self.nm[target].all_protocols():
                    if port in self.nm[target][proto]:
                        results['service'] = {
                            'name': self.nm[target][proto][port]['name'],
                            'product': self.nm[target][proto][port].get('product', ''),
                            'version': self.nm[target][proto][port].get('version', ''),
                            'extrainfo': self.nm[target][proto][port].get('extrainfo', ''),
                            'state': self.nm[target][proto][port]['state']
                        }
            
            return results
            
        except nmap.PortScannerError as e:
            logger.error(f"Nmap service detection error: {e}")
            return {'error': f'Nmap scan error: {str(e)}'}
        except Exception as e:
            logger.error(f"Unexpected error during service detection: {e}")
            return {'error': f'Unexpected error: {str(e)}'}
    
    def _validate_target(self, target: str) -> bool:
        """Validate target format
        
        Args:
            target: Target to validate
            
        Returns:
            True if target appears valid, False otherwise
        """
        if not target or not isinstance(target, str):
            return False
        return len(target.strip()) > 0
    
    def _extract_port_info(self, host: str) -> List[Dict[str, Any]]:
        """Extract port information from nmap results
        
        Args:
            host: Host to extract port info from
            
        Returns:
            List of port information dictionaries
        """
        ports_info = []
        for proto in self.nm[host].all_protocols():
            ports = self.nm[host][proto].keys()
            for port in ports:
                port_info = {
                    'port': port,
                    'protocol': proto,
                    'state': self.nm[host][proto][port]['state'],
                    'service': self.nm[host][proto][port]['name'],
                    'version': self.nm[host][proto][port].get('version', ''),
                    'product': self.nm[host][proto][port].get('product', '')
                }
                ports_info.append(port_info)
        return ports_info
