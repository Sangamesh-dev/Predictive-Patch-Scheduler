from datetime import datetime, timedelta
from typing import Dict, Any

class RiskCalculator:
    """Calculate risk scores and determine patch scheduling priority"""
    
    @staticmethod
    def calculate_risk_score(vulnerability: Dict[str, Any]) -> float:
        """
        Calculate risk score based on CVSS, exploit availability, and system criticality
        Score range: 0-10 (higher = more urgent)
        """
        cvss_score = vulnerability.get('cvss_score', 0)
        exploit_available = vulnerability.get('exploit_available', False)
        system_criticality = vulnerability.get('system_criticality', 'medium').lower()
        
        # Base score from CVSS
        risk_score = cvss_score
        
        # Boost for exploit availability
        if exploit_available:
            risk_score += 2.0
        
        # Adjust for system criticality
        criticality_multiplier = {
            'high': 1.3,
            'medium': 1.0,
            'low': 0.7
        }
        
        risk_score *= criticality_multiplier.get(system_criticality, 1.0)
        
        # Cap at 10
        return min(risk_score, 10.0)
    
    @staticmethod
    def determine_schedule_priority(vulnerability: Dict[str, Any]) -> str:
        """
        Determine scheduling priority based on vulnerability data
        Returns: 'critical', 'high', 'medium', 'low'
        """
        cvss_score = vulnerability.get('cvss_score', 0)
        exploit_available = vulnerability.get('exploit_available', False)
        
        # Critical: CVSS >= 8.0 OR exploit available
        if cvss_score >= 8.0 or exploit_available:
            return 'critical'
        elif cvss_score >= 6.0:
            return 'high'
        elif cvss_score >= 4.0:
            return 'medium'
        else:
            return 'low'
    
    @staticmethod
    def calculate_scheduled_time(priority: str) -> str:
        """
        Calculate when patch should be scheduled based on priority
        """
        now = datetime.now()
        
        if priority == 'critical':
            # Schedule within 24 hours
            scheduled_time = now + timedelta(hours=24)
        elif priority == 'high':
            # Schedule within 3 days during low usage window (2 AM)
            days_ahead = 3
            scheduled_time = now + timedelta(days=days_ahead)
            scheduled_time = scheduled_time.replace(hour=2, minute=0, second=0, microsecond=0)
        elif priority == 'medium':
            # Schedule within 1 week during low usage window
            days_ahead = 7
            scheduled_time = now + timedelta(days=days_ahead)
            scheduled_time = scheduled_time.replace(hour=2, minute=0, second=0, microsecond=0)
        else:  # low priority
            # Schedule within 2 weeks during low usage window
            days_ahead = 14
            scheduled_time = now + timedelta(days=days_ahead)
            scheduled_time = scheduled_time.replace(hour=2, minute=0, second=0, microsecond=0)
        
        return scheduled_time.strftime('%Y-%m-%d %H:%M:%S')