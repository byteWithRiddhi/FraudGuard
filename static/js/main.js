// Main.js - Combined JavaScript functionality for the fraud detection system

// Global variables
let files = [];

// Event listener for DOM Content Loaded
document.addEventListener('DOMContentLoaded', () => {
    initializeCharts();
    initializeHistory();
    checkLoginStatus();
    initializeFileUpload();
    initializeAnalytics();
});

// ==================
// Analytics Functions
// ==================
function initializeAnalytics() {
    const analyticsDataElement = document.getElementById('analytics-data');
    if (analyticsDataElement) {
        try {
            const analyticsData = JSON.parse(analyticsDataElement.textContent);
            sessionStorage.setItem('fraudAnalyticsData', JSON.stringify(analyticsData));
            
            const container = document.getElementById('analytics-root');
            if (container) {
                ReactDOM.render(
                    React.createElement(FraudAnalyticsDashboard),
                    container
                );
            }
            
            // Update existing charts with new data
            updateChartsWithAnalytics(analyticsData);
        } catch (error) {
            console.error('Error initializing analytics:', error);
        }
    }
}

function updateChartsWithAnalytics(analyticsData) {
    // Update Fraud Detection Chart
    const fraudCtx = document.getElementById('fraudChart')?.getContext('2d');
    if (fraudCtx) {
        new Chart(fraudCtx, {
            type: 'pie',
            data: {
                labels: ['Legitimate', 'Suspicious', 'Fraudulent'],
                datasets: [{
                    data: [
                        analyticsData.totalTransactions - analyticsData.suspiciousTransactions,
                        analyticsData.suspiciousTransactions,
                        analyticsData.riskDistribution[4] // High risk transactions
                    ],
                    backgroundColor: ['#059669', '#d97706', '#dc2626']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Transaction Analysis Results'
                    }
                }
            }
        });
    }

    // Update Trend Chart
    const trendCtx = document.getElementById('trendChart')?.getContext('2d');
    if (trendCtx) {
        new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: analyticsData.trends.map((_, index) => `Day ${index + 1}`),
                datasets: [{
                    label: 'Fraud Rate',
                    data: analyticsData.trends.map(t => t.fraudRate * 100),
                    borderColor: 'var(--primary)',
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Fraud Rate Trend'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Fraud Rate (%)'
                        }
                    }
                }
            }
        });
    }
}

function initializeCharts() {
    // Default charts initialization when no analytics data is available
    const fraudCtx = document.getElementById('fraudChart')?.getContext('2d');
    if (fraudCtx) {
        new Chart(fraudCtx, {
            type: 'pie',
            data: {
                labels: ['Legitimate', 'Suspicious', 'Fraudulent'],
                datasets: [{
                    data: [70, 20, 10],
                    backgroundColor: ['#059669', '#d97706', '#dc2626']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Transaction Analysis Results'
                    }
                }
            }
        });
    }

    const trendCtx = document.getElementById('trendChart')?.getContext('2d');
    if (trendCtx) {
        new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
                datasets: [{
                    label: 'Fraud Attempts',
                    data: [12, 19, 15, 17, 14, 13],
                    borderColor: 'var(--primary)',
                    tension: 0.1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: 'Fraud Attempts Over Time'
                    }
                }
            }
        });
    }
}

// [Previous History Functions remain unchanged]
function initializeHistory() {
    const mockData = [
        { date: '2025-01-09', fileName: 'transactions_jan.csv', status: 'Completed' },
        { date: '2025-01-08', fileName: 'transactions_dec.csv', status: 'Completed' },
        { date: '2025-01-07', fileName: 'transactions_nov.csv', status: 'Failed' }
    ];

    const tbody = document.getElementById('historyTableBody');
    if (tbody) {
        tbody.innerHTML = mockData.map(item => `
            <tr>
                <td>${new Date(item.date).toLocaleDateString()}</td>
                <td>${item.fileName}</td>
                <td>
                    <span class="status-badge" style="color: ${item.status === 'Completed' ? 'var(--primary)' : 'red'}">
                        ${item.status}
                    </span>
                </td>
                <td>
                    <button class="nav-btn login" onclick="downloadReport('${item.fileName}')">
                        Download
                    </button>
                </td>
            </tr>
        `).join('');
    }
}

// [Rest of the existing code remains unchanged]
function downloadReport(fileName) {
    alert(`Downloading report: ${fileName}`);
}

// [Login Functions remain unchanged]
function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    if (email && password) {
        localStorage.setItem('isLoggedIn', 'true');
        window.location.href = '../index.html';
    }
}

function checkLoginStatus() {
    if (localStorage.getItem('isLoggedIn') === 'true') {
        const loginBtn = document.querySelector('.nav-btn.login');
        if (loginBtn) {
            loginBtn.textContent = 'Logout';
        }
    }
}

// [Upload Functions remain unchanged]
function initializeFileUpload() {
    const fileInput = document.getElementById('fileInput');
    const uploadArea = document.querySelector('.upload-area');

    if (fileInput) {
        fileInput.addEventListener('change', (e) => {
            files = [...e.target.files];
            updateFileList();
        });
    }

    if (uploadArea) {
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = 'var(--primary)';
        });

        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.style.borderColor = '#ddd';
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            files = [...e.dataTransfer.files];
            updateFileList();
            uploadArea.style.borderColor = '#ddd';
        });
    }
}

function updateFileList() {
    const fileList = document.getElementById('fileList');
    if (fileList) {
        fileList.innerHTML = files.map((file, index) => `
            <div class="file-item">
                <span>${file.name}</span>
                <button onclick="removeFile(${index})" class="nav-btn login">Remove</button>
            </div>
        `).join('');
    }
}

function removeFile(index) {
    files.splice(index, 1);
    updateFileList();
}

function handleUpload() {
    if (files.length === 0) {
        alert('Please select files to upload');
        return;
    }

    const formData = new FormData();
    files.forEach(file => formData.append('file', file));

    fetch('/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            files = [];
            updateFileList();
            window.location.href = '/analytics';
        } else {
            alert('Error: ' + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error uploading files');
    });
}