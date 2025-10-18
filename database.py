import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any

class DatabaseManager:
    def __init__(self, db_path: str = "patches.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Vulnerabilities table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vulnerabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                system_id TEXT NOT NULL,
                patch_id TEXT NOT NULL,
                cve_id TEXT NOT NULL,
                cvss_score REAL NOT NULL,
                description TEXT,
                last_seen TEXT,
                system_usage_pattern TEXT,
                exploit_available BOOLEAN DEFAULT FALSE,
                system_criticality TEXT DEFAULT 'medium',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Scheduled patches table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scheduled_patches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vulnerability_id INTEGER,
                risk_score REAL,
                scheduled_time TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vulnerability_id) REFERENCES vulnerabilities (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_vulnerability(self, vuln_data: Dict[str, Any]) -> int:
        """Insert a new vulnerability record"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO vulnerabilities 
            (system_id, patch_id, cve_id, cvss_score, description, last_seen, 
             system_usage_pattern, exploit_available, system_criticality)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            vuln_data['system_id'],
            vuln_data['patch_id'],
            vuln_data['cve_id'],
            vuln_data['cvss_score'],
            vuln_data['description'],
            vuln_data['last_seen'],
            vuln_data['system_usage_pattern'],
            vuln_data.get('exploit_available', False),
            vuln_data.get('system_criticality', 'medium')
        ))
        
        vuln_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return vuln_id
    
    def get_all_vulnerabilities(self) -> List[Dict[str, Any]]:
        """Get all vulnerabilities"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM vulnerabilities')
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def schedule_patch(self, vulnerability_id: int, risk_score: float, scheduled_time: str):
        """Schedule a patch for a vulnerability"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO scheduled_patches (vulnerability_id, risk_score, scheduled_time)
            VALUES (?, ?, ?)
        ''', (vulnerability_id, risk_score, scheduled_time))
        
        conn.commit()
        conn.close()
    
    def get_scheduled_patches(self) -> List[Dict[str, Any]]:
        """Get all scheduled patches with vulnerability details"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT sp.*, v.system_id, v.patch_id, v.cve_id, v.cvss_score, v.description
            FROM scheduled_patches sp
            JOIN vulnerabilities v ON sp.vulnerability_id = v.id
            ORDER BY sp.scheduled_time
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]