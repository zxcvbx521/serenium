#!/usr/bin/env python3
import http.server
import socketserver
import json
import sqlite3
import hashlib
import secrets
import os
from urllib.parse import parse_qs, urlparse
from datetime import datetime

PORT = int(os.environ.get('PORT', 8080))
DB_FILE = 'users.db'

# Инициализация базы данных
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password_hash TEXT NOT NULL,
                  created_at TEXT NOT NULL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS sessions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  session_token TEXT UNIQUE NOT NULL,
                  created_at TEXT NOT NULL,
                  FOREIGN KEY (user_id) REFERENCES users (id))''')
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    
    def do_POST(self):
        if self.path == '/api/register':
            self.handle_register()
        elif self.path == '/api/login':
            self.handle_login()
        elif self.path == '/api/update_user_id':
            self.handle_update_user_id()
        else:
            self.send_error(404)
    
    def do_GET(self):
        if self.path == '/api/user':
            self.handle_get_user()
        else:
            # Обработка путей без .html
            if '.' not in os.path.basename(self.path) and self.path != '/':
                html_path = self.path + '.html'
                if os.path.exists('.' + html_path):
                    self.path = html_path
            
            return http.server.SimpleHTTPRequestHandler.do_GET(self)
    
    def handle_get_user(self):
        # Получаем токен из заголовка
        auth_header = self.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            self.send_json_response({'success': False, 'error': 'Unauthorized'}, 401)
            return
        
        session_token = auth_header.replace('Bearer ', '')
        
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        
        c.execute('''SELECT u.username, u.email, u.created_at 
                     FROM users u 
                     JOIN sessions s ON u.id = s.user_id 
                     WHERE s.session_token = ?''', (session_token,))
        user = c.fetchone()
        conn.close()
        
        if user:
            self.send_json_response({
                'success': True,
                'username': user[0],
                'email': user[1],
                'created_at': user[2]
            })
        else:
            self.send_json_response({'success': False, 'error': 'Invalid session'}, 401)
    
    def handle_register(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            username = data.get('username', '').strip()
            email = data.get('email', '').strip()
            password = data.get('password', '')
            
            # Валидация
            if not username or not email or not password:
                self.send_json_response({'success': False, 'error': 'All fields are required'}, 400)
                return
            
            if len(password) < 6:
                self.send_json_response({'success': False, 'error': 'Password must be at least 6 characters'}, 400)
                return
            
            # Сохранение в БД
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            
            try:
                password_hash = hash_password(password)
                created_at = datetime.now().isoformat()
                c.execute('INSERT INTO users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)',
                         (username, email, password_hash, created_at))
                conn.commit()
                
                self.send_json_response({'success': True, 'message': 'Registration successful!'})
            except sqlite3.IntegrityError:
                self.send_json_response({'success': False, 'error': 'Username or email already exists'}, 400)
            finally:
                conn.close()
                
        except json.JSONDecodeError:
            self.send_json_response({'success': False, 'error': 'Invalid JSON'}, 400)
    
    def handle_login(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            username = data.get('username', '').strip()
            password = data.get('password', '')
            
            if not username or not password:
                self.send_json_response({'success': False, 'error': 'All fields are required'}, 400)
                return
            
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            
            password_hash = hash_password(password)
            c.execute('SELECT id, username FROM users WHERE username = ? AND password_hash = ?',
                     (username, password_hash))
            user = c.fetchone()
            
            if user:
                # Создание сессии
                session_token = secrets.token_hex(32)
                created_at = datetime.now().isoformat()
                c.execute('INSERT INTO sessions (user_id, session_token, created_at) VALUES (?, ?, ?)',
                         (user[0], session_token, created_at))
                conn.commit()
                
                self.send_json_response({
                    'success': True,
                    'message': 'Login successful!',
                    'username': user[1],
                    'session_token': session_token
                })
            else:
                self.send_json_response({'success': False, 'error': 'Invalid username or password'}, 401)
            
            conn.close()
                
        except json.JSONDecodeError:
            self.send_json_response({'success': False, 'error': 'Invalid JSON'}, 400)
    
    def handle_update_user_id(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            data = json.loads(post_data.decode('utf-8'))
            username = data.get('username', '').strip()
            new_id = data.get('new_id')
            
            if not username or new_id is None:
                self.send_json_response({'success': False, 'error': 'Username and new_id required'}, 400)
                return
            
            conn = sqlite3.connect(DB_FILE)
            c = conn.cursor()
            
            # Проверяем существует ли пользователь
            c.execute('SELECT id FROM users WHERE username = ?', (username,))
            user = c.fetchone()
            
            if not user:
                self.send_json_response({'success': False, 'error': 'User not found'}, 404)
                conn.close()
                return
            
            old_id = user[0]
            
            # Обновляем ID пользователя
            try:
                # Временно создаем нового пользователя с новым ID
                c.execute('SELECT username, email, password_hash, created_at FROM users WHERE id = ?', (old_id,))
                user_data = c.fetchone()
                
                # Удаляем старого
                c.execute('DELETE FROM users WHERE id = ?', (old_id,))
                
                # Вставляем с новым ID
                c.execute('INSERT INTO users (id, username, email, password_hash, created_at) VALUES (?, ?, ?, ?, ?)',
                         (new_id, user_data[0], user_data[1], user_data[2], user_data[3]))
                
                # Обновляем сессии
                c.execute('UPDATE sessions SET user_id = ? WHERE user_id = ?', (new_id, old_id))
                
                conn.commit()
                self.send_json_response({
                    'success': True,
                    'message': f'User ID updated from {old_id} to {new_id}'
                })
            except sqlite3.IntegrityError as e:
                self.send_json_response({'success': False, 'error': f'ID {new_id} already exists'}, 400)
            
            conn.close()
                
        except json.JSONDecodeError:
            self.send_json_response({'success': False, 'error': 'Invalid JSON'}, 400)
    
    def send_json_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def do_GET(self):
        if self.path == '/api/user':
            self.handle_get_user()
        else:
            # Обработка путей без .html
            if '.' not in os.path.basename(self.path) and self.path != '/':
                html_path = self.path + '.html'
                if os.path.exists('.' + html_path):
                    self.path = html_path
            
            return http.server.SimpleHTTPRequestHandler.do_GET(self)
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == '__main__':
    init_db()
    print(f"Initializing database...")
    print(f"Server running on port {PORT}")
    print(f"Registration: /registration")
    print(f"Authorization: /authorization")
    
    with socketserver.TCPServer(("0.0.0.0", PORT), MyHTTPRequestHandler) as httpd:
        httpd.serve_forever()
