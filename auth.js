// Registration form handler
document.addEventListener('DOMContentLoaded', function() {
    const registerForm = document.querySelector('form[method="post"]');
    
    if (window.location.pathname.includes('registration')) {
        if (registerForm) {
            registerForm.addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const username = document.querySelector('input[placeholder*="username"]').value;
                const email = document.querySelector('input[placeholder*="e-mail"]').value;
                const password = document.querySelectorAll('input[type="password"]')[0].value;
                const confirmPassword = document.querySelectorAll('input[type="password"]')[1].value;
                
                if (password !== confirmPassword) {
                    alert('Passwords do not match!');
                    return;
                }
                
                try {
                    const response = await fetch('/api/register', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ username, email, password })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        alert('Registration successful! Redirecting to login...');
                        window.location.href = '/authorization';
                    } else {
                        alert('Error: ' + data.error);
                    }
                } catch (error) {
                    alert('Network error: ' + error.message);
                }
            });
        }
    }
    
    if (window.location.pathname.includes('authorization')) {
        if (registerForm) {
            registerForm.addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const username = document.querySelector('input[placeholder*="username"]').value;
                const password = document.querySelector('input[type="password"]').value;
                
                try {
                    const response = await fetch('/api/login', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ username, password })
                    });
                    
                    const data = await response.json();
                    
                    if (data.success) {
                        localStorage.setItem('session_token', data.session_token);
                        localStorage.setItem('username', data.username);
                        alert('Login successful! Redirecting to profile...');
                        window.location.href = '/profile';
                    } else {
                        alert('Error: ' + data.error);
                    }
                } catch (error) {
                    alert('Network error: ' + error.message);
                }
            });
        }
    }
});
