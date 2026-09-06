#!/usr/bin/env python3
"""
Cross-platform developer helper to start the backend FastAPI server
"""
import os
import sys
import subprocess
from pathlib import Path

def start_server():
    backend_dir = Path(__file__).parent.resolve()
    os.chdir(backend_dir)
    print(f"Working directory set to: {backend_dir}")
    
    port = os.getenv("PORT", "8000")
    cmd = [
        sys.executable, "-m", "uvicorn",
        "app.main:app",
        "--reload",
        "--host", "0.0.0.0",
        "--port", port
    ]
    
    print(f"Starting CrashGuard AI backend server: {' '.join(cmd)}")
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\nServer gracefully stopped by user.")
    except Exception as e:
        print(f"Server execution error: {e}")

if __name__ == "__main__":
    start_server()
