#!/usr/bin/env python3
"""
Simple script to start the server from the correct directory
"""
import os
import subprocess
import sys

def start_server():
    # Change to the app directory
    app_dir = r"c:\Users\satya\OneDrive\Desktop\Traffic-accident-pred\backend\app"
    os.chdir(app_dir)
    print(f"Changed working directory to: {os.getcwd()}")
    
    # Start the server
    python_exe = r"C:/Program Files/Python313/python.exe"
    cmd = [python_exe, "-m", "uvicorn", "main:app", "--reload", "--port", "8000"]
    
    print(f"Starting server with command: {' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Error starting server: {e}")

if __name__ == "__main__":
    start_server()
