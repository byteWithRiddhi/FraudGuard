// login.js
function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    // Simulate authentication
    if (email && password) {
        localStorage.setItem('isLoggedIn', 'true');
        window.location.href = '../index.html';
    }
}

// Check login status
if (localStorage.getItem('isLoggedIn') === 'true') {
    document.querySelector('.nav-btn.login').textContent = 'Logout';
}
