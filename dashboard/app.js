// Global State
let dashboardData = null;
let forecastChart = null;
let seasonalChart = null;
let categoryChart = null;
let currentForecastTab = 'sales'; // 'sales' or 'profit'

// Currency Formatter Utility
const formatCurrency = (val) => {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        maximumFractionDigits: 0
    }).format(val);
};

// Initialize Dashboard
document.addEventListener('DOMContentLoaded', () => {
    loadDashboardData();
});

// Fetch data from local data.json
async function loadDashboardData() {
    try {
        console.log("Loading dashboard data...");
        const response = await fetch('data.json');
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        dashboardData = await response.json();
        console.log("Data loaded successfully:", dashboardData);
        
        // Initialize UI
        populateKPIs();
        renderForecastChart();
        renderSeasonalChart();
        
        // Initialize category explorer with first option
        const categorySelect = document.getElementById('select-category');
        if (categorySelect) {
            updateCategoryDetails(categorySelect.value);
        }
        
        populateLossInsights();
        runSimulation(0); // Initial simulator state
        
    } catch (error) {
        console.error("Error loading dashboard data:", error);
        // Show error message on UI
        document.getElementById('dashboard-subtitle').innerText = "ERROR loading data.json. Ensure data is exported and dashboard is served via local web server.";
        document.getElementById('dashboard-subtitle').style.color = '#ef4444';
    }
}

// Populate KPI Summary Counters
function populateKPIs() {
    const kpi = dashboardData.kpis;
    
    document.getElementById('val-sales-2020').innerText = formatCurrency(kpi.sales_2020);
    document.getElementById('val-sales-2021').innerText = formatCurrency(kpi.sales_2021_forecast);
    
    // Growth YoY badge
    const growthBadge = document.getElementById('subtext-sales-growth');
    const growth = kpi.sales_growth_pct;
    growthBadge.innerText = `${growth >= 0 ? '+' : ''}${growth.toFixed(1)}% Growth YoY`;
    growthBadge.className = `kpi-subtext ${growth >= 0 ? 'positive' : 'negative'}`;
    
    document.getElementById('val-profit-2021').innerText = formatCurrency(kpi.profit_2021_forecast);
    document.getElementById('subtext-margin-2021').innerText = `Margin: ${kpi.margin_2021_forecast.toFixed(1)}%`;
    
    document.getElementById('val-risk-2021').innerText = formatCurrency(kpi.sales_2021_lower);
    document.getElementById('subtext-risk-ratio').innerText = `Downside Bound (-${(100 - kpi.sales_2021_lower/kpi.sales_2021_forecast*100).toFixed(1)}%)`;
}

// Render Main Forecast Chart
function renderForecastChart() {
    const ctx = document.getElementById('forecastChart').getContext('2d');
    const series = dashboardData.monthly_series;
    
    // Sort dates
    const labels = series.map(d => {
        const date = new Date(d.date);
        return date.toLocaleDateString('en-US', { month: 'short', year: '2-digit' });
    });
    
    if (forecastChart) {
        forecastChart.destroy();
    }
    
    if (currentForecastTab === 'sales') {
        // Sales datasets
        const histSales = series.map(d => d.sales_actual);
        const foreSales = series.map(d => d.sales_forecast);
        const lrSales = series.map(d => d.sales_lr);
        const salesLower = series.map(d => d.sales_lower);
        const salesUpper = series.map(d => d.sales_upper);
        
        forecastChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Historical Sales',
                        data: histSales,
                        borderColor: '#64748b',
                        backgroundColor: 'transparent',
                        borderWidth: 2,
                        pointRadius: 1,
                        tension: 0.2
                    },
                    {
                        label: 'ARIMA Sales Forecast',
                        data: foreSales,
                        borderColor: '#4f46e5',
                        backgroundColor: 'transparent',
                        borderWidth: 3,
                        pointRadius: 2,
                        tension: 0.2
                    },
                    {
                        label: 'Linear Regression Trend',
                        data: lrSales,
                        borderColor: '#f59e0b',
                        borderDash: [5, 5],
                        backgroundColor: 'transparent',
                        borderWidth: 1.5,
                        pointRadius: 0,
                        tension: 0
                    },
                    {
                        label: '95% CI Upper Bound',
                        data: salesUpper,
                        borderColor: 'transparent',
                        backgroundColor: 'transparent',
                        pointRadius: 0,
                        tension: 0.2
                    },
                    {
                        label: '95% CI Lower Bound',
                        data: salesLower,
                        borderColor: 'transparent',
                        backgroundColor: 'rgba(79, 70, 229, 0.08)',
                        fill: '-1', // Fill to Upper Bound
                        pointRadius: 0,
                        tension: 0.2
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#e5e7eb',
                            font: { family: 'Inter' },
                            filter: (item) => !item.text.includes('Bound') // Hide boundaries from legend
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                if (context.parsed.y !== null) {
                                    label += formatCurrency(context.parsed.y);
                                }
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255,255,255,0.03)' },
                        ticks: { color: '#9ca3af', font: { family: 'Inter', size: 10 } }
                    },
                    y: {
                        grid: { color: 'rgba(255,255,255,0.03)' },
                        ticks: {
                            color: '#9ca3af',
                            font: { family: 'Inter', size: 10 },
                            callback: (value) => formatCurrency(value)
                        }
                    }
                }
            }
        });
    } else {
        // Profit datasets
        const histProfit = series.map(d => d.profit_actual);
        const foreProfit = series.map(d => d.profit_forecast);
        const profitLower = series.map(d => d.profit_lower);
        const profitUpper = series.map(d => d.profit_upper);
        
        forecastChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Historical Profit',
                        data: histProfit,
                        borderColor: '#64748b',
                        backgroundColor: 'transparent',
                        borderWidth: 2,
                        pointRadius: 1,
                        tension: 0.2
                    },
                    {
                        label: 'ARIMA Profit Forecast',
                        data: foreProfit,
                        borderColor: '#10b981',
                        backgroundColor: 'transparent',
                        borderWidth: 3,
                        pointRadius: 2,
                        tension: 0.2
                    },
                    {
                        label: 'Profit Upper Bound',
                        data: profitUpper,
                        borderColor: 'transparent',
                        backgroundColor: 'transparent',
                        pointRadius: 0,
                        tension: 0.2
                    },
                    {
                        label: 'Profit Lower Bound',
                        data: profitLower,
                        borderColor: 'transparent',
                        backgroundColor: 'rgba(16, 185, 129, 0.08)',
                        fill: '-1',
                        pointRadius: 0,
                        tension: 0.2
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        labels: {
                            color: '#e5e7eb',
                            font: { family: 'Inter' },
                            filter: (item) => !item.text.includes('Bound')
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                let label = context.dataset.label || '';
                                if (label) {
                                    label += ': ';
                                }
                                if (context.parsed.y !== null) {
                                    label += formatCurrency(context.parsed.y);
                                }
                                return label;
                            }
                        }
                    }
                },
                scales: {
                    x: {
                        grid: { color: 'rgba(255,255,255,0.03)' },
                        ticks: { color: '#9ca3af', font: { family: 'Inter', size: 10 } }
                    },
                    y: {
                        grid: { color: 'rgba(255,255,255,0.03)' },
                        ticks: {
                            color: '#9ca3af',
                            font: { family: 'Inter', size: 10 },
                            callback: (value) => formatCurrency(value)
                        }
                    }
                }
            }
        });
    }
}

// Toggle Forecast Tabs
function switchForecastTab(tab) {
    currentForecastTab = tab;
    
    // Toggle active classes on tab buttons
    document.getElementById('btn-tab-sales').classList.toggle('active', tab === 'sales');
    document.getElementById('btn-tab-profit').classList.toggle('active', tab === 'profit');
    
    renderForecastChart();
}

// Render Seasonal & Festival Impact Chart
function renderSeasonalChart() {
    const ctx = document.getElementById('seasonalChart').getContext('2d');
    const seasons = dashboardData.seasons;
    
    const seasonLabels = seasons.map(s => s.season);
    const seasonSales = seasons.map(s => s.sales);
    
    // Custom seasonal color mapping
    const seasonColors = {
        'Holiday Rush': '#ef4444',
        'Back-to-School': '#4f46e5',
        'Summer Peak': '#f59e0b',
        'Spring Reset': '#10b981',
        'Autumn Transition': '#8b5cf6',
        'Winter Lull': '#64748b'
    };
    
    const colors = seasonLabels.map(lbl => seasonColors[lbl] || '#3b82f6');
    
    seasonalChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: seasonLabels,
            datasets: [{
                label: 'Cumulative Sales',
                data: seasonSales,
                backgroundColor: colors,
                borderColor: 'rgba(255,255,255,0.05)',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Sales: ${formatCurrency(context.parsed.y)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: '#9ca3af', font: { family: 'Inter', size: 9 } }
                },
                y: {
                    grid: { color: 'rgba(255,255,255,0.03)' },
                    ticks: {
                        color: '#9ca3af',
                        font: { family: 'Inter', size: 9 },
                        callback: (value) => formatCurrency(value)
                    }
                }
            }
        }
    });
}

// Update Category Explorer Details
function updateCategoryDetails(categoryName) {
    const catData = dashboardData.categories[categoryName];
    if (!catData) return;
    
    // Calculate shares
    let totalSalesAcrossCategories = 0;
    Object.values(dashboardData.categories).forEach(c => {
        totalSalesAcrossCategories += c.sales;
    });
    
    const salesShare = (catData.sales / totalSalesAcrossCategories) * 100;
    
    document.getElementById('cat-sales-share').innerText = `${salesShare.toFixed(1)}%`;
    document.getElementById('cat-net-margin').innerText = `${catData.margin.toFixed(1)}%`;
    
    // Sort sub-categories by sales
    const subcatsSorted = [...catData.sub_categories].sort((a, b) => b.sales - a.sales);
    
    const subcatLabels = subcatsSorted.map(s => s.sub_category);
    const subcatSales = subcatsSorted.map(s => s.sales);
    const subcatProfits = subcatsSorted.map(s => s.profit);
    
    const ctx = document.getElementById('categoryChart').getContext('2d');
    
    if (categoryChart) {
        categoryChart.destroy();
    }
    
    categoryChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: subcatLabels,
            datasets: [
                {
                    label: 'Sales',
                    data: subcatSales,
                    backgroundColor: '#4f46e5',
                    borderRadius: 4
                },
                {
                    label: 'Profit',
                    data: subcatProfits,
                    backgroundColor: '#10b981',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: '#e5e7eb', font: { family: 'Inter', size: 9 } }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `${context.dataset.label}: ${formatCurrency(context.parsed.y)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    grid: { display: false },
                    ticks: { color: '#9ca3af', font: { family: 'Inter', size: 9 } }
                },
                y: {
                    grid: { color: 'rgba(255,255,255,0.03)' },
                    ticks: {
                        color: '#9ca3af',
                        font: { family: 'Inter', size: 9 },
                        callback: (value) => formatCurrency(value)
                    }
                }
            }
        }
    });
}

// Run Interactive Revenue Risk Simulator
function runSimulation(declinePct) {
    const kpi = dashboardData.kpis;
    const declineRatio = parseInt(declinePct) / 100;
    
    // Update Percentage label
    document.getElementById('decline-percentage-label').innerText = `${declinePct}%`;
    
    // Calculate simulated sales decline
    const salesImpact = kpi.sales_2021_forecast * declineRatio;
    
    // Profit margin in 2021 forecast (e.g., ~13.5%)
    const expectedMargin = kpi.margin_2021_forecast / 100;
    
    // Expected profits
    const expectedProfit = kpi.profit_2021_forecast;
    
    // Simulated loss in profit: sales decline * profit margin
    const profitDecline = salesImpact * expectedMargin;
    
    // Deficit calculation: If profit decline exceeds expected net profit, we have a working capital deficit
    let deficit = 0;
    if (profitDecline > expectedProfit) {
        deficit = profitDecline - expectedProfit;
    }
    
    // Display results
    document.getElementById('sim-sales-val').innerText = `-${formatCurrency(salesImpact)}`;
    document.getElementById('sim-deficit-val').innerText = deficit > 0 ? formatCurrency(deficit) : '$0 (Absorbed)';
    
    // Deficit color coding
    const deficitField = document.getElementById('sim-deficit-val');
    if (deficit > 0) {
        deficitField.className = "sim-val text-red";
    } else {
        deficitField.className = "sim-val text-green";
    }
}

// Populate Profit-Loss Risk Section
function populateLossInsights() {
    const insights = dashboardData.risk_insights;
    
    document.getElementById('val-total-loss').innerText = formatCurrency(Math.abs(insights.total_loss_amount));
    document.getElementById('val-leakage-ratio').innerText = `${insights.loss_sales_ratio.toFixed(1)}% of Sales`;
    
    const tableBody = document.getElementById('loss-table-body');
    tableBody.innerHTML = '';
    
    insights.top_loss_subcategories.forEach(item => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><strong>${item.sub_category}</strong></td>
            <td class="text-red">-${formatCurrency(Math.abs(item.loss))}</td>
            <td>${formatCurrency(item.sales)}</td>
        `;
        tableBody.appendChild(row);
    });
}
