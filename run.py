#!/usr/bin/env python3
"""
Predictive Patch Scheduler - Next-Level Hackathon Edition
Run script with automatic setup and initialization
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version.split()[0]} detected")

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("💡 Try running: pip install -r requirements.txt")
        sys.exit(1)

def create_directories():
    """Create necessary directories"""
    directories = ["models", "static"]
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
    print("✅ Directories created")

def initialize_database():
    """Initialize the database"""
    print("🗄️ Initializing database...")
    try:
        from database import DatabaseManager
        db = DatabaseManager()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        sys.exit(1)

def start_server():
    """Start the FastAPI server"""
    print("🚀 Starting Predictive Patch Scheduler...")
    print("=" * 60)
    print("🎯 HACKATHON-GRADE FEATURES READY:")
    print("   🤖 AI/ML Intelligence Engine")
    print("   📊 Advanced Analytics Suite") 
    print("   ⚡ Real-Time Monitoring")
    print("   🎨 Professional UI/UX")
    print("=" * 60)
    print("🌐 Server will be available at: http://localhost:8000")
    print("📱 Mobile-responsive design included")
    print("🔄 Real-time updates via WebSocket")
    print("=" * 60)
    
    try:
        import uvicorn
        uvicorn.run("backend:app", host="0.0.0.0", port=8000, reload=True)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Server failed to start: {e}")
        sys.exit(1)

def main():
    """Main execution function"""
    print("🔧 Predictive Patch Scheduler - Next-Level Edition")
    print("=" * 60)
    
    # Check system requirements
    check_python_version()
    
    # Setup environment
    create_directories()
    
    # Install dependencies
    if not os.path.exists("venv") and "--skip-install" not in sys.argv:
        install_dependencies()
    
    # Initialize database
    initialize_database()
    
    # Start the server
    start_server()

if __name__ == "__main__":
    main()