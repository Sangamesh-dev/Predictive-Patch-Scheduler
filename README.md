# Predictive Patch Scheduler

An intelligent vulnerability management and patch scheduling system built with FastAPI backend and modern HTML/CSS/JS frontend.

## 🚀 Next-Level Features

### 🤖 AI/ML-Powered Intelligence
- **Machine Learning Models**: Random Forest and Gradient Boosting for risk prediction
- **Feature Engineering**: Advanced interaction features and importance analysis
- **Predictive Analytics**: AI-enhanced scheduling with confidence scores
- **Model Training**: Automated training with synthetic data generation

### 📊 Advanced Analytics Engine
- **Interactive Visualizations**: Plotly-powered charts and graphs
- **Risk Distribution Analysis**: Histogram and trend analysis
- **System Heatmaps**: Vulnerability mapping across infrastructure
- **Timeline Visualization**: Scheduling timeline with priority color-coding
- **CVSS Analysis**: Scatter plots with exploit availability indicators
- **Comprehensive Reports**: Automated insights and recommendations

### ⚡ Real-Time Monitoring
- **WebSocket Integration**: Live updates and notifications
- **Smart Alerting**: Configurable thresholds with instant notifications
- **Live Statistics**: Real-time dashboard updates
- **Connection Management**: Automatic reconnection and status tracking
- **Custom Alerts**: Manual alert broadcasting system

### 🎨 Professional UI/UX
- **Modern Design**: Glass-morphism effects and gradient backgrounds
- **Responsive Layout**: Mobile-first design with adaptive grids
- **Interactive Elements**: Hover effects, animations, and transitions
- **Dark Mode Ready**: Professional color schemes and typography
- **Accessibility**: WCAG compliant design patterns

### 🔧 Core Scheduling Features
- **Risk Scoring**: Multi-factor risk calculation with ML enhancement
- **Predictive Scheduling**: Intelligent timing based on usage patterns
- **Priority Classification**: 4-tier priority system (Critical/High/Medium/Low)
- **Batch Processing**: Efficient handling of multiple vulnerabilities
- **Historical Tracking**: Complete audit trail and scheduling history

## Project Structure

```
predictive-patch-scheduler/
├── static/
│   ├── index.html         # Main HTML interface
│   ├── styles.css         # Modern CSS styling
│   └── script.js          # JavaScript functionality
├── backend.py             # FastAPI backend server
├── database.py            # SQLite database management
├── scheduler.py           # Main scheduling logic
├── risk_calculator.py     # Risk scoring algorithms
├── data_generator.py      # Sample data generation
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## Installation & Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Backend Server**
   ```bash
   python backend.py
   ```
   The application will be available at `http://localhost:8000`

## 🎯 Quick Start Demo

1. **Generate Sample Data**: Navigate to "Vulnerabilities" → "Generate Sample" and create 10 sample vulnerabilities
2. **Train AI Models**: Go to "AI/ML" → Click "Train Models" to initialize machine learning
3. **Run Enhanced Scheduler**: Use "AI-Enhanced Scheduler" for ML-powered scheduling
4. **Explore Analytics**: Visit "Analytics" for comprehensive visualizations and insights
5. **Enable Real-time**: Go to "Real-time" → "Start Monitoring" for live updates
6. **View Dashboard**: Check the main dashboard for real-time statistics and alerts

## 🔌 API Endpoints

### Core Functionality
- `GET /`: Main application interface
- `GET /api/status`: API status and version
- `POST /vulnerabilities/upload`: Upload vulnerabilities via JSON
- `POST /vulnerabilities/upload-file`: Upload via CSV/JSON file
- `GET /patches/pending`: Get all pending patches
- `POST /scheduler/run`: Run traditional patch scheduler
- `POST /data/generate`: Generate sample vulnerability data

### AI/ML Endpoints
- `POST /ml/predict`: Get ML predictions for vulnerabilities
- `POST /ml/train`: Train ML models with synthetic data
- `GET /ml/insights`: Get ML model insights and feature importance
- `POST /scheduler/run-enhanced`: Run AI-enhanced scheduler

### Analytics Endpoints
- `GET /analytics/dashboard`: Get comprehensive analytics dashboard
- `GET /analytics/chart/{chart_type}`: Get specific analytics chart
  - Types: `risk_distribution`, `priority_pie`, `timeline`, `system_heatmap`, `trend_analysis`, `cvss_analysis`

### Real-time Monitoring
- `WebSocket /ws/{client_id}`: Real-time updates and notifications
- `GET /monitoring/status`: Get monitoring status
- `POST /monitoring/start`: Start real-time monitoring
- `POST /monitoring/stop`: Stop real-time monitoring
- `POST /monitoring/thresholds`: Update alert thresholds
- `POST /monitoring/alert`: Send custom alert

## Database Schema

### Vulnerabilities Table
- `system_id`: Target system identifier
- `patch_id`: Unique patch identifier
- `cve_id`: CVE identifier
- `cvss_score`: CVSS vulnerability score (0-10)
- `description`: Vulnerability description
- `last_seen`: When vulnerability was last detected
- `system_usage_pattern`: Usage pattern (high/medium/low/variable)
- `exploit_available`: Boolean flag for exploit availability
- `system_criticality`: System importance (high/medium/low)

### Scheduled Patches Table
- `vulnerability_id`: Foreign key to vulnerabilities
- `risk_score`: Calculated risk score
- `scheduled_time`: When patch should be applied
- `status`: Current status (pending/completed/failed)

## Risk Calculation

The risk score is calculated using:
1. **Base Score**: CVSS score (0-10)
2. **Exploit Boost**: +2.0 if exploit is available
3. **Criticality Multiplier**: 
   - High: 1.3x
   - Medium: 1.0x
   - Low: 0.7x
4. **Final Score**: Capped at 10.0

## Usage Examples

### Manual Vulnerability Input
```json
{
  "system_id": "WEB-SERVER-01",
  "patch_id": "PATCH-1234",
  "cve_id": "CVE-2024-1234",
  "cvss_score": 8.5,
  "description": "Remote code execution vulnerability",
  "last_seen": "2024-01-15 10:30:00",
  "system_usage_pattern": "high",
  "exploit_available": true,
  "system_criticality": "high"
}
```

### CSV Upload Format
```csv
system_id,patch_id,cve_id,cvss_score,description,last_seen,system_usage_pattern,exploit_available,system_criticality
WEB-SERVER-01,PATCH-1234,CVE-2024-1234,8.5,Remote code execution,2024-01-15 10:30:00,high,true,high
```

## Development Notes

- SQLite database is created automatically on first run
- The system uses a simple heuristic-based scheduling algorithm
- Low usage windows are simulated as 2 AM - 4 AM
- All timestamps are in local system time
- The frontend automatically refreshes data from the backend API

## 🏆 Hackathon-Grade Features Implemented

### ✅ Advanced AI/ML Integration
- **Random Forest & Gradient Boosting**: Production-ready ML models
- **Feature Engineering**: Sophisticated interaction features
- **Real-time Predictions**: Live ML-powered risk assessment
- **Model Explainability**: Feature importance visualization

### ✅ Professional Analytics Suite
- **Interactive Dashboards**: Plotly-powered visualizations
- **Comprehensive Reports**: Automated insights generation
- **Trend Analysis**: Historical and predictive analytics
- **System Intelligence**: Heatmaps and correlation analysis

### ✅ Real-time Architecture
- **WebSocket Integration**: Bi-directional real-time communication
- **Live Monitoring**: Instant alerts and notifications
- **Auto-reconnection**: Robust connection management
- **Scalable Design**: Production-ready real-time infrastructure

### ✅ Enterprise-Grade UI/UX
- **Modern Design System**: Professional visual hierarchy
- **Responsive Framework**: Mobile-first adaptive design
- **Accessibility Compliant**: WCAG 2.1 standards
- **Performance Optimized**: Lazy loading and efficient rendering

### 🚀 Future Roadmap
- **Cloud Integration**: AWS/Azure deployment ready
- **API Gateway**: Rate limiting and authentication
- **Microservices**: Containerized architecture
- **Multi-tenant**: Organization-level isolation
- **Integration Hub**: JIRA, ServiceNow, Slack connectors
- **Advanced ML**: Deep learning and NLP for vulnerability analysis