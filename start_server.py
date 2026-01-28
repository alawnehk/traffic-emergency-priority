#!/usr/bin/env python3
"""
Simple HTTP Server for Dashboard
يشغّل خادم ويب بسيط لعرض لوحة التحكم
"""

import os
import sys
import http.server
import socketserver
from pathlib import Path

def main():
    # المسار الصحيح
    dashboard_dir = r"e:\Traffic"
    port = 8080
    
    # تأكد من وجود المجلد
    if not os.path.exists(dashboard_dir):
        print(f"❌ Error: Directory not found: {dashboard_dir}")
        sys.exit(1)
    
    # انتقل للمجلد
    os.chdir(dashboard_dir)
    
    # تحقق من وجود الملف
    if not os.path.exists("mvp_dashboard.html"):
        print("❌ Error: mvp_dashboard.html not found!")
        print(f"📂 Current directory: {os.getcwd()}")
        print(f"📂 Files in directory: {os.listdir('.')[:10]}")
        sys.exit(1)
    
    print("=" * 70)
    print("🚦 Dashboard Web Server")
    print("=" * 70)
    print()
    print(f"📂 Serving files from: {os.getcwd()}")
    print(f"📍 Dashboard URL: http://localhost:{port}/mvp_dashboard.html")
    print()
    print("✅ Server is running!")
    print("🌐 Open your browser and go to:")
    print(f"   http://localhost:{port}/mvp_dashboard.html")
    print()
    print("⛔ Press Ctrl+C to stop the server")
    print("=" * 70)
    print()
    
    # شغّل الخادم
    try:
        Handler = http.server.SimpleHTTPRequestHandler
        with socketserver.TCPServer(("", port), Handler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print()
        print("⛔ Server stopped")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
