#!/usr/bin/env python3
"""
Startup script for DeepL Translation API
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking dependencies...")

    try:
        import fastapi
        import uvicorn
        import pydantic
        import DrissionPage
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def main():
    """Main startup function"""
    print("🚀 Starting DeepL Translation API")
    print("=" * 40)

    # Check dependencies
    if not check_dependencies():
        sys.exit(1)

    # Change to project directory
    project_dir = Path(__file__).parent
    os.chdir(project_dir)

    # Start the API server
    print("\n🌐 Starting API server on http://localhost:8000")
    print("📚 Documentation available at http://localhost:8000/docs")
    print("\n💡 Press Ctrl+C to stop the server")
    print("=" * 40)

    try:
        subprocess.run([sys.executable, "main.py"])
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()