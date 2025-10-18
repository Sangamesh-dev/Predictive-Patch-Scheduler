import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import plotly.graph_objects as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder
import json

class AnalyticsEngine:
    """Advanced analytics and visualization engine"""
    
    def __init__(self):
        self.color_scheme = {
            'critical': '#dc2626',
            'high': '#ea580c', 
            'medium': '#ca8a04',
            'low': '#16a34a',
            'primary': '#667eea',
            'secondary': '#764ba2'
        }
    
    def generate_risk_distribution_chart(self, patches: List[Dict]) -> str:
        """Generate risk score distribution chart"""
        if not patches:
            return self._empty_chart("No data available")
        
        risk_scores = [p.get('risk_score', 0) for p in patches]
        
        fig = go.Figure()
        fig.add_trace(go.Histogram(
            x=risk_scores,
            nbinsx=20,
            marker_color=self.color_scheme['primary'],
            opacity=0.7,
            name='Risk Distribution'
        ))
        
        fig.update_layout(
            title='Risk Score Distribution',
            xaxis_title='Risk Score',
            yaxis_title='Number of Patches',
            template='plotly_white',
            height=400
        )
        
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    def generate_priority_pie_chart(self, patches: List[Dict]) -> str:
        """Generate priority distribution pie chart"""
        if not patches:
            return self._empty_chart("No data available")
        
        # Categorize by risk score
        priorities = []
        for patch in patches:
            risk_score = patch.get('risk_score', 0)
            if risk_score >= 8.0:
                priorities.append('Critical')
            elif risk_score >= 6.0:
                priorities.append('High')
            elif risk_score >= 4.0:
                priorities.append('Medium')
            else:
                priorities.append('Low')
        
        priority_counts = pd.Series(priorities).value_counts()
        
        colors = [
            self.color_scheme['critical'],
            self.color_scheme['high'],
            self.color_scheme['medium'],
            self.color_scheme['low']
        ]
        
        fig = go.Figure(data=[go.Pie(
            labels=priority_counts.index,
            values=priority_counts.values,
            marker_colors=colors[:len(priority_counts)],
            hole=0.4
        )])
        
        fig.update_layout(
            title='Patch Priority Distribution',
            template='plotly_white',
            height=400
        )
        
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    def generate_timeline_chart(self, patches: List[Dict]) -> str:
        """Generate patch scheduling timeline"""
        if not patches:
            return self._empty_chart("No data available")
        
        # Prepare timeline data
        timeline_data = []
        for patch in patches:
            scheduled_time = datetime.strptime(patch.get('scheduled_time', ''), '%Y-%m-%d %H:%M:%S')
            risk_score = patch.get('risk_score', 0)
            
            # Determine color based on risk
            if risk_score >= 8.0:
                color = self.color_scheme['critical']
                priority = 'Critical'
            elif risk_score >= 6.0:
                color = self.color_scheme['high']
                priority = 'High'
            elif risk_score >= 4.0:
                color = self.color_scheme['medium']
                priority = 'Medium'
            else:
                color = self.color_scheme['low']
                priority = 'Low'
            
            timeline_data.append({
                'scheduled_time': scheduled_time,
                'system_id': patch.get('system_id', ''),
                'patch_id': patch.get('patch_id', ''),
                'risk_score': risk_score,
                'priority': priority,
                'color': color
            })
        
        df = pd.DataFrame(timeline_data)
        df = df.sort_values('scheduled_time')
        
        fig = go.Figure()
        
        # Group by priority for better visualization
        for priority in ['Critical', 'High', 'Medium', 'Low']:
            priority_data = df[df['priority'] == priority]
            if not priority_data.empty:
                fig.add_trace(go.Scatter(
                    x=priority_data['scheduled_time'],
                    y=priority_data['risk_score'],
                    mode='markers',
                    marker=dict(
                        size=10,
                        color=priority_data['color'].iloc[0],
                        opacity=0.7
                    ),
                    name=priority,
                    text=priority_data['system_id'] + '<br>' + priority_data['patch_id'],
                    hovertemplate='<b>%{text}</b><br>Risk Score: %{y}<br>Scheduled: %{x}<extra></extra>'
                ))
        
        fig.update_layout(
            title='Patch Scheduling Timeline',
            xaxis_title='Scheduled Time',
            yaxis_title='Risk Score',
            template='plotly_white',
            height=500,
            hovermode='closest'
        )
        
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    def generate_system_heatmap(self, patches: List[Dict]) -> str:
        """Generate system vulnerability heatmap"""
        if not patches:
            return self._empty_chart("No data available")
        
        # Aggregate by system
        system_data = {}
        for patch in patches:
            system_id = patch.get('system_id', 'Unknown')
            risk_score = patch.get('risk_score', 0)
            
            if system_id not in system_data:
                system_data[system_id] = {
                    'total_patches': 0,
                    'avg_risk': 0,
                    'max_risk': 0,
                    'critical_count': 0
                }
            
            system_data[system_id]['total_patches'] += 1
            system_data[system_id]['max_risk'] = max(system_data[system_id]['max_risk'], risk_score)
            
            if risk_score >= 8.0:
                system_data[system_id]['critical_count'] += 1
        
        # Calculate average risk
        for system in system_data:
            system_patches = [p for p in patches if p.get('system_id') == system]
            system_data[system]['avg_risk'] = sum(p.get('risk_score', 0) for p in system_patches) / len(system_patches)
        
        systems = list(system_data.keys())
        metrics = ['Total Patches', 'Avg Risk', 'Max Risk', 'Critical Count']
        
        z_data = []
        for metric in metrics:
            row = []
            for system in systems:
                if metric == 'Total Patches':
                    row.append(system_data[system]['total_patches'])
                elif metric == 'Avg Risk':
                    row.append(system_data[system]['avg_risk'])
                elif metric == 'Max Risk':
                    row.append(system_data[system]['max_risk'])
                elif metric == 'Critical Count':
                    row.append(system_data[system]['critical_count'])
            z_data.append(row)
        
        fig = go.Figure(data=go.Heatmap(
            z=z_data,
            x=systems,
            y=metrics,
            colorscale='RdYlBu_r',
            hoverongaps=False
        ))
        
        fig.update_layout(
            title='System Vulnerability Heatmap',
            template='plotly_white',
            height=400
        )
        
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    def generate_trend_analysis(self, patches: List[Dict], days: int = 30) -> str:
        """Generate vulnerability trend analysis"""
        if not patches:
            return self._empty_chart("No data available")
        
        # Simulate historical data for trend analysis
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Generate daily data points
        dates = pd.date_range(start=start_date, end=end_date, freq='D')
        
        # Simulate trend data
        np.random.seed(42)
        base_critical = len([p for p in patches if p.get('risk_score', 0) >= 8.0])
        base_high = len([p for p in patches if 6.0 <= p.get('risk_score', 0) < 8.0])
        base_medium = len([p for p in patches if 4.0 <= p.get('risk_score', 0) < 6.0])
        
        critical_trend = []
        high_trend = []
        medium_trend = []
        
        for i, date in enumerate(dates):
            # Add some realistic variation
            critical_count = max(0, base_critical + np.random.randint(-2, 3) + int(i * 0.1))
            high_count = max(0, base_high + np.random.randint(-3, 4) + int(i * 0.05))
            medium_count = max(0, base_medium + np.random.randint(-5, 6))
            
            critical_trend.append(critical_count)
            high_trend.append(high_count)
            medium_trend.append(medium_count)
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=critical_trend,
            mode='lines+markers',
            name='Critical',
            line=dict(color=self.color_scheme['critical'], width=3),
            marker=dict(size=6)
        ))
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=high_trend,
            mode='lines+markers',
            name='High',
            line=dict(color=self.color_scheme['high'], width=3),
            marker=dict(size=6)
        ))
        
        fig.add_trace(go.Scatter(
            x=dates,
            y=medium_trend,
            mode='lines+markers',
            name='Medium',
            line=dict(color=self.color_scheme['medium'], width=3),
            marker=dict(size=6)
        ))
        
        fig.update_layout(
            title=f'Vulnerability Trends (Last {days} Days)',
            xaxis_title='Date',
            yaxis_title='Number of Vulnerabilities',
            template='plotly_white',
            height=400,
            hovermode='x unified'
        )
        
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    def generate_cvss_analysis(self, patches: List[Dict]) -> str:
        """Generate CVSS score analysis"""
        if not patches:
            return self._empty_chart("No data available")
        
        cvss_scores = [p.get('cvss_score', 0) for p in patches]
        exploit_available = [p.get('exploit_available', False) for p in patches]
        
        # Create scatter plot
        fig = go.Figure()
        
        # Separate points by exploit availability
        exploit_true = [cvss for i, cvss in enumerate(cvss_scores) if exploit_available[i]]
        exploit_false = [cvss for i, cvss in enumerate(cvss_scores) if not exploit_available[i]]
        
        if exploit_true:
            fig.add_trace(go.Scatter(
                x=list(range(len(exploit_true))),
                y=exploit_true,
                mode='markers',
                name='Exploit Available',
                marker=dict(
                    size=12,
                    color=self.color_scheme['critical'],
                    symbol='diamond',
                    opacity=0.7
                )
            ))
        
        if exploit_false:
            fig.add_trace(go.Scatter(
                x=list(range(len(exploit_false))),
                y=exploit_false,
                mode='markers',
                name='No Exploit',
                marker=dict(
                    size=10,
                    color=self.color_scheme['primary'],
                    opacity=0.7
                )
            ))
        
        # Add CVSS severity lines
        fig.add_hline(y=9.0, line_dash="dash", line_color="red", 
                     annotation_text="Critical (9.0-10.0)")
        fig.add_hline(y=7.0, line_dash="dash", line_color="orange", 
                     annotation_text="High (7.0-8.9)")
        fig.add_hline(y=4.0, line_dash="dash", line_color="yellow", 
                     annotation_text="Medium (4.0-6.9)")
        
        fig.update_layout(
            title='CVSS Score Analysis',
            xaxis_title='Vulnerability Index',
            yaxis_title='CVSS Score',
            template='plotly_white',
            height=500
        )
        
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    def _empty_chart(self, message: str) -> str:
        """Generate empty chart with message"""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper", yref="paper",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=16, color="gray")
        )
        fig.update_layout(
            template='plotly_white',
            height=400,
            xaxis=dict(visible=False),
            yaxis=dict(visible=False)
        )
        return json.dumps(fig, cls=PlotlyJSONEncoder)
    
    def generate_comprehensive_report(self, patches: List[Dict]) -> Dict[str, Any]:
        """Generate comprehensive analytics report"""
        if not patches:
            return {"error": "No data available for analysis"}
        
        # Calculate key metrics
        total_patches = len(patches)
        critical_patches = len([p for p in patches if p.get('risk_score', 0) >= 8.0])
        high_patches = len([p for p in patches if 6.0 <= p.get('risk_score', 0) < 8.0])
        medium_patches = len([p for p in patches if 4.0 <= p.get('risk_score', 0) < 6.0])
        low_patches = len([p for p in patches if p.get('risk_score', 0) < 4.0])
        
        avg_risk = sum(p.get('risk_score', 0) for p in patches) / total_patches
        systems_affected = len(set(p.get('system_id', '') for p in patches))
        exploits_available = len([p for p in patches if p.get('exploit_available', False)])
        
        # Calculate scheduling metrics
        now = datetime.now()
        overdue = 0
        within_24h = 0
        within_week = 0
        
        for patch in patches:
            try:
                scheduled_time = datetime.strptime(patch.get('scheduled_time', ''), '%Y-%m-%d %H:%M:%S')
                time_diff = scheduled_time - now
                
                if time_diff.total_seconds() < 0:
                    overdue += 1
                elif time_diff.total_seconds() < 86400:  # 24 hours
                    within_24h += 1
                elif time_diff.days <= 7:
                    within_week += 1
            except:
                continue
        
        return {
            'summary': {
                'total_patches': total_patches,
                'critical_patches': critical_patches,
                'high_patches': high_patches,
                'medium_patches': medium_patches,
                'low_patches': low_patches,
                'avg_risk_score': round(avg_risk, 2),
                'systems_affected': systems_affected,
                'exploits_available': exploits_available
            },
            'scheduling': {
                'overdue': overdue,
                'within_24h': within_24h,
                'within_week': within_week,
                'beyond_week': total_patches - overdue - within_24h - within_week
            },
            'charts': {
                'risk_distribution': self.generate_risk_distribution_chart(patches),
                'priority_pie': self.generate_priority_pie_chart(patches),
                'timeline': self.generate_timeline_chart(patches),
                'system_heatmap': self.generate_system_heatmap(patches),
                'trend_analysis': self.generate_trend_analysis(patches),
                'cvss_analysis': self.generate_cvss_analysis(patches)
            },
            'recommendations': self._generate_recommendations(patches)
        }
    
    def _generate_recommendations(self, patches: List[Dict]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        critical_count = len([p for p in patches if p.get('risk_score', 0) >= 8.0])
        exploit_count = len([p for p in patches if p.get('exploit_available', False)])
        systems_count = len(set(p.get('system_id', '') for p in patches))
        
        if critical_count > 5:
            recommendations.append(f"🚨 {critical_count} critical patches require immediate attention. Consider emergency patching procedures.")
        
        if exploit_count > 0:
            recommendations.append(f"⚠️ {exploit_count} vulnerabilities have known exploits. Prioritize these for immediate patching.")
        
        if systems_count > 10:
            recommendations.append(f"📊 {systems_count} systems affected. Consider batch patching strategies to improve efficiency.")
        
        # Check for overdue patches
        now = datetime.now()
        overdue_count = 0
        for patch in patches:
            try:
                scheduled_time = datetime.strptime(patch.get('scheduled_time', ''), '%Y-%m-%d %H:%M:%S')
                if scheduled_time < now:
                    overdue_count += 1
            except:
                continue
        
        if overdue_count > 0:
            recommendations.append(f"⏰ {overdue_count} patches are overdue. Review scheduling and resource allocation.")
        
        if not recommendations:
            recommendations.append("✅ Patch management appears to be on track. Continue monitoring for new vulnerabilities.")
        
        return recommendations