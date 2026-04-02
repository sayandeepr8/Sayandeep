/**
 * AI Supply Chain Dashboard - Interactive Frontend
 * Real-time monitoring, predictions, and route optimization
 */

// ── Global State ──
let map = null;
let shipmentMarkers = [];
let hubMarkers = [];
let routeLines = [];
let disruptionMarkers = [];
let charts = {};
let dashboardData = null;
let eventSource = null;

// ── Initialization ──
document.addEventListener('DOMContentLoaded', () => {
    initMap();
    initTabs();
    loadDashboard();
    initSSE();
    setInterval(loadDashboard, 8000);
});

// ── Tab Navigation ──
function initTabs() {
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const target = btn.dataset.tab;
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            btn.classList.add('active');
            document.getElementById(`tab-${target}`).classList.add('active');

            if (target === 'map' && map) {
                setTimeout(() => map.invalidateSize(), 100);
            }
        });
    });
}

// ── Map Initialization ──
function initMap() {
    map = L.map('main-map', {
        center: [25, 40],
        zoom: 2,
        minZoom: 2,
        maxZoom: 12,
        zoomControl: false,
        attributionControl: false,
    });

    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        subdomains: 'abcd',
        maxZoom: 19,
    }).addTo(map);

    L.control.zoom({ position: 'topright' }).addTo(map);
}

// ── Data Loading ──
async function loadDashboard() {
    try {
        const resp = await fetch('/api/dashboard');
        dashboardData = await resp.json();
        updateKPIs(dashboardData.kpis);
        updateMap(dashboardData);
        updateShipmentTable(dashboardData.shipments);
        updateAlerts(dashboardData.alerts);
        updateDisruptions(dashboardData.disruptions);
        updatePredictionCharts(dashboardData);
        updateBottlenecks(dashboardData.bottlenecks);
        updateRouteAnalytics(dashboardData.route_analytics);
        updateRiskSummary(dashboardData.risk_summary);
        updateHistoricalCharts(dashboardData.historical);
        updateTimestamp();
    } catch (err) {
        console.error('Dashboard load error:', err);
    }
}

// ── SSE Real-time Updates ──
function initSSE() {
    eventSource = new EventSource('/api/stream');
    eventSource.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            if (data.kpis) updateKPIs(data.kpis);
            if (data.alerts) updateAlerts(data.alerts);
            updateTimestamp();
        } catch (e) { /* ignore parse errors */ }
    };
    eventSource.onerror = () => {
        setTimeout(() => {
            eventSource.close();
            initSSE();
        }, 5000);
    };
}

// ── KPI Updates ──
function updateKPIs(kpis) {
    animateValue('kpi-total', kpis.total_shipments);
    animateValue('kpi-transit', kpis.in_transit);
    animateValue('kpi-delayed', kpis.delayed);
    animateValue('kpi-delivered', kpis.delivered);
    animateValue('kpi-ontime', kpis.on_time_rate, '%');
    animateValue('kpi-health', kpis.network_health, '%');

    const delayEl = document.getElementById('kpi-delay');
    if (delayEl) delayEl.textContent = kpis.avg_delay_hours + 'h';

    const valueEl = document.getElementById('kpi-risk-value');
    if (valueEl) valueEl.textContent = '$' + formatNumber(kpis.at_risk_value);

    // Update alert badge
    const badge = document.getElementById('disruption-badge');
    if (badge) badge.textContent = kpis.active_disruptions;

    // Update network health gauge
    updateHealthGauge(kpis.network_health);
}

function animateValue(id, target, suffix = '') {
    const el = document.getElementById(id);
    if (!el) return;
    const current = parseFloat(el.textContent) || 0;
    const diff = target - current;
    const duration = 500;
    const start = performance.now();

    function step(now) {
        const elapsed = now - start;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const value = current + diff * eased;
        el.textContent = (Number.isInteger(target) ? Math.round(value) : value.toFixed(1)) + suffix;
        if (progress < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
}

function formatNumber(n) {
    if (n >= 1e6) return (n / 1e6).toFixed(1) + 'M';
    if (n >= 1e3) return (n / 1e3).toFixed(1) + 'K';
    return n.toFixed(0);
}

// ── Map Updates ──
function updateMap(data) {
    // Clear existing markers
    shipmentMarkers.forEach(m => map.removeLayer(m));
    hubMarkers.forEach(m => map.removeLayer(m));
    routeLines.forEach(l => map.removeLayer(l));
    disruptionMarkers.forEach(m => map.removeLayer(m));
    shipmentMarkers = [];
    hubMarkers = [];
    routeLines = [];
    disruptionMarkers = [];

    // Draw route lines
    data.route_analytics.forEach(route => {
        const riskColors = { low: '#10b981', medium: '#f59e0b', high: '#f97316', critical: '#ef4444' };
        const color = riskColors[route.risk_level] || '#3b82f6';
        const line = L.polyline(
            [[route.origin_lat, route.origin_lng], [route.dest_lat, route.dest_lng]],
            { color, weight: 2, opacity: 0.4, dashArray: '8 4' }
        ).addTo(map);
        line.bindPopup(`
            <div class="popup-title">📦 ${route.from} → ${route.to}</div>
            <div class="popup-row"><span class="popup-label">Mode</span><span class="popup-value">${route.mode.toUpperCase()}</span></div>
            <div class="popup-row"><span class="popup-label">Risk</span><span class="popup-value" style="color:${color}">${route.risk_level.toUpperCase()} (${route.risk_score})</span></div>
            <div class="popup-row"><span class="popup-label">Shipments</span><span class="popup-value">${route.active_shipments}</span></div>
            <div class="popup-row"><span class="popup-label">Distance</span><span class="popup-value">${route.distance_km.toLocaleString()} km</span></div>
        `);
        routeLines.push(line);
    });

    // Draw hub markers
    data.hub_data.forEach(hub => {
        const congColor = hub.congestion_level > 70 ? '#ef4444' : hub.congestion_level > 40 ? '#f59e0b' : '#10b981';
        const icon = L.divIcon({
            className: 'custom-hub-marker',
            html: `<div style="width:18px;height:18px;border-radius:50%;background:${congColor};border:3px solid rgba(255,255,255,0.8);box-shadow:0 0 12px ${congColor}80;"></div>`,
            iconSize: [18, 18],
            iconAnchor: [9, 9],
        });
        const marker = L.marker([hub.lat, hub.lng], { icon }).addTo(map);
        marker.bindPopup(`
            <div class="popup-title">🏢 ${hub.name}</div>
            <div class="popup-row"><span class="popup-label">Type</span><span class="popup-value">${hub.type.toUpperCase()}</span></div>
            <div class="popup-row"><span class="popup-label">Region</span><span class="popup-value">${hub.region}</span></div>
            <div class="popup-row"><span class="popup-label">Congestion</span><span class="popup-value" style="color:${congColor}">${hub.congestion_level}%</span></div>
            <div class="popup-row"><span class="popup-label">Shipments</span><span class="popup-value">${hub.active_shipments}</span></div>
            <div class="popup-row"><span class="popup-label">Throughput</span><span class="popup-value">${hub.throughput}/day</span></div>
        `);
        hubMarkers.push(marker);
    });

    // Draw shipment markers
    data.shipments.forEach(ship => {
        if (ship.status === 'delivered') return;
        const statusColors = { in_transit: '#3b82f6', delayed: '#ef4444', at_hub: '#f59e0b' };
        const color = statusColors[ship.status] || '#64748b';
        const modeIcons = { sea: '🚢', rail: '🚂', road: '🚛', air: '✈️' };
        const icon = L.divIcon({
            className: 'custom-shipment-marker',
            html: `<div style="width:12px;height:12px;border-radius:50%;background:${color};border:2px solid white;box-shadow:0 0 8px ${color}80;"></div>`,
            iconSize: [12, 12],
            iconAnchor: [6, 6],
        });
        const marker = L.marker([ship.current_lat, ship.current_lng], { icon }).addTo(map);
        marker.bindPopup(`
            <div class="popup-title">${modeIcons[ship.mode] || '📦'} ${ship.id}</div>
            <div class="popup-row"><span class="popup-label">Route</span><span class="popup-value">${ship.origin} → ${ship.destination}</span></div>
            <div class="popup-row"><span class="popup-label">Status</span><span class="popup-value" style="color:${color}">${ship.status.replace('_', ' ').toUpperCase()}</span></div>
            <div class="popup-row"><span class="popup-label">Progress</span><span class="popup-value">${ship.progress}%</span></div>
            <div class="popup-row"><span class="popup-label">Cargo</span><span class="popup-value">${ship.cargo_type}</span></div>
            <div class="popup-row"><span class="popup-label">ETA</span><span class="popup-value">${ship.eta_days} days</span></div>
        `);
        marker.on('click', () => showShipmentDetail(ship.id));
        shipmentMarkers.push(marker);
    });

    // Draw disruption areas
    data.disruptions.forEach(d => {
        const impactColors = { low: '#f59e0b', medium: '#f97316', high: '#ef4444', critical: '#dc2626' };
        const color = impactColors[d.impact] || '#ef4444';
        const circle = L.circle([d.lat, d.lng], {
            radius: d.radius_km * 1000,
            color: color,
            fillColor: color,
            fillOpacity: 0.08,
            weight: 1,
            dashArray: '4 4',
        }).addTo(map);
        circle.bindPopup(`
            <div class="popup-title">⚠️ ${d.description}</div>
            <div class="popup-row"><span class="popup-label">Type</span><span class="popup-value">${d.type.toUpperCase()}</span></div>
            <div class="popup-row"><span class="popup-label">Impact</span><span class="popup-value" style="color:${color}">${d.impact.toUpperCase()}</span></div>
            <div class="popup-row"><span class="popup-label">Hub</span><span class="popup-value">${d.affected_hub}</span></div>
            <div class="popup-row"><span class="popup-label">Duration</span><span class="popup-value">${d.estimated_duration_hours}h</span></div>
            <div class="popup-row"><span class="popup-label">Probability</span><span class="popup-value">${(d.probability * 100).toFixed(0)}%</span></div>
        `);
        disruptionMarkers.push(circle);
    });
}

// ── Shipment Table ──
function updateShipmentTable(shipments) {
    const tbody = document.getElementById('shipment-tbody');
    if (!tbody) return;

    tbody.innerHTML = shipments.map(ship => {
        const statusClass = ship.status === 'delayed' ? 'badge-danger' :
            ship.status === 'delivered' ? 'badge-success' :
                ship.status === 'at_hub' ? 'badge-warning' : 'badge-info';
        const modeIcons = { sea: '🚢', rail: '🚂', road: '🚛', air: '✈️' };
        const riskLevel = ship.risk_score > 75 ? 'critical' : ship.risk_score > 50 ? 'high' :
            ship.risk_score > 25 ? 'medium' : 'low';

        return `<tr class="${ship.status === 'delayed' ? 'delayed' : ''}" onclick="showShipmentDetail('${ship.id}')" style="cursor:pointer">
            <td><strong>${ship.id}</strong></td>
            <td>${modeIcons[ship.mode] || '📦'} ${ship.origin} → ${ship.destination}</td>
            <td>${ship.cargo_type}</td>
            <td>${ship.carrier}</td>
            <td><span class="badge ${statusClass}">${ship.status.replace('_', ' ')}</span></td>
            <td>
                <div style="display:flex;align-items:center;gap:8px;">
                    <div class="progress-bar" style="width:80px;">
                        <div class="progress-fill" style="width:${ship.progress}%"></div>
                    </div>
                    <span style="font-size:12px;font-family:'JetBrains Mono',monospace;">${parseFloat(ship.progress).toFixed(1)}%</span>
                </div>
            </td>
            <td>
                <div class="risk-meter">
                    <div class="risk-bar">
                        <div class="risk-bar-fill ${riskLevel}" style="width:${ship.risk_score}%"></div>
                    </div>
                    <span class="risk-label">${ship.risk_score?.toFixed(0) || 0}</span>
                </div>
            </td>
            <td style="font-family:'JetBrains Mono',monospace;font-size:12px;">${ship.eta_days}d</td>
            <td>${ship.delay_hours > 0 ? `<span style="color:var(--accent-red)">${ship.delay_hours}h</span>` : '<span style="color:var(--accent-green)">—</span>'}</td>
        </tr>`;
    }).join('');
}

// ── Alerts ──
function updateAlerts(alerts) {
    const container = document.getElementById('alerts-list');
    if (!container) return;

    if (!alerts || alerts.length === 0) {
        container.innerHTML = `<div class="empty-state"><span class="empty-icon">✅</span><p class="empty-text">No active alerts</p></div>`;
        return;
    }

    container.innerHTML = alerts.slice().reverse().map(alert => {
        const icons = { warning: '⚠️', critical: '🚨', info: 'ℹ️' };
        const time = new Date(alert.timestamp).toLocaleTimeString();
        return `<div class="alert-item ${alert.severity}">
            <span class="alert-icon">${icons[alert.severity] || 'ℹ️'}</span>
            <div class="alert-content">
                <div class="alert-message">${alert.message}</div>
                <div class="alert-time">${time} · ${alert.type.toUpperCase()}</div>
            </div>
        </div>`;
    }).join('');
}

// ── Disruptions ──
function updateDisruptions(disruptions) {
    const container = document.getElementById('disruption-grid');
    if (!container) return;

    container.innerHTML = disruptions.map(d => {
        const impactClass = d.impact === 'critical' ? 'badge-critical' :
            d.impact === 'high' ? 'badge-danger' :
                d.impact === 'medium' ? 'badge-warning' : 'badge-info';
        const typeIcons = { weather: '🌧️', traffic: '🚦', operational: '⚙️', geopolitical: '🌐' };

        return `<div class="disruption-card">
            <div class="header">
                <span class="title">${typeIcons[d.type] || '⚠️'} ${d.description}</span>
                <span class="badge ${impactClass}">${d.impact}</span>
            </div>
            <div class="meta">
                <span>📍 ${d.affected_hub} · Route ${d.affected_route}</span>
                <span>⏱️ Duration: ${d.estimated_duration_hours}h · Prob: ${(d.probability * 100).toFixed(0)}%</span>
                <span>📡 Radius: ${d.radius_km} km</span>
            </div>
        </div>`;
    }).join('');
}

// ── Charts ──
function updatePredictionCharts(data) {
    const ctx = document.getElementById('prediction-chart');
    if (!ctx) return;

    const predictions = data.predictions;

    if (charts.prediction) charts.prediction.destroy();

    charts.prediction = new Chart(ctx, {
        type: 'line',
        data: {
            labels: predictions.map(p => p.hour),
            datasets: [
                {
                    label: 'Overall Risk',
                    data: predictions.map(p => p.overall_risk),
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    fill: true,
                    tension: 0.4,
                    borderWidth: 2,
                    pointRadius: 0,
                    pointHoverRadius: 6,
                },
                {
                    label: 'Weather Risk',
                    data: predictions.map(p => p.weather_risk),
                    borderColor: '#06b6d4',
                    backgroundColor: 'transparent',
                    tension: 0.4,
                    borderWidth: 1.5,
                    borderDash: [4, 4],
                    pointRadius: 0,
                },
                {
                    label: 'Traffic Risk',
                    data: predictions.map(p => p.traffic_risk),
                    borderColor: '#f59e0b',
                    backgroundColor: 'transparent',
                    tension: 0.4,
                    borderWidth: 1.5,
                    borderDash: [4, 4],
                    pointRadius: 0,
                },
                {
                    label: 'Operational Risk',
                    data: predictions.map(p => p.operational_risk),
                    borderColor: '#8b5cf6',
                    backgroundColor: 'transparent',
                    tension: 0.4,
                    borderWidth: 1.5,
                    borderDash: [4, 4],
                    pointRadius: 0,
                },
            ],
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            plugins: {
                legend: {
                    labels: { color: '#94a3b8', font: { family: 'Inter', size: 11 }, boxWidth: 12, padding: 16 },
                },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: '#334155',
                    borderWidth: 1,
                    padding: 12,
                    bodyFont: { family: 'Inter' },
                    titleFont: { family: 'Inter', weight: 600 },
                },
            },
            scales: {
                x: {
                    grid: { color: 'rgba(71, 85, 105, 0.15)' },
                    ticks: { color: '#64748b', font: { family: 'JetBrains Mono', size: 10 }, maxTicksLimit: 12 },
                },
                y: {
                    grid: { color: 'rgba(71, 85, 105, 0.15)' },
                    ticks: { color: '#64748b', font: { family: 'JetBrains Mono', size: 10 } },
                    min: 0,
                    max: 100,
                },
            },
        },
    });
}

function updateHistoricalCharts(historical) {
    // On-time rate chart
    const ontimeCtx = document.getElementById('ontime-chart');
    if (ontimeCtx) {
        if (charts.ontime) charts.ontime.destroy();
        charts.ontime = new Chart(ontimeCtx, {
            type: 'bar',
            data: {
                labels: historical.map(h => h.date),
                datasets: [{
                    label: 'On-Time Rate %',
                    data: historical.map(h => h.on_time_rate),
                    backgroundColor: historical.map(h =>
                        h.on_time_rate > 90 ? 'rgba(16, 185, 129, 0.6)' :
                            h.on_time_rate > 80 ? 'rgba(245, 158, 11, 0.6)' : 'rgba(239, 68, 68, 0.6)'
                    ),
                    borderColor: historical.map(h =>
                        h.on_time_rate > 90 ? '#10b981' : h.on_time_rate > 80 ? '#f59e0b' : '#ef4444'
                    ),
                    borderWidth: 1,
                    borderRadius: 4,
                }],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        backgroundColor: '#1e293b',
                        titleColor: '#f1f5f9',
                        bodyColor: '#94a3b8',
                        borderColor: '#334155',
                        borderWidth: 1,
                    },
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: '#64748b', font: { family: 'JetBrains Mono', size: 9 }, maxTicksLimit: 15 },
                    },
                    y: {
                        grid: { color: 'rgba(71, 85, 105, 0.15)' },
                        ticks: { color: '#64748b', font: { family: 'JetBrains Mono', size: 10 } },
                        min: 70,
                        max: 100,
                    },
                },
            },
        });
    }

    // Disruptions trend
    const disruptCtx = document.getElementById('disruption-chart');
    if (disruptCtx) {
        if (charts.disruption) charts.disruption.destroy();
        charts.disruption = new Chart(disruptCtx, {
            type: 'line',
            data: {
                labels: historical.map(h => h.date),
                datasets: [
                    {
                        label: 'Disruptions',
                        data: historical.map(h => h.disruptions),
                        borderColor: '#ef4444',
                        backgroundColor: 'rgba(239, 68, 68, 0.1)',
                        fill: true,
                        tension: 0.4,
                        borderWidth: 2,
                        pointRadius: 0,
                    },
                    {
                        label: 'Avg Delay (hrs)',
                        data: historical.map(h => h.avg_delay),
                        borderColor: '#f59e0b',
                        backgroundColor: 'transparent',
                        tension: 0.4,
                        borderWidth: 2,
                        pointRadius: 0,
                        yAxisID: 'y1',
                    },
                ],
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: 'index', intersect: false },
                plugins: {
                    legend: {
                        labels: { color: '#94a3b8', font: { family: 'Inter', size: 11 }, boxWidth: 12 },
                    },
                    tooltip: {
                        backgroundColor: '#1e293b',
                        titleColor: '#f1f5f9',
                        bodyColor: '#94a3b8',
                        borderColor: '#334155',
                        borderWidth: 1,
                    },
                },
                scales: {
                    x: {
                        grid: { display: false },
                        ticks: { color: '#64748b', font: { family: 'JetBrains Mono', size: 9 }, maxTicksLimit: 15 },
                    },
                    y: {
                        grid: { color: 'rgba(71, 85, 105, 0.15)' },
                        ticks: { color: '#64748b', font: { family: 'JetBrains Mono', size: 10 } },
                        position: 'left',
                    },
                    y1: {
                        grid: { display: false },
                        ticks: { color: '#f59e0b', font: { family: 'JetBrains Mono', size: 10 } },
                        position: 'right',
                    },
                },
            },
        });
    }
}

function updateRouteAnalytics(routes) {
    const ctx = document.getElementById('route-risk-chart');
    if (!ctx) return;

    const sorted = [...routes].sort((a, b) => b.risk_score - a.risk_score).slice(0, 10);

    if (charts.routeRisk) charts.routeRisk.destroy();

    charts.routeRisk = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: sorted.map(r => `${r.from} → ${r.to}`),
            datasets: [{
                label: 'Risk Score',
                data: sorted.map(r => r.risk_score),
                backgroundColor: sorted.map(r => {
                    if (r.risk_score > 75) return 'rgba(239, 68, 68, 0.7)';
                    if (r.risk_score > 50) return 'rgba(249, 115, 22, 0.7)';
                    if (r.risk_score > 25) return 'rgba(245, 158, 11, 0.7)';
                    return 'rgba(16, 185, 129, 0.7)';
                }),
                borderColor: sorted.map(r => {
                    if (r.risk_score > 75) return '#ef4444';
                    if (r.risk_score > 50) return '#f97316';
                    if (r.risk_score > 25) return '#f59e0b';
                    return '#10b981';
                }),
                borderWidth: 1,
                borderRadius: 4,
            }],
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b', titleColor: '#f1f5f9', bodyColor: '#94a3b8',
                    borderColor: '#334155', borderWidth: 1,
                },
            },
            scales: {
                x: {
                    grid: { color: 'rgba(71, 85, 105, 0.15)' },
                    ticks: { color: '#64748b', font: { family: 'JetBrains Mono', size: 10 } },
                    max: 100,
                },
                y: {
                    grid: { display: false },
                    ticks: { color: '#94a3b8', font: { family: 'Inter', size: 11 } },
                },
            },
        },
    });
}

// ── Network Health Gauge ──
function updateHealthGauge(health) {
    const gaugeEl = document.getElementById('gauge-fill');
    const valueEl = document.getElementById('gauge-number');
    if (!gaugeEl || !valueEl) return;

    const circumference = 2 * Math.PI * 65;
    const offset = circumference - (health / 100) * circumference;
    gaugeEl.style.strokeDasharray = circumference;
    gaugeEl.style.strokeDashoffset = offset;

    const color = health > 75 ? '#10b981' : health > 50 ? '#f59e0b' : health > 25 ? '#f97316' : '#ef4444';
    gaugeEl.style.stroke = color;
    valueEl.style.color = color;
    valueEl.textContent = health.toFixed(0);
}

// ── Risk Summary ──
function updateRiskSummary(summary) {
    if (!summary || !summary.risk_distribution) return;

    const dist = summary.risk_distribution;
    const el = id => document.getElementById(id);

    if (el('risk-low')) el('risk-low').textContent = dist.low || 0;
    if (el('risk-medium')) el('risk-medium').textContent = dist.medium || 0;
    if (el('risk-high')) el('risk-high').textContent = dist.high || 0;
    if (el('risk-critical')) el('risk-critical').textContent = dist.critical || 0;

    if (el('overall-risk')) el('overall-risk').textContent = summary.overall_risk?.toFixed(1) || '0';
    if (el('max-risk')) el('max-risk').textContent = summary.max_risk?.toFixed(1) || '0';
}

// ── Bottlenecks ──
function updateBottlenecks(bottlenecks) {
    const container = document.getElementById('bottleneck-list');
    if (!container) return;

    if (!bottlenecks || bottlenecks.length === 0) {
        container.innerHTML = '<div class="empty-state"><span class="empty-icon">✅</span><p class="empty-text">No bottlenecks detected</p></div>';
        return;
    }

    container.innerHTML = bottlenecks.slice(0, 8).map((b, i) => {
        const severityClass = b.severity === 'critical' ? 'critical' : b.severity === 'high' ? 'high' : 'moderate';
        const scoreColor = b.score > 75 ? '#ef4444' : b.score > 50 ? '#f97316' : '#f59e0b';

        return `<div class="bottleneck-item">
            <div class="bottleneck-rank ${severityClass}">${i + 1}</div>
            <div class="bottleneck-info">
                <div class="bottleneck-location">${b.location}</div>
                <div class="bottleneck-cause">${b.cause} · ${b.affected_shipments} shipments affected</div>
            </div>
            <div class="bottleneck-stats">
                <div class="bottleneck-score" style="color:${scoreColor}">${b.score.toFixed(0)}</div>
                <div style="font-size:10px;color:var(--text-muted)">ETA: ${b.estimated_resolution}</div>
            </div>
        </div>`;
    }).join('');
}

// ── Shipment Detail Modal ──
async function showShipmentDetail(shipmentId) {
    try {
        const resp = await fetch(`/api/shipment/${shipmentId}`);
        const data = await resp.json();

        const modal = document.getElementById('shipment-modal');
        const body = document.getElementById('modal-body');

        const ship = data.shipment;
        const pred = data.prediction;
        const risk = data.risk_assessment;
        const opt = data.optimization;

        const modeIcons = { sea: '🚢', rail: '🚂', road: '🚛', air: '✈️' };
        const statusClass = ship.status === 'delayed' ? 'badge-danger' :
            ship.status === 'delivered' ? 'badge-success' : ship.status === 'at_hub' ? 'badge-warning' : 'badge-info';

        let altHTML = '';
        if (opt && opt.alternatives) {
            altHTML = `<h3 style="font-size:15px;font-weight:700;margin:20px 0 12px;">🔀 Alternative Routes</h3>`;
            altHTML += opt.alternatives.map((alt, i) => `
                <div class="route-card ${i === 0 ? 'recommended' : ''}" style="margin-bottom:10px;">
                    ${i === 0 ? '<span class="recommended-badge">Recommended</span>' : ''}
                    <div class="route-card-header">
                        <span class="route-name">${alt.optimization || 'Route ' + (i + 1)}</span>
                        <span class="badge ${alt.risk_score > 50 ? 'badge-danger' : alt.risk_score > 25 ? 'badge-warning' : 'badge-success'}">Risk: ${alt.risk_score}</span>
                    </div>
                    <div class="route-path">${alt.path.map(p => `<span class="route-node">${p}</span>`).join('<span class="route-arrow">→</span>')}</div>
                    <div class="route-metrics">
                        <div class="route-metric">
                            <div class="route-metric-value" style="color:var(--accent-blue)">${alt.total_days}d</div>
                            <div class="route-metric-label">Transit Time</div>
                        </div>
                        <div class="route-metric">
                            <div class="route-metric-value" style="color:var(--accent-green)">$${alt.total_cost_per_ton}</div>
                            <div class="route-metric-label">Cost/Ton</div>
                        </div>
                        <div class="route-metric">
                            <div class="route-metric-value" style="color:var(--accent-cyan)">${alt.total_distance_km.toLocaleString()}</div>
                            <div class="route-metric-label">Distance (km)</div>
                        </div>
                        <div class="route-metric">
                            <div class="route-metric-value" style="color:var(--accent-purple)">${alt.hops}</div>
                            <div class="route-metric-label">Hops</div>
                        </div>
                    </div>
                </div>
            `).join('');
        }

        // Risk factor bars
        let factorHTML = '';
        if (risk && risk.components) {
            factorHTML = '<div class="factor-bar-container">';
            for (const [factor, value] of Object.entries(risk.components)) {
                const color = value > 60 ? '#ef4444' : value > 40 ? '#f59e0b' : '#10b981';
                factorHTML += `<div class="factor-row">
                    <span class="factor-name">${factor.charAt(0).toUpperCase() + factor.slice(1)}</span>
                    <div class="factor-bar"><div class="factor-fill" style="width:${value}%;background:${color}"></div></div>
                    <span class="factor-value" style="color:${color}">${value}</span>
                </div>`;
            }
            factorHTML += '</div>';
        }

        body.innerHTML = `
            <div class="detail-grid">
                <div class="detail-item">
                    <div class="detail-label">Shipment ID</div>
                    <div class="detail-value">${ship.id}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Status</div>
                    <div class="detail-value"><span class="badge ${statusClass}">${ship.status.replace('_', ' ')}</span></div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Route</div>
                    <div class="detail-value">${modeIcons[ship.mode]} ${ship.origin} → ${ship.destination}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Cargo</div>
                    <div class="detail-value">${ship.cargo_type}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Carrier</div>
                    <div class="detail-value">${ship.carrier}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Weight</div>
                    <div class="detail-value">${ship.weight_tons} tons</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Value</div>
                    <div class="detail-value">$${ship.value_usd.toLocaleString()}</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Progress</div>
                    <div class="detail-value">${ship.progress}%
                        <div class="progress-bar" style="margin-top:6px"><div class="progress-fill" style="width:${ship.progress}%"></div></div>
                    </div>
                </div>
            </div>

            <h3 style="font-size:15px;font-weight:700;margin-bottom:12px;">🤖 AI Risk Prediction</h3>
            <div class="detail-grid">
                <div class="detail-item">
                    <div class="detail-label">Risk Score</div>
                    <div class="detail-value" style="color:${risk?.risk_color || '#f59e0b'}">${pred?.risk_score?.toFixed(1) || 'N/A'} / 100</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Risk Level</div>
                    <div class="detail-value"><span class="badge ${pred?.risk_level === 'critical' ? 'badge-critical' : pred?.risk_level === 'high' ? 'badge-danger' : pred?.risk_level === 'medium' ? 'badge-warning' : 'badge-success'}">${pred?.risk_level || 'N/A'}</span></div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Confidence</div>
                    <div class="detail-value">${((pred?.confidence || 0) * 100).toFixed(0)}%</div>
                </div>
                <div class="detail-item">
                    <div class="detail-label">Recommended Action</div>
                    <div class="detail-value" style="font-size:13px;">${pred?.recommended_action || 'Monitor'}</div>
                </div>
            </div>

            <h3 style="font-size:15px;font-weight:700;margin:20px 0 8px;">📊 Risk Factor Breakdown</h3>
            ${factorHTML}

            ${altHTML}
        `;

        document.getElementById('modal-title').textContent = `Shipment ${ship.id} Details`;
        modal.classList.add('active');
    } catch (err) {
        console.error('Failed to load shipment details:', err);
    }
}

function closeModal() {
    document.getElementById('shipment-modal').classList.remove('active');
}

// ── Route Optimizer ──
async function optimizeRoute() {
    const origin = document.getElementById('opt-origin').value;
    const dest = document.getElementById('opt-destination').value;

    if (!origin || !dest) {
        alert('Please select both origin and destination');
        return;
    }

    if (origin === dest) {
        alert('Origin and destination must be different');
        return;
    }

    const container = document.getElementById('route-results');
    container.innerHTML = '<div class="loading"><div class="loading-spinner"></div><span class="loading-text">Optimizing routes...</span></div>';

    try {
        const resp = await fetch('/api/optimize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ origin, destination: dest }),
        });
        const data = await resp.json();

        if (!data.alternatives || data.alternatives.length === 0) {
            container.innerHTML = '<div class="empty-state"><span class="empty-icon">🚫</span><p class="empty-text">No routes found between these hubs</p></div>';
            return;
        }

        container.innerHTML = `<div class="route-alternatives">${data.alternatives.map((alt, i) => `
            <div class="route-card ${i === 0 ? 'recommended' : ''}">
                ${i === 0 ? '<span class="recommended-badge">⭐ AI Recommended</span>' : ''}
                <div class="route-card-header">
                    <span class="route-name">${alt.optimization || 'Alternative ' + (i + 1)}</span>
                    <span class="badge ${alt.risk_score > 50 ? 'badge-danger' : alt.risk_score > 25 ? 'badge-warning' : 'badge-success'}">
                        Risk: ${alt.risk_score}
                    </span>
                </div>
                <div class="route-path">
                    ${alt.path.map(p => `<span class="route-node">${p}</span>`).join('<span class="route-arrow">→</span>')}
                </div>
                <div class="route-metrics">
                    <div class="route-metric">
                        <div class="route-metric-value" style="color:var(--accent-blue)">${alt.total_days}d</div>
                        <div class="route-metric-label">Transit</div>
                    </div>
                    <div class="route-metric">
                        <div class="route-metric-value" style="color:var(--accent-green)">$${alt.total_cost_per_ton}</div>
                        <div class="route-metric-label">Cost/Ton</div>
                    </div>
                    <div class="route-metric">
                        <div class="route-metric-value" style="color:var(--accent-cyan)">${alt.total_distance_km?.toLocaleString() || '—'}</div>
                        <div class="route-metric-label">Distance (km)</div>
                    </div>
                    <div class="route-metric">
                        <div class="route-metric-value" style="color:var(--accent-purple)">${alt.hops}</div>
                        <div class="route-metric-label">Hops</div>
                    </div>
                </div>
                <div style="margin-top:12px;display:flex;gap:8px;flex-wrap:wrap;">
                    ${alt.modes.map(m => {
            const icons = { sea: '🚢 Sea', rail: '🚂 Rail', road: '🚛 Road', air: '✈️ Air' };
            return `<span class="badge badge-purple">${icons[m] || m}</span>`;
        }).join('')}
                </div>
            </div>
        `).join('')}</div>`;
    } catch (err) {
        container.innerHTML = '<div class="empty-state"><span class="empty-icon">❌</span><p class="empty-text">Failed to optimize route. Please try again.</p></div>';
    }
}

// ── Timestamp ──
function updateTimestamp() {
    const el = document.getElementById('last-update');
    if (el) el.textContent = new Date().toLocaleTimeString();
}

// ── Keyboard Shortcuts ──
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeModal();
});
