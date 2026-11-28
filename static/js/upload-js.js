// upload.js
let files = [];

document.getElementById('fileInput').addEventListener('change', (e) => {
    files = [...e.target.files];
    updateFileList();
});

function updateFileList() {
    const fileList = document.getElementById('fileList');
    fileList.innerHTML = files.map((file, index) => `
        <div class="file-item">
            <span>${file.name}</span>
            <button onclick="removeFile(${index})" class="nav-btn login">Remove</button>
        </div>
    `).join('');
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

    // Simulate upload
    setTimeout(() => {
        alert('Files uploaded successfully!');
        files = [];
        updateFileList();
    }, 1500);
}

// Drag and drop functionality
const uploadArea = document.querySelector('.upload-area');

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
