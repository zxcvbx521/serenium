#!/usr/bin/env python3
import http.server
import socketserver
import os

PORT = 8080

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Если запрашивается путь без расширения, пробуем добавить .html
        if '.' not in os.path.basename(self.path) and self.path != '/':
            html_path = self.path + '.html'
            if os.path.exists('.' + html_path):
                self.path = html_path
        
        return http.server.SimpleHTTPRequestHandler.do_GET(self)

with socketserver.TCPServer(("", PORT), MyHTTPRequestHandler) as httpd:
    print(f"Server running at http://localhost:{PORT}/")
    httpd.serve_forever()
