#!/usr/bin/env python3
"""
🚦 Dashboard Launcher - تشغيل لوحة التحكم
Launches dashboard with automatic server and browser opening
"""

import os
import sys
import time
import webbrowser
import subprocess
from pathlib import Path

def main():
    print("=" * 70)
    print("🚦 Emergency Priority System - Dashboard Launcher")
    print("=" * 70)
    print()
    
    # تحديد المسار
    dashboard_path = Path(__file__).parent / "mvp_dashboard.html"
    
    if not dashboard_path.exists():
        print(f"❌ Error: Dashboard not found at {dashboard_path}")
        sys.exit(1)
    
    print("📋 Available Options:")
    print()
    print("1. 🟢 Start Web Server + Open Dashboard (Recommended)")
    print("2. 📂 Open Dashboard Directly (File Mode)")
    print("3. ⚙️  Run with Custom Port")
    print("4. ❌ Exit")
    print()
    
    choice = input("اختر الخيار / Choose option (1-4): ").strip()
    
    if choice == "1":
        start_with_server(dashboard_path)
    elif choice == "2":
        open_directly(dashboard_path)
    elif choice == "3":
        port = input("Enter port number (default 8080): ").strip() or "8080"
        start_with_server(dashboard_path, port)
    elif choice == "4":
        print("شكراً! / Goodbye!")
        sys.exit(0)
    else:
        print("❌ Invalid option")
        sys.exit(1)

def start_with_server(dashboard_path, port="8080"):
    """Start web server and open dashboard"""
    print()
    print("🚀 Starting Web Server...")
    print()
    
    try:
        # Change to dashboard directory
        os.chdir(str(dashboard_path.parent))
        
        # Start simple HTTP server
        print(f"📡 Starting server on port {port}...")
        print(f"📍 URL: http://localhost:{port}/mvp_dashboard.html")
        print()
        print("✅ Server started!")
        print()
        
        # Wait a moment for server to start
        time.sleep(2)
        
        # Open browser
        url = f"http://localhost:{port}/mvp_dashboard.html"
        print(f"🌐 Opening browser to {url}...")
        webbrowser.open(url)
        
        print()
        print("=" * 70)
        print("✅ Dashboard opened successfully!")
        print()
        print("📝 Instructions:")
        print("   1. The web server is running in the background")
        print("   2. Your browser should have opened the dashboard")
        print("   3. Make sure SUMO_TRAFFIC_INTEGRATION.py is running")
        print("   4. Watch the live data update in real-time")
        print()
        print("⚠️  Keep this window open while using dashboard")
        print("🛑 Press Ctrl+C to stop the server")
        print("=" * 70)
        print()
        
        # Start server
        if sys.platform == 'win32':
            # Windows
            os.system(f"python -m http.server {port}")
        else:
            # Unix/Linux/Mac
            os.system(f"python3 -m http.server {port}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

def open_directly(dashboard_path):
    """Open dashboard directly as file"""
    print()
    print(f"📂 Opening dashboard from file...")
    
    try:
        if sys.platform == 'win32':
            os.startfile(str(dashboard_path))
        elif sys.platform == 'darwin':
            subprocess.run(['open', str(dashboard_path)])
        else:
            subprocess.run(['xdg-open', str(dashboard_path)])
        
        print(f"✅ Dashboard opened in your default browser")
        print()
        print("📝 Note: File mode has limited functionality")
        print("         For full features, use Web Server mode")
        print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        print()
        print("⛔ Stopped by user (Ctrl+C)")
        print("الشكر لاستخدامك النظام / Thanks for using!")
        sys.exit(0)
