// Navigation buttons handler for all pages
document.addEventListener('DOMContentLoaded', function() {
    const isLoggedIn = !!localStorage.getItem('session_token');
    const headerActions = document.querySelector('._headerActions_mxwr1_79');
    
    if (headerActions) {
        // Очищаем текущие кнопки
        headerActions.innerHTML = '';
        
        if (isLoggedIn) {
            // Показываем кнопку Profile
            const profileBtn = document.createElement('div');
            profileBtn.innerHTML = '<button class="_fill_30xrv_24" style="color: black;"><span translate="no" style="padding-right: var(--ssm-padding); font-family: Icons;">V</span>Profile</button>';
            headerActions.appendChild(profileBtn);
            
            profileBtn.querySelector('button').onclick = function() {
                window.location.href = '/profile';
            };
        } else {
            // Показываем кнопки Sign In и Sign Up
            const signInBtn = document.createElement('div');
            signInBtn.innerHTML = '<button class="_outline_30xrv_16" style="color: white;"><span translate="no" style="padding-right: var(--ssm-padding); font-family: Icons;">m</span>Sign In</button>';
            headerActions.appendChild(signInBtn);
            
            const signUpBtn = document.createElement('div');
            signUpBtn.innerHTML = '<button class="_fill_30xrv_24" style="color: black;"><span translate="no" style="padding-right: var(--ssm-padding); font-family: Icons;">C</span>Sign Up</button>';
            headerActions.appendChild(signUpBtn);
            
            signInBtn.querySelector('button').onclick = function() {
                window.location.href = '/authorization';
            };
            
            signUpBtn.querySelector('button').onclick = function() {
                window.location.href = '/registration';
            };
        }
    }
    
    // Обработка кнопок в формах (если есть)
    const buttons = document.querySelectorAll('button');
    buttons.forEach(button => {
        const text = button.textContent.trim();
        if (text.includes('Profile') && !button.onclick) {
            button.style.cursor = 'pointer';
            button.onclick = function(e) {
                e.preventDefault();
                window.location.href = '/profile';
            };
        }
    });
});
