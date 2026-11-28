// history.js
document.addEventListener('DOMContentLoaded', () => {
    const mockData = [
        { date: '2025-01-09', fileName: 'transactions_jan.csv', status: 'Completed' },
        { date: '2025-01-08', fileName: 'transactions_dec.csv', status: 'Completed' },
        { date: '2025-01-07', fileName: 'transactions_nov.csv', status: 'Failed' }
    ];

    const tbody = document.getElementById('historyTableBody');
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
});

function downloadReport(fileName) {
    alert(`Downloading report: ${fileName}`);
}
