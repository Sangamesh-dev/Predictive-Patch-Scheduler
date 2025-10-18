// API Configuration
const API_BASE = '';

// Global state
let currentPage = 'dashboard';
let patchesData = [];
let websocket = null;
let isMonitoring = false;
let analyticsData = null;

// DOM Elements (will be initialized after DOM loads)
let navItems, pageContents, loadingOverlay, toastContainer;

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM Content Loaded - Initializing app...');
    
    // Initialize DOM elements
    navItems = document.querySelectorAll('.nav-item');
    pageContents = document.querySelectorAll('.page-content');
    loadingOverlay = document.getElementById('loadingOverlay');
    toastContainer = document.getElementById('toastContainer');
    
    console.log('Found elements:', {
        navItems: navItems.length,
        pageContents: pageContents.length,
        loadingOverlay: !!loadingOverlay,
        toastContainer: !!toastContainer
    });
    
    initializeNavigation();
    initializeEventListeners();
    loadDashboardData();
});

// Navigation
function initializeNavigation() {
    console.log('Initializing navigation, found nav items:', navItems.length);
    navItems.forEach((item, index) => {
        console.log(`Adding click listener to nav item ${index}:`, item.dataset.page);
        item.addEventListener('click', (e) => {
            console.log('Nav item clicked:', item.dataset.page);
            const page = item.dataset.page;
            switchPage(page);
        });
    });
}

function switchPage(page) {
    console.log('Switching to page:', page);
    // Update navigation
    navItems.forEach(item => {
        item.classList.toggle('active', item.dataset.page === page);
    });
    
    // Update page content
    pageContents.forEach(content => {
        content.classList.toggle('hidden', !content.id.startsWith(page));
    });
    
    // Update header
    const pageTitle = document.querySelector('.page-title');
    const pageSubtitle = document.querySelector('.page-subtitle');
    
    if (!pageTitle || !pageSubtitle) {
        console.warn('Page title or subtitle elements not found');
        return;
    }
    
    const pageTitles = {
        dashboard: { title: 'Dashboard', subtitle: 'Monitor and manage your patch schedule' },
        vulnerabilities: { title: 'Vulnerabilities', subtitle: 'Add and manage vulnerability data' },
        scheduler: { title: 'Scheduler', subtitle: 'Run intelligent patch scheduling' },
        analytics: { title: 'Analytics', subtitle: 'Advanced analytics and insights' },
        ml: { title: 'AI/ML', subtitle: 'Machine learning powered predictions' },
        monitoring: { title: 'Real-time', subtitle: 'Live monitoring and alerts' },
        history: { title: 'History', subtitle: 'View patch scheduling history' }
    };
    
    const pageInfo = pageTitles[page];
    if (pageInfo) {
        pageTitle.textContent = pageInfo.title;
        pageSubtitle.textContent = pageInfo.subtitle;
    }
    
    currentPage = page;
    
    // Load page-specific data
    if (page === 'dashboard') {
        loadDashboardData();
    } else if (page === 'analytics') {
        loadAnalyticsData();
    } else if (page === 'ml') {
        loadMLData();
    } else if (page === 'monitoring') {
        initializeMonitoring();
    } else if (page === 'history') {
        loadHistoryData();
    }
}

// Event Listeners
function initializeEventListeners() {
    // Refresh button
    document.getElementById('refreshBtn')?.addEventListener('click', () => {
        if (currentPage === 'dashboard') {
            loadDashboardData();
        } else if (currentPage === 'analytics') {
            loadAnalyticsData();
        } else if (currentPage === 'ml') {
            loadMLData();
        } else if (currentPage === 'history') {
            loadHistoryData();
        }
    });
    
    // Generate sample data
    document.getElementById('generateSampleBtn')?.addEventListener('click', generateSampleData);
    
    // Manual vulnerability form
    document.getElementById('vulnerabilityForm')?.addEventListener('submit', handleVulnerabilitySubmit);
    
    // Run scheduler
    document.getElementById('runSchedulerBtn')?.addEventListener('click', runScheduler);
    
    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const tab = btn.dataset.tab;
            switchTab(tab);
        });
    });
    
    // File upload
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    
    uploadArea?.addEventListener('click', () => fileInput.click());
    uploadArea?.addEventListener('dragover', handleDragOver);
    uploadArea?.addEventListener('drop', handleFileDrop);
    fileInput?.addEventListener('change', handleFileSelect);
    
    // Filters
    document.getElementById('filterStatus')?.addEventListener('change', filterPatches);
    document.getElementById('historyStatusFilter')?.addEventListener('change', filterHistory);
    document.getElementById('historySystemFilter')?.addEventListener('change', filterHistory);
    
    // Analytics page
    document.getElementById('refreshAnalyticsBtn')?.addEventListener('click', loadAnalyticsData);
    
    // ML page
    document.getElementById('trainModelsBtn')?.addEventListener('click', trainMLModels);
    document.getElementById('runMLPredictionsBtn')?.addEventListener('click', runMLPredictions);
    document.getElementById('runEnhancedSchedulerBtn')?.addEventListener('click', runEnhancedScheduler);
    
    // Initialize WebSocket connection
    initializeWebSocket();
}

// API Functions
async function apiCall(endpoint, options = {}) {
    showLoading();
    try {
        const response = await fetch(API_BASE + endpoint, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('API call failed:', error);
        showToast('API call failed: ' + error.message, 'error');
        return null;
    } finally {
        hideLoading();
    }
}

// Dashboard Functions
async function loadDashboardData() {
    const result = await apiCall('/patches/pending');
    
    if (result && result.status === 'success') {
        patchesData = result.patches;
        updateDashboardStats(patchesData);
        updatePatchesTable(patchesData);
    } else {
        showToast('Failed to load dashboard data', 'error');
    }
}

function updateDashboardStats(patches) {
    const totalPatches = patches.length;
    const criticalPatches = patches.filter(p => p.risk_score >= 8.0).length;
    const pendingPatches = patches.filter(p => p.status === 'pending').length;
    const avgRiskScore = totalPatches > 0 ? 
        (patches.reduce((sum, p) => sum + p.risk_score, 0) / totalPatches).toFixed(1) : '0.0';
    
    document.getElementById('totalPatches').textContent = totalPatches;
    document.getElementById('criticalPatches').textContent = criticalPatches;
    document.getElementById('pendingPatches').textContent = pendingPatches;
    document.getElementById('avgRiskScore').textContent = avgRiskScore;
}

function updatePatchesTable(patches) {
    const tbody = document.getElementById('patchesTableBody');
    tbody.innerHTML = '';
    
    if (patches.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; padding: 2rem; color: #6b7280;">No patches found</td></tr>';
        return;
    }
    
    patches.forEach(patch => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${patch.system_id}</td>
            <td>${patch.patch_id}</td>
            <td>${patch.cve_id}</td>
            <td>${patch.cvss_score}</td>
            <td><span class="risk-badge ${getRiskClass(patch.risk_score)}">${patch.risk_score.toFixed(1)}</span></td>
            <td>${formatDateTime(patch.scheduled_time)}</td>
            <td><span class="status-badge status-${patch.status}">${patch.status}</span></td>
        `;
        tbody.appendChild(row);
    });
}

function getRiskClass(score) {
    if (score >= 8.0) return 'risk-critical';
    if (score >= 6.0) return 'risk-high';
    if (score >= 4.0) return 'risk-medium';
    return 'risk-low';
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Vulnerability Management
async function generateSampleData() {
    const count = parseInt(document.getElementById('sampleCount').value);
    
    const result = await apiCall('/data/generate', {
        method: 'POST',
        body: JSON.stringify({ count })
    });
    
    if (result && result.status === 'success') {
        showToast(`Generated ${count} sample vulnerabilities successfully!`, 'success');
        if (currentPage === 'dashboard') {
            loadDashboardData();
        }
    }
}

async function handleVulnerabilitySubmit(e) {
    e.preventDefault();
    
    const formData = {
        system_id: document.getElementById('systemId').value,
        patch_id: document.getElementById('patchId').value,
        cve_id: document.getElementById('cveId').value,
        cvss_score: parseFloat(document.getElementById('cvssScore').value),
        description: document.getElementById('description').value,
        last_seen: new Date().toISOString().slice(0, 19).replace('T', ' '),
        system_usage_pattern: document.getElementById('usagePattern').value,
        exploit_available: document.getElementById('exploitAvailable').checked,
        system_criticality: document.getElementById('systemCriticality').value
    };
    
    const result = await apiCall('/vulnerabilities/upload', {
        method: 'POST',
        body: JSON.stringify([formData])
    });
    
    if (result && result.status === 'success') {
        showToast('Vulnerability added successfully!', 'success');
        document.getElementById('vulnerabilityForm').reset();
        if (currentPage === 'dashboard') {
            loadDashboardData();
        }
    }
}

// Scheduler Functions
async function runScheduler() {
    const result = await apiCall('/scheduler/run', {
        method: 'POST'
    });
    
    if (result) {
        const resultsDiv = document.getElementById('schedulerResults');
        resultsDiv.classList.remove('hidden');
        
        if (result.status === 'success') {
            showToast(result.message, 'success');
            
            if (result.new_patches && result.new_patches.length > 0) {
                resultsDiv.innerHTML = `
                    <h3>Newly Scheduled Patches</h3>
                    <div class="table-container">
                        <table class="patches-table">
                            <thead>
                                <tr>
                                    <th>System ID</th>
                                    <th>Patch ID</th>
                                    <th>Priority</th>
                                    <th>Scheduled Time</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${result.new_patches.map(patch => `
                                    <tr>
                                        <td>${patch.system_id}</td>
                                        <td>${patch.patch_id}</td>
                                        <td><span class="priority-badge ${patch.priority}">${patch.priority}</span></td>
                                        <td>${formatDateTime(patch.scheduled_time)}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                `;
            } else {
                resultsDiv.innerHTML = '<p>No new patches were scheduled.</p>';
            }
        } else if (result.status === 'no_vulnerabilities') {
            showToast('No vulnerabilities found. Upload some data first.', 'info');
            resultsDiv.innerHTML = '<p>No vulnerabilities found. Please upload vulnerability data first.</p>';
        } else if (result.status === 'all_scheduled') {
            showToast('All vulnerabilities are already scheduled.', 'info');
            resultsDiv.innerHTML = '<p>All vulnerabilities are already scheduled.</p>';
        }
        
        // Refresh dashboard if we're on it
        if (currentPage === 'dashboard') {
            setTimeout(loadDashboardData, 1000);
        }
    }
}

// Analytics Functions
async function loadAnalyticsData() {
    const result = await apiCall('/analytics/dashboard');
    
    if (result && result.status === 'success') {
        analyticsData = result.analytics;
        updateAnalyticsSummary(analyticsData.summary);
        updateAnalyticsCharts(analyticsData.charts);
        updateRecommendations(analyticsData.recommendations);
    }
}

function updateAnalyticsSummary(summary) {
    const summaryContainer = document.getElementById('analyticsSummary');
    if (!summaryContainer) return;
    
    summaryContainer.innerHTML = `
        <div class="summary-item critical">
            <h4>${summary.critical_patches}</h4>
            <p>Critical Patches</p>
        </div>
        <div class="summary-item high">
            <h4>${summary.high_patches}</h4>
            <p>High Priority</p>
        </div>
        <div class="summary-item medium">
            <h4>${summary.medium_patches}</h4>
            <p>Medium Priority</p>
        </div>
        <div class="summary-item low">
            <h4>${summary.low_patches}</h4>
            <p>Low Priority</p>
        </div>
        <div class="summary-item">
            <h4>${summary.avg_risk_score}</h4>
            <p>Avg Risk Score</p>
        </div>
        <div class="summary-item">
            <h4>${summary.systems_affected}</h4>
            <p>Systems Affected</p>
        </div>
        <div class="summary-item">
            <h4>${summary.exploits_available}</h4>
            <p>Exploits Available</p>
        </div>
    `;
}

function updateAnalyticsCharts(charts) {
    // Risk Distribution Chart
    if (charts.risk_distribution) {
        const chartData = JSON.parse(charts.risk_distribution);
        Plotly.newPlot('riskDistributionChart', chartData.data, chartData.layout, {responsive: true});
    }
    
    // Priority Pie Chart
    if (charts.priority_pie) {
        const chartData = JSON.parse(charts.priority_pie);
        Plotly.newPlot('priorityPieChart', chartData.data, chartData.layout, {responsive: true});
    }
    
    // Timeline Chart
    if (charts.timeline) {
        const chartData = JSON.parse(charts.timeline);
        Plotly.newPlot('timelineChart', chartData.data, chartData.layout, {responsive: true});
    }
    
    // System Heatmap
    if (charts.system_heatmap) {
        const chartData = JSON.parse(charts.system_heatmap);
        Plotly.newPlot('systemHeatmapChart', chartData.data, chartData.layout, {responsive: true});
    }
    
    // Trend Analysis
    if (charts.trend_analysis) {
        const chartData = JSON.parse(charts.trend_analysis);
        Plotly.newPlot('trendAnalysisChart', chartData.data, chartData.layout, {responsive: true});
    }
    
    // CVSS Analysis
    if (charts.cvss_analysis) {
        const chartData = JSON.parse(charts.cvss_analysis);
        Plotly.newPlot('cvssAnalysisChart', chartData.data, chartData.layout, {responsive: true});
    }
}

function updateRecommendations(recommendations) {
    const container = document.getElementById('recommendationsList');
    if (!container) return;
    
    container.innerHTML = recommendations.map(rec => `
        <div class="recommendation-item">
            <i class="fas fa-lightbulb"></i>
            <span>${rec}</span>
        </div>
    `).join('');
}

// ML Functions
async function loadMLData() {
    const insights = await apiCall('/ml/insights');
    
    if (insights && insights.status === 'success') {
        updateModelStatus(insights.insights);
        updateFeatureImportance(insights.insights);
    }
}

function updateModelStatus(insights) {
    const container = document.getElementById('modelStatus');
    if (!container) return;
    
    const isTrained = insights.training_status === 'trained';
    
    container.innerHTML = `
        <div class="model-item">
            <span class="model-name">Risk Prediction Model</span>
            <span class="model-status-badge ${isTrained ? 'trained' : 'not-trained'}">
                ${isTrained ? 'Trained' : 'Not Trained'}
            </span>
        </div>
        <div class="model-item">
            <span class="model-name">Priority Classification Model</span>
            <span class="model-status-badge ${isTrained ? 'trained' : 'not-trained'}">
                ${isTrained ? 'Trained' : 'Not Trained'}
            </span>
        </div>
        <div class="model-item">
            <span class="model-name">Model Type</span>
            <span class="model-status-badge trained">
                ${insights.model_types?.risk || 'Random Forest'}
            </span>
        </div>
    `;
}

async function trainMLModels() {
    const result = await apiCall('/ml/train', { method: 'POST' });
    
    if (result && result.status === 'success') {
        showToast('ML models trained successfully!', 'success');
        loadMLData(); // Refresh the ML data
    }
}

async function runMLPredictions() {
    showToast('ML predictions feature coming soon!', 'info');
}

async function runEnhancedScheduler() {
    const result = await apiCall('/scheduler/run-enhanced', { method: 'POST' });
    
    if (result && result.status === 'success') {
        showToast('AI-Enhanced scheduling completed!', 'success');
        updateEnhancedSchedulerResults(result);
    }
}

function updateEnhancedSchedulerResults(result) {
    const container = document.getElementById('enhancedSchedulerResults');
    if (!container) return;
    
    container.classList.remove('hidden');
    container.innerHTML = `
        <h3>AI-Enhanced Scheduling Results</h3>
        <p>${result.message}</p>
        <div class="table-container">
            <table class="patches-table">
                <thead>
                    <tr>
                        <th>System ID</th>
                        <th>Patch ID</th>
                        <th>ML Risk Score</th>
                        <th>ML Priority</th>
                        <th>Confidence</th>
                        <th>Scheduled Time</th>
                    </tr>
                </thead>
                <tbody>
                    ${result.enhanced_patches.map(patch => `
                        <tr>
                            <td>${patch.system_id}</td>
                            <td>${patch.patch_id}</td>
                            <td><span class="risk-badge ${getRiskClass(patch.ml_risk_score)}">${patch.ml_risk_score.toFixed(1)}</span></td>
                            <td><span class="priority-badge ${patch.ml_priority}">${patch.ml_priority}</span></td>
                            <td>${(patch.confidence * 100).toFixed(1)}%</td>
                            <td>${formatDateTime(patch.scheduled_time)}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

// WebSocket Functions
function initializeWebSocket() {
    const clientId = 'client_' + Math.random().toString(36).substr(2, 9);
    const wsUrl = `ws://localhost:8000/ws/${clientId}`;
    
    websocket = new WebSocket(wsUrl);
    
    websocket.onopen = function(event) {
        updateConnectionStatus(true);
        console.log('WebSocket connected');
    };
    
    websocket.onmessage = function(event) {
        const message = JSON.parse(event.data);
        handleWebSocketMessage(message);
    };
    
    websocket.onclose = function(event) {
        updateConnectionStatus(false);
        console.log('WebSocket disconnected');
        
        // Attempt to reconnect after 5 seconds
        setTimeout(initializeWebSocket, 5000);
    };
    
    websocket.onerror = function(error) {
        console.error('WebSocket error:', error);
        updateConnectionStatus(false);
    };
}

function handleWebSocketMessage(message) {
    switch (message.type) {
        case 'stats_update':
            if (currentPage === 'dashboard') {
                updateDashboardStats(message.stats);
                updatePatchesTable(message.patches);
            }
            updateLiveStats(message.stats);
            break;
            
        case 'alert':
            addLiveAlert(message.alert);
            break;
            
        case 'monitoring_started':
            isMonitoring = true;
            updateMonitoringStatus();
            break;
            
        case 'monitoring_stopped':
            isMonitoring = false;
            updateMonitoringStatus();
            break;
            
        case 'connection_established':
            console.log('Connection established:', message.client_id);
            break;
    }
}

function updateConnectionStatus(connected) {
    const statusElement = document.getElementById('connectionStatus');
    if (statusElement) {
        const dot = statusElement.querySelector('.status-dot');
        const text = statusElement.querySelector('span:last-child');
        
        if (connected) {
            dot.className = 'status-dot connected';
            text.textContent = 'Connected';
        } else {
            dot.className = 'status-dot disconnected';
            text.textContent = 'Disconnected';
        }
    }
}

// Real-time Monitoring Functions
function initializeMonitoring() {
    if (!websocket) {
        initializeWebSocket();
    }
    
    // Initialize event listeners for monitoring page
    document.getElementById('startMonitoringBtn')?.addEventListener('click', startMonitoring);
    document.getElementById('stopMonitoringBtn')?.addEventListener('click', stopMonitoring);
    document.getElementById('clearAlertsBtn')?.addEventListener('click', clearAlerts);
    document.getElementById('thresholdsForm')?.addEventListener('submit', updateThresholds);
}

async function startMonitoring() {
    const result = await apiCall('/monitoring/start', { method: 'POST' });
    
    if (result && result.status === 'success') {
        isMonitoring = true;
        updateMonitoringStatus();
        showToast('Real-time monitoring started', 'success');
        
        // Send WebSocket message to start monitoring
        if (websocket && websocket.readyState === WebSocket.OPEN) {
            websocket.send(JSON.stringify({ type: 'start_monitoring' }));
        }
    }
}

async function stopMonitoring() {
    const result = await apiCall('/monitoring/stop', { method: 'POST' });
    
    if (result && result.status === 'success') {
        isMonitoring = false;
        updateMonitoringStatus();
        showToast('Real-time monitoring stopped', 'info');
        
        // Send WebSocket message to stop monitoring
        if (websocket && websocket.readyState === WebSocket.OPEN) {
            websocket.send(JSON.stringify({ type: 'stop_monitoring' }));
        }
    }
}

function updateMonitoringStatus() {
    const startBtn = document.getElementById('startMonitoringBtn');
    const stopBtn = document.getElementById('stopMonitoringBtn');
    
    if (startBtn && stopBtn) {
        startBtn.disabled = isMonitoring;
        stopBtn.disabled = !isMonitoring;
    }
}

function addLiveAlert(alert) {
    const container = document.getElementById('liveAlerts');
    if (!container) return;
    
    const alertElement = document.createElement('div');
    alertElement.className = `alert-item ${alert.level}`;
    alertElement.innerHTML = `
        <div class="alert-header">
            <span class="alert-title">${alert.title}</span>
            <span class="alert-time">${new Date().toLocaleTimeString()}</span>
        </div>
        <div class="alert-message">${alert.message}</div>
        <div class="alert-action">${alert.action}</div>
    `;
    
    container.insertBefore(alertElement, container.firstChild);
    
    // Limit to 10 alerts
    while (container.children.length > 10) {
        container.removeChild(container.lastChild);
    }
}

function clearAlerts() {
    const container = document.getElementById('liveAlerts');
    if (container) {
        container.innerHTML = '';
    }
}

function updateLiveStats(stats) {
    const container = document.getElementById('liveStats');
    if (!container) return;
    
    container.innerHTML = `
        <div class="live-stat-item">
            <div class="live-stat-value">${stats.total_patches}</div>
            <div class="live-stat-label">Total Patches</div>
        </div>
        <div class="live-stat-item">
            <div class="live-stat-value">${stats.critical_patches}</div>
            <div class="live-stat-label">Critical</div>
        </div>
        <div class="live-stat-item">
            <div class="live-stat-value">${stats.pending_patches}</div>
            <div class="live-stat-label">Pending</div>
        </div>
        <div class="live-stat-item">
            <div class="live-stat-value">${stats.overdue_patches}</div>
            <div class="live-stat-label">Overdue</div>
        </div>
        <div class="live-stat-item">
            <div class="live-stat-value">${stats.systems_affected}</div>
            <div class="live-stat-label">Systems</div>
        </div>
        <div class="live-stat-item">
            <div class="live-stat-value">${stats.avg_risk_score.toFixed(1)}</div>
            <div class="live-stat-label">Avg Risk</div>
        </div>
    `;
}

// History Functions
async function loadHistoryData() {
    const result = await apiCall('/patches/pending');
    
    if (result && result.status === 'success') {
        updateHistoryTable(result.patches);
        updateHistoryFilters(result.patches);
    }
}

function updateHistoryTable(patches) {
    const tbody = document.getElementById('historyTableBody');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    if (patches.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7" style="text-align: center; padding: 2rem; color: #6b7280;">No history found</td></tr>';
        return;
    }
    
    patches.forEach(patch => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${patch.system_id}</td>
            <td>${patch.patch_id}</td>
            <td>${patch.cve_id}</td>
            <td><span class="risk-badge ${getRiskClass(patch.risk_score)}">${patch.risk_score.toFixed(1)}</span></td>
            <td>${formatDateTime(patch.scheduled_time)}</td>
            <td><span class="status-badge status-${patch.status}">${patch.status}</span></td>
            <td>${formatDateTime(patch.created_at)}</td>
        `;
        tbody.appendChild(row);
    });
}

function updateHistoryFilters(patches) {
    const systemFilter = document.getElementById('historySystemFilter');
    if (!systemFilter) return;
    
    const systems = [...new Set(patches.map(p => p.system_id))];
    
    // Clear existing options except "All Systems"
    systemFilter.innerHTML = '<option value="all">All Systems</option>';
    
    systems.forEach(system => {
        const option = document.createElement('option');
        option.value = system;
        option.textContent = system;
        systemFilter.appendChild(option);
    });
}

// Filter Functions
function filterPatches() {
    const statusFilter = document.getElementById('filterStatus').value;
    let filteredPatches = patchesData;
    
    if (statusFilter !== 'all') {
        filteredPatches = patchesData.filter(p => p.status === statusFilter);
    }
    
    updatePatchesTable(filteredPatches);
}

function filterHistory() {
    // This would filter the history table based on selected filters
    // Implementation depends on having access to full history data
    loadHistoryData();
}

// Tab Functions
function switchTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    
    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.toggle('active', content.id === `${tabName}-tab`);
    });
}

// File Upload Functions
function handleDragOver(e) {
    e.preventDefault();
    e.currentTarget.style.borderColor = '#667eea';
    e.currentTarget.style.background = 'rgba(102, 126, 234, 0.05)';
}

function handleFileDrop(e) {
    e.preventDefault();
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        processFile(files[0]);
    }
    resetUploadArea(e.currentTarget);
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        processFile(files[0]);
    }
}

function resetUploadArea(area) {
    area.style.borderColor = '#d1d5db';
    area.style.background = '';
}

async function processFile(file) {
    if (!file.name.endsWith('.json') && !file.name.endsWith('.csv')) {
        showToast('Please upload a JSON or CSV file', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', file);
    
    showLoading();
    try {
        const response = await fetch('/vulnerabilities/upload-file', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.status === 'success') {
            showToast(`Successfully processed ${file.name}`, 'success');
            if (currentPage === 'dashboard') {
                loadDashboardData();
            }
        } else {
            showToast('Failed to process file', 'error');
        }
    } catch (error) {
        showToast('Error uploading file: ' + error.message, 'error');
    } finally {
        hideLoading();
    }
}

// UI Helper Functions
function showLoading() {
    if (loadingOverlay) {
        loadingOverlay.classList.remove('hidden');
    }
}

function hideLoading() {
    if (loadingOverlay) {
        loadingOverlay.classList.add('hidden');
    }
}

function showToast(message, type = 'info') {
    if (!toastContainer) return;
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icon = type === 'success' ? 'fa-check-circle' : 
                 type === 'error' ? 'fa-exclamation-circle' : 
                 'fa-info-circle';
    
    toast.innerHTML = `
        <i class="fas ${icon}"></i>
        <span>${message}</span>
    `;
    
    toastContainer.appendChild(toast);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        toast.remove();
    }, 5000);
    
    // Click to remove
    toast.addEventListener('click', () => {
        toast.remove();
    });
}