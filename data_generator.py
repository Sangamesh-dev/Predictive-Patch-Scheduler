import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

class DataGenerator:
    """Generate fake vulnerability data for testing"""
    
    SAMPLE_SYSTEMS = [
        "WEB-SERVER-01", "DB-SERVER-02", "API-GATEWAY-03", "MAIL-SERVER-04",
        "FILE-SERVER-05", "DNS-SERVER-06", "PROXY-SERVER-07", "BACKUP-SERVER-08",
        "MONITORING-09", "LOAD-BALANCER-10"
    ]
    
    SAMPLE_CVES = [
        "CVE-2023-1234", "CVE-2023-5678", "CVE-2023-9012", "CVE-2023-3456",
        "CVE-2023-7890", "CVE-2024-1111", "CVE-2024-2222", "CVE-2024-3333",
        "CVE-2024-4444", "CVE-2024-5555"
    ]
    
    SAMPLE_DESCRIPTIONS = [
        "Remote code execution vulnerability in web application",
        "SQL injection vulnerability in database interface",
        "Buffer overflow in network service",
        "Cross-site scripting vulnerability in admin panel",
        "Privilege escalation vulnerability in system service",
        "Authentication bypass in API endpoint",
        "Directory traversal vulnerability in file handler",
        "Denial of service vulnerability in network stack",
        "Information disclosure in error messages",
        "Insecure deserialization vulnerability"
    ]
    
    USAGE_PATTERNS = ["high", "medium", "low", "variable"]
    CRITICALITY_LEVELS = ["high", "medium", "low"]
    
    @classmethod
    def generate_vulnerabilities(cls, count: int = 10) -> List[Dict[str, Any]]:
        """Generate a list of fake vulnerabilities"""
        vulnerabilities = []
        
        for i in range(count):
            # Generate random dates within last 30 days
            last_seen = datetime.now() - timedelta(days=random.randint(1, 30))
            
            vulnerability = {
                "system_id": random.choice(cls.SAMPLE_SYSTEMS),
                "patch_id": f"PATCH-{random.randint(1000, 9999)}",
                "cve_id": random.choice(cls.SAMPLE_CVES),
                "cvss_score": round(random.uniform(2.0, 10.0), 1),
                "description": random.choice(cls.SAMPLE_DESCRIPTIONS),
                "last_seen": last_seen.strftime('%Y-%m-%d %H:%M:%S'),
                "system_usage_pattern": random.choice(cls.USAGE_PATTERNS),
                "exploit_available": random.choice([True, False]),
                "system_criticality": random.choice(cls.CRITICALITY_LEVELS)
            }
            
            vulnerabilities.append(vulnerability)
        
        return vulnerabilities
    
    @classmethod
    def save_to_json(cls, vulnerabilities: List[Dict[str, Any]], filename: str = "sample_vulnerabilities.json"):
        """Save vulnerabilities to JSON file"""
        with open(filename, 'w') as f:
            json.dump(vulnerabilities, f, indent=2)
        
        print(f"Generated {len(vulnerabilities)} vulnerabilities and saved to {filename}")
    
    @classmethod
    def generate_and_save(cls, count: int = 10) -> List[Dict[str, Any]]:
        """Generate vulnerabilities and save to file"""
        vulnerabilities = cls.generate_vulnerabilities(count)
        cls.save_to_json(vulnerabilities)
        return vulnerabilities