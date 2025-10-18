#!/usr/bin/env python3
"""
Simple startup script for Predictive Patch Scheduler
"""

import os
import sys

def main():
    print("🚀 Starting Predictive Patch Scheduler...")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists('backend.py'):
        print("❌ backend.py not found. Please run from the project directory.")
        sys.exit(1)
    
    # Import and run
    try:
        import uvicorn
        from backend import app
        
        print("✅ All components loaded successfully")
        print("🌐 Server starting at: http://localhost:8000")
        print("📱 Features: Dashboard, AI/ML, Analytics, Real-time Monitoring")
        print("=" * 50)
        
        uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
        
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("💡 Run: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()