#!/usr/bin/env python3
"""
Grafonnet - Generate Grafana dashboards programmatically
Create dashboards using Jsonnet
"""
import json
from typing import Dict, List, Optional

class Panel:
    def __init__(self, title: str, targets: List[Dict]):
        self.title = title
        self.targets = targets
        self.type = "timeseries"
        self.gridPos = {"h": 8, "w": 12, "x": 0, "y": 0}
    
    def to_dict(self) -> Dict:
        return {
            "title": self.title,
            "type": self.type,
            "gridPos": self.gridPos,
            "targets": self.targets,
            "fieldConfig": {
                "defaults": {
                    "unit": "short"
                }
            }
        }

class Dashboard:
    def __init__(self, title: str):
        self.title = title
        self.panels: List[Panel] = []
        self.rows: List[Dict] = []
    
    def add_panel(self, title: str, targets: List[Dict], row: int = 0) -> 'Dashboard':
        panel = Panel(title, targets)
        panel.gridPos["y"] = row * 8
        self.panels.append(panel)
        return self
    
    def graphql_panel(self, title: str, query: str) -> Panel:
        return {
            "title": title,
            "type": "timeseries",
            "targets": [{
                "expr": query,
                "legendFormat": title
            }]
        }
    
    def to_dict(self) -> Dict:
        return {
            "title": self.title,
            "tags": ["generated"],
            "timezone": "browser",
            "schemaVersion": 16,
            "version": 1,
            "refresh": "5s",
            "panels": [p.to_dict() for p in self.panels],
            "templating": {"list": []},
            "time": {"from": "now-1h", "to": "now"},
            "timepicker": {},
            "uid": self.title.lower().replace(" ", "-"),
            "id": None
        }

# Built-in dashboard templates
def cpu_dashboard() -> Dashboard:
    dash = Dashboard("CPU Usage")
    dash.add_panel("CPU Usage %", [
        {"expr": "100 - (avg by (mode) (rate(node_cpu_seconds_total{mode='idle'}[5m])) * 100)", "legendFormat": "{{mode}}"}
    ])
    dash.add_panel("Load Average", [
        {"expr": "node_load1", "legendFormat": "1m"},
        {"expr": "node_load5", "legendFormat": "5m"},
        {"expr": "node_load15", "legendFormat": "15m"}
    ])
    return dash

def memory_dashboard() -> Dashboard:
    dash = Dashboard("Memory Usage")
    dash.add_panel("Memory Usage", [
        {"expr": "node_memory_MemTotal_bytes - node_memory_MemAvailable_bytes", "legendFormat": "Used"},
        {"expr": "node_memory_MemAvailable_bytes", "legendFormat": "Available"}
    ])
    dash.add_panel("Memory %", [
        {"expr": "(1 - (node_memory_MemAvailable_bytes / node_memory_MemTotal_bytes)) * 100", "legendFormat": "Used %"}
    ])
    return dash

def network_dashboard() -> Dashboard:
    dash = Dashboard("Network Traffic")
    dash.add_panel("Bytes In/Out", [
        {"expr": "rate(node_network_receive_bytes_total[5m])", "legendFormat": "RX {{device}}"},
        {"expr": "rate(node_network_transmit_bytes_total[5m])", "legendFormat": "TX {{device}}"}
    ])
    return dash

def disk_dashboard() -> Dashboard:
    dash = Dashboard("Disk Usage")
    dash.add_panel("Disk Space", [
        {"expr": "node_filesystem_size_bytes - node_filesystem_avail_bytes", "legendFormat": "{{mountpoint}}"},
        {"expr": "node_filesystem_avail_bytes", "legendFormat": "Available {{mountpoint}}"}
    ])
    return dash

def generate_all() -> List[Dict]:
    dashboards = [
        cpu_dashboard(),
        memory_dashboard(),
        network_dashboard(),
        disk_dashboard()
    ]
    return [d.to_dict() for d in dashboards]

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Grafonnet Dashboard Generator')
    parser.add_argument('--output', '-o', default='dashboard.json', help='Output file')
    parser.add_argument('--type', choices=['cpu', 'memory', 'network', 'disk', 'all'], default='all')
    args = parser.parse_args()
    
    dashboards = {
        'cpu': [cpu_dashboard()],
        'memory': [memory_dashboard()],
        'network': [network_dashboard()],
        'disk': [disk_dashboard()],
        'all': generate_all()
    }
    
    result = dashboards.get(args.type, dashboards['all'])
    
    if args.output:
        with open(args.output, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"✓ Generated {args.output}")
    else:
        print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()