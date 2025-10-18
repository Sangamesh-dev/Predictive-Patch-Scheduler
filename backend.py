from fastapi import FastAPI, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import csv
import io
import asyncio
from scheduler import PatchScheduler
from data_generator import DataGenerator
from ml_predictor import MLPatchPredictor
from realtime_monitor import ConnectionManager, RealTimeMonitor
from analytics_engine import AnalyticsEngine

app = FastAPI(title="Predictive Patch Scheduler API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize components
scheduler = PatchScheduler()
ml_predictor = MLPatchPredictor()
connection_manager = ConnectionManager()
realtime_monitor = RealTimeMonitor(connection_manager)
analytics_engine = AnalyticsEngine()

class VulnerabilityInput(BaseModel):
    system_id: str
    patch_id: str
    cve_id: str
    cvss_score: float
    description: str
    last_seen: str
    system_usage_pattern: str
    exploit_available: bool = False
    system_criticality: str = "medium"

class AlertThresholds(BaseModel):
    critical_patches: int = 5
    high_risk_patches: int = 10
    overdue_patches: int = 3

@app.get("/", response_class=HTMLResponse)
async def root():
    with open("static/index.html", "r") as f:
        return HTMLResponse(content=f.read(), status_code=200)

@app.get("/api/status")
async def api_status():
    return {"message": "Predictive Patch Scheduler API", "version": "1.0.0"}

@app.post("/vulnerabilities/upload")
async def upload_vulnerabilities(vulnerabilities: List[VulnerabilityInput]):
    """Upload vulnerabilities via JSON payload"""
    try:
        vuln_dicts = [vuln.dict() for vuln in vulnerabilities]
        scheduled_patches = scheduler.process_vulnerabilities(vuln_dicts)
        
        return {
            "status": "success",
            "message": f"Processed {len(vulnerabilities)} vulnerabilities",
            "scheduled_patches": scheduled_patches
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/vulnerabilities/upload-file")
async def upload_file(file: UploadFile = File(...)):
    """Upload vulnerabilities via CSV/JSON file"""
    try:
        content = await file.read()
        
        if file.filename.endswith('.json'):
            vulnerabilities = json.loads(content.decode('utf-8'))
        elif file.filename.endswith('.csv'):
            csv_content = content.decode('utf-8')
            csv_reader = csv.DictReader(io.StringIO(csv_content))
            vulnerabilities = []
            
            for row in csv_reader:
                # Convert string values to appropriate types
                vuln = dict(row)
                vuln['cvss_score'] = float(vuln['cvss_score'])
                vuln['exploit_available'] = vuln.get('exploit_available', 'false').lower() == 'true'
                vulnerabilities.append(vuln)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use JSON or CSV.")
        
        scheduled_patches = scheduler.process_vulnerabilities(vulnerabilities)
        
        return {
            "status": "success",
            "message": f"Processed {len(vulnerabilities)} vulnerabilities from {file.filename}",
            "scheduled_patches": scheduled_patches
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patches/pending")
async def get_pending_patches():
    """Get all pending patches"""
    try:
        patches = scheduler.get_pending_patches()
        return {
            "status": "success",
            "patches": patches,
            "count": len(patches)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/scheduler/run")
async def run_scheduler():
    """Run the patch scheduler"""
    try:
        result = scheduler.run_scheduler()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/data/generate")
async def generate_sample_data(count: int = 10):
    """Generate sample vulnerability data"""
    try:
        vulnerabilities = DataGenerator.generate_vulnerabilities(count)
        scheduled_patches = scheduler.process_vulnerabilities(vulnerabilities)
        
        return {
            "status": "success",
            "message": f"Generated and processed {count} sample vulnerabilities",
            "vulnerabilities": vulnerabilities,
            "scheduled_patches": scheduled_patches
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# WebSocket endpoint for real-time updates
@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await connection_manager.connect(websocket, client_id)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get('type') == 'ping':
                await connection_manager.send_personal_message({
                    'type': 'pong',
                    'timestamp': message.get('timestamp')
                }, websocket)
            elif message.get('type') == 'start_monitoring':
                await realtime_monitor.start_monitoring(scheduler)
            elif message.get('type') == 'stop_monitoring':
                await realtime_monitor.stop_monitoring()
                
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)

# ML-Enhanced Endpoints
@app.post("/ml/predict")
async def ml_predict_vulnerabilities(vulnerabilities: List[VulnerabilityInput]):
    """Get ML predictions for vulnerabilities"""
    try:
        vuln_dicts = [vuln.dict() for vuln in vulnerabilities]
        predictions = ml_predictor.predict_risk_and_priority(vuln_dicts)
        
        return {
            "status": "success",
            "predictions": predictions,
            "model_insights": ml_predictor.get_model_insights()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ml/train")
async def train_ml_models():
    """Train ML models with synthetic data"""
    try:
        results = ml_predictor.train_models()
        return {
            "status": "success",
            "message": "ML models trained successfully",
            "metrics": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ml/insights")
async def get_ml_insights():
    """Get ML model insights and feature importance"""
    try:
        insights = ml_predictor.get_model_insights()
        return {
            "status": "success",
            "insights": insights
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Analytics Endpoints
@app.get("/analytics/dashboard")
async def get_analytics_dashboard():
    """Get comprehensive analytics dashboard"""
    try:
        patches = scheduler.get_pending_patches()
        report = analytics_engine.generate_comprehensive_report(patches)
        
        return {
            "status": "success",
            "analytics": report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/analytics/chart/{chart_type}")
async def get_analytics_chart(chart_type: str):
    """Get specific analytics chart"""
    try:
        patches = scheduler.get_pending_patches()
        
        chart_generators = {
            'risk_distribution': analytics_engine.generate_risk_distribution_chart,
            'priority_pie': analytics_engine.generate_priority_pie_chart,
            'timeline': analytics_engine.generate_timeline_chart,
            'system_heatmap': analytics_engine.generate_system_heatmap,
            'trend_analysis': analytics_engine.generate_trend_analysis,
            'cvss_analysis': analytics_engine.generate_cvss_analysis
        }
        
        if chart_type not in chart_generators:
            raise HTTPException(status_code=400, detail="Invalid chart type")
        
        chart_data = chart_generators[chart_type](patches)
        
        return {
            "status": "success",
            "chart_data": chart_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Real-time Monitoring Endpoints
@app.get("/monitoring/status")
async def get_monitoring_status():
    """Get real-time monitoring status"""
    try:
        status = realtime_monitor.get_monitoring_status()
        return {
            "status": "success",
            "monitoring": status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/monitoring/start")
async def start_monitoring():
    """Start real-time monitoring"""
    try:
        await realtime_monitor.start_monitoring(scheduler)
        return {
            "status": "success",
            "message": "Real-time monitoring started"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/monitoring/stop")
async def stop_monitoring():
    """Stop real-time monitoring"""
    try:
        await realtime_monitor.stop_monitoring()
        return {
            "status": "success",
            "message": "Real-time monitoring stopped"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/monitoring/thresholds")
async def update_alert_thresholds(thresholds: AlertThresholds):
    """Update alert thresholds"""
    try:
        realtime_monitor.update_thresholds(thresholds.dict())
        return {
            "status": "success",
            "message": "Alert thresholds updated",
            "thresholds": thresholds.dict()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/monitoring/alert")
async def send_custom_alert(alert: Dict[str, Any]):
    """Send custom alert to all connected clients"""
    try:
        await realtime_monitor.send_custom_alert(alert)
        return {
            "status": "success",
            "message": "Alert sent to all connected clients"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Enhanced Scheduler with ML
@app.post("/scheduler/run-enhanced")
async def run_enhanced_scheduler():
    """Run enhanced scheduler with ML predictions"""
    try:
        # Get all vulnerabilities
        vulnerabilities = scheduler.db.get_all_vulnerabilities()
        
        if not vulnerabilities:
            return {
                'status': 'no_vulnerabilities',
                'message': 'No vulnerabilities found in database'
            }
        
        # Get ML predictions
        ml_predictions = ml_predictor.predict_risk_and_priority(vulnerabilities)
        
        # Process with enhanced scheduling
        enhanced_patches = []
        for prediction in ml_predictions:
            # Use ML risk score if available, fallback to traditional
            risk_score = prediction.get('ml_risk_score', prediction.get('risk_score', 0))
            priority = prediction.get('ml_priority', 'medium')
            
            # Enhanced scheduling logic
            scheduled_time = scheduler.risk_calc.calculate_scheduled_time(priority)
            
            # Store in database
            vuln_id = prediction.get('id')
            if vuln_id:
                scheduler.db.schedule_patch(vuln_id, risk_score, scheduled_time)
            
            enhanced_patches.append({
                'vulnerability_id': vuln_id,
                'system_id': prediction['system_id'],
                'patch_id': prediction['patch_id'],
                'ml_risk_score': risk_score,
                'ml_priority': priority,
                'confidence': prediction.get('confidence', 0),
                'scheduled_time': scheduled_time
            })
        
        return {
            'status': 'success',
            'message': f'Enhanced scheduling completed for {len(enhanced_patches)} patches',
            'enhanced_patches': enhanced_patches,
            'ml_insights': ml_predictor.get_model_insights()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)