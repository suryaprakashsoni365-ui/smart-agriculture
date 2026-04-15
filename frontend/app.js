/**
 * Smart Agriculture - Frontend JavaScript
 * Step 3: Dashboard with Chart.js
 * 
 * Features:
 * - Fetch latest sensor data from API
 * - Fetch historical data for chart
 * - Auto-refresh every 5 seconds
 * - Loading and error states
 * - Chart.js line chart
 * - Demo data for testing
 */

// =====================================================
// Configuration
// =====================================================

const API_BASE = window.location.origin + '/api';
const REFRESH_INTERVAL = 5000; // 5 seconds
let refreshTimer = null;
let sensorChart = null;

// =====================================================
// API Functions
// =====================================================

/**
 * Fetch data from API
 */
async function fetchAPI(endpoint) {
    try {
        const response = await fetch(API_BASE + endpoint);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        return { success: true, data };
        
    } catch (error) {
        console.error('API Error:', error);
        return { success: false, error: error.message };
    }
}

// =====================================================
// Data Fetching Functions
// =====================================================

/**
 * Fetch health status
 */
async function checkHealth() {
    const result = await fetchAPI('/api/health');
    
    const indicator = document.getElementById('connection-indicator');
    const text = document.getElementById('connection-text');
    
    if (result.success) {
        indicator.className = 'status-dot connected';
        text.textContent = 'Connected';
    } else {
        indicator.className = 'status-dot disconnected';
        text.textContent = 'Disconnected';
    }
    
    return result.success;
}

/**
 * Fetch latest sensor reading
 */
async function fetchLatestData() {
    const result = await fetchAPI('/api/latest');
    
    if (result.success && result.data) {
        updateSensorCards(result.data);
        updateLastTime(result.data.created_at);
    } else {
        // Use demo data if no API data
        console.log('Using demo data (no API response)');
        updateSensorCards(DEMO_DATA.latest);
        updateLastTime(new Date().toISOString());
    }
}

/**
 * Fetch historical data for chart
 */
async function fetchHistoryData() {
    // Get last 24 hours of data
    const result = await fetchAPI('/api/history?limit=100&hours=24');
    
    if (result.success && result.data && result.data.length > 0) {
        updateChart(result.data);
    } else {
        // Use demo data
        console.log('Using demo chart data');
        updateChart(DEMO_DATA.history);
    }
}

// =====================================================
// UI Update Functions
// =====================================================

/**
 * Update sensor card values and status badges
 */
function updateSensorCards(data) {
    // Soil Moisture
    const soilValue = document.getElementById('soil-value');
    const soilStatus = document.getElementById('soil-status');
    soilValue.textContent = data.soil_moisture !== null ? data.soil_moisture.toFixed(1) : '--';
    updateStatusBadge(soilStatus, data.soil_moisture, 'soil');
    
    // Temperature
    const tempValue = document.getElementById('temp-value');
    const tempStatus = document.getElementById('temp-status');
    tempValue.textContent = data.temperature !== null ? data.temperature.toFixed(1) : '--';
    updateStatusBadge(tempStatus, data.temperature, 'temp');
    
    // Humidity
    const humidityValue = document.getElementById('humidity-value');
    const humidityStatus = document.getElementById('humidity-status');
    humidityValue.textContent = data.humidity !== null ? data.humidity.toFixed(1) : '--';
    updateStatusBadge(humidityStatus, data.humidity, 'humidity');
}

/**
 * Update status badge based on value and sensor type
 */
function updateStatusBadge(element, value, type) {
    element.className = 'status-badge';
    
    if (value === null || value === undefined) {
        element.textContent = 'No Data';
        element.classList.add('loading');
        return;
    }
    
    let status = 'normal';
    
    if (type === 'soil') {
        if (value < 20) status = 'danger';
        else if (value < 30) status = 'warning';
    } else if (type === 'temp') {
        if (value > 35 || value < 5) status = 'danger';
        else if (value > 30 || value < 10) status = 'warning';
    } else if (type === 'humidity') {
        if (value < 20) status = 'danger';
        else if (value < 40) status = 'warning';
    }
    
    const statusTexts = {
        normal: 'Normal',
        warning: 'Warning',
        danger: 'Critical'
    };
    
    element.textContent = statusTexts[status];
    element.classList.add(status);
}

/**
 * Update last update time
 */
function updateLastTime(timestamp) {
    const element = document.getElementById('last-update-time');
    
    try {
        const date = new Date(timestamp);
        element.textContent = date.toLocaleTimeString();
    } catch {
        element.textContent = new Date().toLocaleTimeString();
    }
}

// =====================================================
// Chart Functions
// =====================================================

/**
 * Initialize the sensor chart
 */
function initChart() {
    const ctx = document.getElementById('sensorChart').getContext('2d');
    
    sensorChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Soil Moisture (%)',
                    data: [],
                    borderColor: '#3498db',
                    backgroundColor: 'rgba(52, 152, 219, 0.1)',
                    fill: true,
                    tension: 0.4,
                    yAxisID: 'y'
                },
                {
                    label: 'Temperature (°C)',
                    data: [],
                    borderColor: '#e74c3c',
                    backgroundColor: 'rgba(231, 76, 60, 0.1)',
                    fill: true,
                    tension: 0.4,
                    yAxisID: 'y1'
                },
                {
                    label: 'Humidity (%)',
                    data: [],
                    borderColor: '#1abc9c',
                    backgroundColor: 'rgba(26, 188, 156, 0.1)',
                    fill: true,
                    tension: 0.4,
                    yAxisID: 'y'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                legend: { position: 'top' }
            },
            scales: {
                x: { title: { display: true, text: 'Time' } },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: { display: true, text: 'Percentage (%)' },
                    min: 0, max: 100
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: { display: true, text: 'Temperature (°C)' },
                    grid: { drawOnChartArea: false }
                }
            }
        }
    });
    
    return sensorChart;
}

/**
 * Update chart with data
 */
function updateChart(data) {
    if (!sensorChart) {
        initChart();
    }
    
    const reversedData = [...data].reverse();
    
    sensorChart.data.labels = reversedData.map(item => {
        try {
            return new Date(item.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        } catch { return ''; }
    });
    
    sensorChart.data.datasets[0].data = reversedData.map(item => item.soil_moisture);
    sensorChart.data.datasets[1].data = reversedData.map(item => item.temperature);
    sensorChart.data.datasets[2].data = reversedData.map(item => item.humidity);
    
    sensorChart.update();
}

// =====================================================
// Error Handling
// =====================================================

function showError(message) {
    const banner = document.getElementById('error-banner');
    const errorMsg = document.getElementById('error-message');
    errorMsg.textContent = message;
    banner.style.display = 'flex';
}

function hideError() {
    document.getElementById('error-banner').style.display = 'none';
}

function hideLoading() {
    document.getElementById('loading-overlay').classList.add('hidden');
}

function showLoading() {
    document.getElementById('loading-overlay').classList.remove('hidden');
}

// =====================================================
// Main Functions
// =====================================================

async function fetchAllData() {
    showLoading();
    try {
        await checkHealth();
        await Promise.all([fetchLatestData(), fetchHistoryData()]);
        hideLoading();
    } catch (error) {
        console.error('Error fetching data:', error);
        showError('Failed to fetch sensor data');
        hideLoading();
    }
}

function startAutoRefresh() {
    if (refreshTimer) clearInterval(refreshTimer);
    refreshTimer = setInterval(fetchAllData, REFRESH_INTERVAL);
    console.log(`Auto-refresh: every ${REFRESH_INTERVAL/1000}s`);
}

function stopAutoRefresh() {
    if (refreshTimer) { clearInterval(refreshTimer); refreshTimer = null; }
}

// =====================================================
// Demo Data
// =====================================================

const DEMO_DATA = {
    latest: { soil_moisture: 45.5, temperature: 25.3, humidity: 62.0, created_at: new Date().toISOString() },
    history: Array.from({ length: 20 }, (_, i) => ({
        soil_moisture: 40 + Math.random() * 20,
        temperature: 20 + Math.random() * 15,
        humidity: 50 + Math.random() * 30,
        created_at: new Date(Date.now() - (20 - i) * 3600000).toISOString()
    }))
};

// =====================================================
// Testing Functions
// =====================================================

async function testAPI(endpoint) {
    const resultDiv = document.getElementById('api-result');
    resultDiv.innerHTML = '<pre>Loading...</pre>';
    const result = await fetchAPI(endpoint);
    resultDiv.innerHTML = `<pre>${result.success ? JSON.stringify(result.data, null, 2) : 'Error: ' + result.error}</pre>`;
}

async function sendTestData() {
    const resultDiv = document.getElementById('api-result');
    resultDiv.innerHTML = '<pre>Sending test data...</pre>';
    const testData = {
        soil_moisture: (30 + Math.random() * 40).toFixed(1),
        temperature: (20 + Math.random() * 15).toFixed(1),
        humidity: (40 + Math.random() * 40).toFixed(1)
    };
    try {
        const response = await fetch(API_BASE + '/api/sensor-data', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(testData)
        });
        const result = await response.json();
        resultDiv.innerHTML = `<pre>${result.success ? 'Success!\n' + JSON.stringify(result, null, 2) : 'Error: ' + result.error}</pre>`;
        if (result.success) fetchAllData();
    } catch (error) {
        resultDiv.innerHTML = `<pre style="color:#ff6b6b;">Error: ${error.message}</pre>`;
    }
}

// =====================================================
// Initialize
// =====================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('Smart Agriculture Dashboard - Step 3');
    initChart();
    fetchAllData();
    startAutoRefresh();
});

// Export to window
window.fetchAllData = fetchAllData;
window.testAPI = testAPI;
window.sendTestData = sendTestData;
window.hideError = hideError;

// =====================================================
// Notification Settings Functions (Step 6)
// =====================================================

async function loadNotifSettings() {
    try {
        const response = await fetch(API_BASE + '/api/notifications/settings');
        const result = await response.json();
        
        if (result.success && result.settings) {
            const s = result.settings;
            document.getElementById('telegram-enabled').checked = s.telegram_enabled;
            document.getElementById('telegram-chat-id').value = s.telegram_chat_id || '';
            document.getElementById('email-enabled').checked = s.email_enabled;
            document.getElementById('email-to').value = s.email_to || '';
            document.getElementById('sms-enabled').checked = s.sms_enabled;
            document.getElementById('sms-phone').value = s.sms_phone || '';
            
            showNotifStatus('Settings loaded successfully!', 'success');
        }
    } catch (e) {
        showNotifStatus('Failed to load settings: ' + e.message, 'error');
    }
}

async function updateNotifSettings() {
    const settings = {
        telegram_enabled: document.getElementById('telegram-enabled').checked,
        telegram_chat_id: document.getElementById('telegram-chat-id').value,
        email_enabled: document.getElementById('email-enabled').checked,
        email_to: document.getElementById('email-to').value,
        sms_enabled: document.getElementById('sms-enabled').checked,
        sms_phone: document.getElementById('sms-phone').value
    };
    
    try {
        const response = await fetch(API_BASE + '/api/notifications/settings', {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(settings)
        });
        const result = await response.json();
        
        if (result.success) {
            showNotifStatus('Settings saved successfully!', 'success');
        } else {
            showNotifStatus('Failed to save: ' + result.error, 'error');
        }
    } catch (e) {
        showNotifStatus('Error: ' + e.message, 'error');
    }
}

async function sendTestNotification() {
    showNotifStatus('Sending test notification...', 'success');
    
    try {
        const response = await fetch(API_BASE + '/api/notifications/test', { method: 'POST' });
        const result = await response.json();
        
        if (result.success) {
            let msg = 'Test sent! ';
            if (result.channels.telegram.success) msg += 'Telegram ✓ ';
            if (result.channels.email.success) msg += 'Email ✓ ';
            if (result.channels.sms.success) msg += 'SMS ✓ ';
            showNotifStatus(msg, 'success');
        } else {
            showNotifStatus('Failed: ' + result.error, 'error');
        }
    } catch (e) {
        showNotifStatus('Error: ' + e.message, 'error');
    }
}

function showNotifStatus(message, type) {
    const el = document.getElementById('notif-status');
    el.textContent = message;
    el.className = 'notif-status ' + type;
}

// Export notification functions
window.loadNotifSettings = loadNotifSettings;
window.updateNotifSettings = updateNotifSettings;
window.sendTestNotification = sendTestNotification;