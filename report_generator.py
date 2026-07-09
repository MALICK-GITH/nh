import json
import time
from datetime import datetime

class ReportGenerator:
    def __init__(self):
        self.report_data = {}
    
    def generate_report(self, scan_results, report_type='json'):
        """Generate security report from scan results"""
        try:
            report = {
                'report_type': 'Security Scan Report',
                'generated_at': datetime.now().isoformat(),
                'timestamp': time.time(),
                'summary': self._generate_summary(scan_results),
                'details': scan_results
            }
            
            if report_type == 'json':
                return self._generate_json_report(report)
            elif report_type == 'html':
                return self._generate_html_report(report)
            elif report_type == 'text':
                return self._generate_text_report(report)
            else:
                return {'error': 'Unsupported report type'}
                
        except Exception as e:
            return {'error': str(e)}
    
    def _generate_summary(self, scan_results):
        """Generate summary of scan results"""
        summary = {
            'total_hosts': 0,
            'total_ports': 0,
            'open_ports': 0,
            'vulnerabilities_found': 0,
            'critical_vulns': 0,
            'high_vulns': 0,
            'medium_vulns': 0,
            'low_vulns': 0
        }
        
        if 'hosts' in scan_results:
            summary['total_hosts'] = len(scan_results['hosts'])
            for host in scan_results['hosts']:
                if 'ports' in host:
                    summary['total_ports'] += len(host['ports'])
                    for port in host['ports']:
                        if port['state'] == 'open':
                            summary['open_ports'] += 1
        
        if 'vulnerabilities' in scan_results:
            summary['vulnerabilities_found'] = len(scan_results['vulnerabilities'])
            for vuln in scan_results['vulnerabilities']:
                severity = vuln.get('severity', 'Unknown').lower()
                if severity == 'critical':
                    summary['critical_vulns'] += 1
                elif severity == 'high':
                    summary['high_vulns'] += 1
                elif severity == 'medium':
                    summary['medium_vulns'] += 1
                elif severity == 'low':
                    summary['low_vulns'] += 1
        
        return summary
    
    def _generate_json_report(self, report):
        """Generate JSON report"""
        return json.dumps(report, indent=2)
    
    def _generate_html_report(self, report):
        """Generate HTML report"""
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Genesis Root Security Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        .header {{ background: #333; color: white; padding: 20px; }}
        .summary {{ background: #f4f4f4; padding: 15px; margin: 20px 0; }}
        .critical {{ color: red; font-weight: bold; }}
        .high {{ color: orange; font-weight: bold; }}
        .medium {{ color: yellow; font-weight: bold; }}
        .low {{ color: green; font-weight: bold; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>Genesis Root Security Report</h1>
        <p>Generated: {report['generated_at']}</p>
    </div>
    
    <div class="summary">
        <h2>Summary</h2>
        <ul>
            <li>Total Hosts: {report['summary']['total_hosts']}</li>
            <li>Total Ports: {report['summary']['total_ports']}</li>
            <li>Open Ports: {report['summary']['open_ports']}</li>
            <li>Vulnerabilities Found: {report['summary']['vulnerabilities_found']}</li>
            <li class="critical">Critical: {report['summary']['critical_vulns']}</li>
            <li class="high">High: {report['summary']['high_vulns']}</li>
            <li class="medium">Medium: {report['summary']['medium_vulns']}</li>
            <li class="low">Low: {report['summary']['low_vulns']}</li>
        </ul>
    </div>
    
    <div class="details">
        <h2>Details</h2>
        <pre>{json.dumps(report['details'], indent=2)}</pre>
    </div>
</body>
</html>
"""
        return html
    
    def _generate_text_report(self, report):
        """Generate text report"""
        text = f"""
GENESIS ROOT SECURITY REPORT
{'='*50}
Generated: {report['generated_at']}

SUMMARY
{'-'*30}
Total Hosts: {report['summary']['total_hosts']}
Total Ports: {report['summary']['total_ports']}
Open Ports: {report['summary']['open_ports']}
Vulnerabilities Found: {report['summary']['vulnerabilities_found']}
Critical: {report['summary']['critical_vulns']}
High: {report['summary']['high_vulns']}
Medium: {report['summary']['medium_vulns']}
Low: {report['summary']['low_vulns']}

DETAILS
{'-'*30}
{json.dumps(report['details'], indent=2)}
"""
        return text
    
    def save_report(self, report, filename, report_type='json'):
        """Save report to file"""
        try:
            content = self.generate_report(report, report_type)
            with open(filename, 'w') as f:
                f.write(content)
            return {'success': True, 'filename': filename}
        except Exception as e:
            return {'error': str(e)}
    
    def generate_combined_report(self, network_scan, vuln_scan, brute_force_results=None):
        """Generate combined report from multiple scan types"""
        combined_results = {
            'network_scan': network_scan,
            'vulnerability_scan': vuln_scan
        }
        
        if brute_force_results:
            combined_results['brute_force'] = brute_force_results
        
        return self.generate_report(combined_results)
