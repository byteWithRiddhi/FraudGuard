// analytics.js
document.addEventListener('DOMContentLoaded', () => {
    // Fraud Detection Chart
    const fraudCtx = document.getElementById('fraudChart').getContext('2d');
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

    // Trend Chart
    const trendCtx = document.getElementById('trendChart').getContext('2d');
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
});
