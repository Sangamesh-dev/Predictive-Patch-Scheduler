from typing import List, Dict, Any
from database import DatabaseManager
from risk_calculator import RiskCalculator

class PatchScheduler:
    """Main scheduler logic for patch management"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.risk_calc = RiskCalculator()
    
    def process_vulnerabilities(self, vulnerabilities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process vulnerabilities and create scheduling recommendations"""
        scheduled_patches = []
        
        for vuln in vulnerabilities:
            # Calculate risk score
            risk_score = self.risk_calc.calculate_risk_score(vuln)
            
            # Determine priority
            priority = self.risk_calc.determine_schedule_priority(vuln)
            
            # Calculate scheduled time
            scheduled_time = self.risk_calc.calculate_scheduled_time(priority)
            
            # Store in database
            vuln_id = self.db.insert_vulnerability(vuln)
            self.db.schedule_patch(vuln_id, risk_score, scheduled_time)
            
            # Create result record
            patch_info = {
                'vulnerability_id': vuln_id,
                'system_id': vuln['system_id'],
                'patch_id': vuln['patch_id'],
                'cve_id': vuln['cve_id'],
                'cvss_score': vuln['cvss_score'],
                'risk_score': risk_score,
                'priority': priority,
                'scheduled_time': scheduled_time,
                'description': vuln['description']
            }
            
            scheduled_patches.append(patch_info)
            
            # Log to console
            print(f"Scheduled patch {vuln['patch_id']} for {vuln['system_id']} "
                  f"(CVE: {vuln['cve_id']}, Risk: {risk_score:.1f}, Priority: {priority}) "
                  f"at {scheduled_time}")
        
        return scheduled_patches
    
    def get_pending_patches(self) -> List[Dict[str, Any]]:
        """Get all pending patches from database"""
        return self.db.get_scheduled_patches()
    
    def run_scheduler(self) -> Dict[str, Any]:
        """Run the scheduler and return summary"""
        vulnerabilities = self.db.get_all_vulnerabilities()
        
        if not vulnerabilities:
            return {
                'status': 'no_vulnerabilities',
                'message': 'No vulnerabilities found in database',
                'scheduled_count': 0
            }
        
        # Get existing scheduled patches
        existing_scheduled = self.db.get_scheduled_patches()
        existing_vuln_ids = {patch['vulnerability_id'] for patch in existing_scheduled}
        
        # Filter out already scheduled vulnerabilities
        unscheduled_vulns = [v for v in vulnerabilities if v['id'] not in existing_vuln_ids]
        
        if not unscheduled_vulns:
            return {
                'status': 'all_scheduled',
                'message': 'All vulnerabilities are already scheduled',
                'scheduled_count': len(existing_scheduled)
            }
        
        # Process unscheduled vulnerabilities
        new_patches = []
        for vuln in unscheduled_vulns:
            risk_score = self.risk_calc.calculate_risk_score(vuln)
            priority = self.risk_calc.determine_schedule_priority(vuln)
            scheduled_time = self.risk_calc.calculate_scheduled_time(priority)
            
            self.db.schedule_patch(vuln['id'], risk_score, scheduled_time)
            new_patches.append({
                'system_id': vuln['system_id'],
                'patch_id': vuln['patch_id'],
                'priority': priority,
                'scheduled_time': scheduled_time
            })
        
        return {
            'status': 'success',
            'message': f'Scheduled {len(new_patches)} new patches',
            'scheduled_count': len(new_patches),
            'new_patches': new_patches
        }