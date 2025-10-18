import asyncio
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Set
from fastapi import WebSocket, WebSocketDisconnect
import logging

class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.connection_data: Dict[WebSocket, Dict] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_data[websocket] = {
            'client_id': client_id or f"client_{len(self.active_connections)}",
            'connected_at': datetime.now(),
            'last_ping': datetime.now()
        }
        
        # Send welcome message
        await self.send_personal_message({
            'type': 'connection_established',
            'client_id': self.connection_data[websocket]['client_id'],
            'timestamp': datetime.now().isoformat()
        }, websocket)
    
    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            del self.connection_data[websocket]
    
    async def send_personal_message(self, message: Dict, websocket: WebSocket):
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logging.error(f"Error sending message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: Dict):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                logging.error(f"Error broadcasting to connection: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)
    
    def get_connection_stats(self) -> Dict:
        return {
            'total_connections': len(self.active_connections),
            'connections': [
                {
                    'client_id': data['client_id'],
                    'connected_at': data['connected_at'].isoformat(),
                    'duration': str(datetime.now() - data['connected_at'])
                }
                for data in self.connection_data.values()
            ]
        }

class RealTimeMonitor:
    """Real-time monitoring and alerting system"""
    
    def __init__(self, connection_manager: ConnectionManager):
        self.connection_manager = connection_manager
        self.monitoring_active = False
        self.alert_thresholds = {
            'critical_patches': 5,
            'high_risk_patches': 10,
            'overdue_patches': 3
        }
        self.last_stats = {}
        self.monitoring_task = None
    
    async def start_monitoring(self, scheduler):
        """Start real-time monitoring"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitoring_task = asyncio.create_task(self._monitoring_loop(scheduler))
        
        await self.connection_manager.broadcast({
            'type': 'monitoring_started',
            'timestamp': datetime.now().isoformat(),
            'message': 'Real-time monitoring activated'
        })
    
    async def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring_active = False
        if self.monitoring_task:
            self.monitoring_task.cancel()
        
        await self.connection_manager.broadcast({
            'type': 'monitoring_stopped',
            'timestamp': datetime.now().isoformat(),
            'message': 'Real-time monitoring deactivated'
        })
    
    async def _monitoring_loop(self, scheduler):
        """Main monitoring loop"""
        while self.monitoring_active:
            try:
                # Get current patch statistics
                patches = scheduler.get_pending_patches()
                current_stats = self._calculate_stats(patches)
                
                # Check for alerts
                alerts = self._check_alerts(current_stats, patches)
                
                # Broadcast updates if there are changes
                if current_stats != self.last_stats:
                    await self.connection_manager.broadcast({
                        'type': 'stats_update',
                        'timestamp': datetime.now().isoformat(),
                        'stats': current_stats,
                        'patches': patches[:10]  # Send only top 10 for performance
                    })
                    
                    self.last_stats = current_stats
                
                # Send alerts if any
                for alert in alerts:
                    await self.connection_manager.broadcast({
                        'type': 'alert',
                        'timestamp': datetime.now().isoformat(),
                        'alert': alert
                    })
                
                # Wait before next check
                await asyncio.sleep(5)  # Check every 5 seconds
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logging.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(10)  # Wait longer on error
    
    def _calculate_stats(self, patches: List[Dict]) -> Dict:
        """Calculate real-time statistics"""
        now = datetime.now()
        
        stats = {
            'total_patches': len(patches),
            'critical_patches': len([p for p in patches if p.get('risk_score', 0) >= 8.0]),
            'high_patches': len([p for p in patches if 6.0 <= p.get('risk_score', 0) < 8.0]),
            'medium_patches': len([p for p in patches if 4.0 <= p.get('risk_score', 0) < 6.0]),
            'low_patches': len([p for p in patches if p.get('risk_score', 0) < 4.0]),
            'pending_patches': len([p for p in patches if p.get('status') == 'pending']),
            'overdue_patches': 0,
            'avg_risk_score': 0,
            'systems_affected': len(set(p.get('system_id', '') for p in patches)),
            'last_updated': now.isoformat()
        }
        
        # Calculate overdue patches
        for patch in patches:
            scheduled_time = datetime.strptime(patch.get('scheduled_time', ''), '%Y-%m-%d %H:%M:%S')
            if scheduled_time < now and patch.get('status') == 'pending':
                stats['overdue_patches'] += 1
        
        # Calculate average risk score
        if patches:
            stats['avg_risk_score'] = sum(p.get('risk_score', 0) for p in patches) / len(patches)
        
        return stats
    
    def _check_alerts(self, stats: Dict, patches: List[Dict]) -> List[Dict]:
        """Check for alert conditions"""
        alerts = []
        
        # Critical patches threshold
        if stats['critical_patches'] >= self.alert_thresholds['critical_patches']:
            alerts.append({
                'level': 'critical',
                'title': 'High Number of Critical Patches',
                'message': f"{stats['critical_patches']} critical patches require immediate attention",
                'action': 'Review and prioritize critical patches'
            })
        
        # High risk patches threshold
        if stats['critical_patches'] + stats['high_patches'] >= self.alert_thresholds['high_risk_patches']:
            alerts.append({
                'level': 'warning',
                'title': 'High Risk Patch Backlog',
                'message': f"{stats['critical_patches'] + stats['high_patches']} high-risk patches pending",
                'action': 'Consider increasing patch deployment capacity'
            })
        
        # Overdue patches
        if stats['overdue_patches'] >= self.alert_thresholds['overdue_patches']:
            alerts.append({
                'level': 'error',
                'title': 'Overdue Patches Detected',
                'message': f"{stats['overdue_patches']} patches are past their scheduled time",
                'action': 'Investigate and reschedule overdue patches'
            })
        
        # New critical vulnerabilities (comparing with last stats)
        if self.last_stats and stats['critical_patches'] > self.last_stats.get('critical_patches', 0):
            new_critical = stats['critical_patches'] - self.last_stats.get('critical_patches', 0)
            alerts.append({
                'level': 'critical',
                'title': 'New Critical Vulnerabilities',
                'message': f"{new_critical} new critical vulnerabilities detected",
                'action': 'Immediate assessment required'
            })
        
        return alerts
    
    async def send_custom_alert(self, alert: Dict):
        """Send a custom alert to all connected clients"""
        await self.connection_manager.broadcast({
            'type': 'custom_alert',
            'timestamp': datetime.now().isoformat(),
            'alert': alert
        })
    
    def update_thresholds(self, new_thresholds: Dict):
        """Update alert thresholds"""
        self.alert_thresholds.update(new_thresholds)
    
    def get_monitoring_status(self) -> Dict:
        """Get current monitoring status"""
        return {
            'active': self.monitoring_active,
            'thresholds': self.alert_thresholds,
            'last_stats': self.last_stats,
            'connections': self.connection_manager.get_connection_stats()
        }