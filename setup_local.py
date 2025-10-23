#!/usr/bin/env python3
"""
Local development setup script for Financial AI Agent
This sets up the system to run locally without Docker
"""
import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, check=True):
    """Run a command and return the result"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        if check and result.returncode != 0:
            print(f"❌ Command failed: {cmd}")
            print(f"Error: {result.stderr}")
            return False
        return True
    except Exception as e:
        print(f"❌ Command error: {e}")
        return False


def install_python_deps():
    """Install Python dependencies"""
    print("🐍 Installing Python dependencies...")
    
    # Try to install with pip
    if run_command("pip install -r requirements.txt", check=False):
        print("✅ Python dependencies installed successfully")
        return True
    
    # If that fails, try with pip3
    if run_command("pip3 install -r requirements.txt", check=False):
        print("✅ Python dependencies installed successfully")
        return True
    
    print("❌ Failed to install Python dependencies")
    print("Please install them manually:")
    print("pip install fastapi uvicorn pydantic duckdb pandas pyarrow matplotlib")
    return False


def install_node_deps():
    """Install Node.js dependencies"""
    print("📦 Installing Node.js dependencies...")
    
    if not os.path.exists("frontend"):
        print("❌ Frontend directory not found")
        return False
    
    # Check if npm is available
    if not run_command("npm --version", check=False):
        print("❌ npm not found. Please install Node.js first.")
        return False
    
    # Install dependencies
    if run_command("cd frontend && npm install", check=False):
        print("✅ Node.js dependencies installed successfully")
        return True
    
    print("❌ Failed to install Node.js dependencies")
    return False


def create_env_files():
    """Create environment files"""
    print("📝 Creating environment files...")
    
    # Create .env file for frontend
    env_content = """VITE_API_URL=http://localhost:8000
"""
    
    with open("frontend/.env", "w") as f:
        f.write(env_content)
    
    print("✅ Environment files created")
    return True


def check_ollama():
    """Check if Ollama is available"""
    print("🤖 Checking Ollama availability...")
    
    if run_command("ollama --version", check=False):
        print("✅ Ollama is installed")
        
        # Try to pull the model
        print("📥 Pulling llama3.1:8b-instruct model...")
        if run_command("ollama pull llama3.1:8b-instruct", check=False):
            print("✅ Model pulled successfully")
        else:
            print("⚠️  Model pull failed, but Ollama is available")
        
        return True
    else:
        print("❌ Ollama not found")
        print("Please install Ollama from: https://ollama.ai")
        print("Then run: ollama pull llama3.1:8b-instruct")
        return False


def create_start_scripts():
    """Create start scripts for local development"""
    print("📜 Creating start scripts...")
    
    # Create start_backend.py
    backend_script = """#!/usr/bin/env python3
import uvicorn
import os

if __name__ == "__main__":
    os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
"""
    
    with open("start_backend.py", "w") as f:
        f.write(backend_script)
    
    # Create start_frontend.bat for Windows
    frontend_script = """@echo off
cd frontend
npm run dev
"""
    
    with open("start_frontend.bat", "w") as f:
        f.write(frontend_script)
    
    # Create start_frontend.sh for Unix
    frontend_script_unix = """#!/bin/bash
cd frontend
npm run dev
"""
    
    with open("start_frontend.sh", "w") as f:
        f.write(frontend_script_unix)
    
    # Make shell script executable
    if os.name != 'nt':  # Not Windows
        os.chmod("start_frontend.sh", 0o755)
    
    print("✅ Start scripts created")
    return True


def main():
    """Main setup function"""
    print("🚀 Setting up Financial AI Agent for Local Development")
    print("=" * 60)
    
    steps = [
        ("Python Dependencies", install_python_deps),
        ("Node.js Dependencies", install_node_deps),
        ("Environment Files", create_env_files),
        ("Ollama Check", check_ollama),
        ("Start Scripts", create_start_scripts)
    ]
    
    passed = 0
    total = len(steps)
    
    for step_name, step_func in steps:
        print(f"\n📋 {step_name}...")
        if step_func():
            passed += 1
            print(f"✅ {step_name} completed")
        else:
            print(f"❌ {step_name} failed")
    
    print("\n" + "=" * 60)
    print(f"📊 Setup Results: {passed}/{total} steps completed")
    
    if passed >= 3:  # At least basic setup completed
        print("\n🎉 Setup completed! You can now run the system locally.")
        print("\n🚀 To start the system:")
        print("1. Start Ollama (if not already running):")
        print("   ollama serve")
        print("\n2. Start the backend (in one terminal):")
        print("   python start_backend.py")
        print("\n3. Start the frontend (in another terminal):")
        print("   start_frontend.bat  (Windows)")
        print("   ./start_frontend.sh  (Unix/Mac)")
        print("\n4. Access the application:")
        print("   Frontend: http://localhost:3000")
        print("   API: http://localhost:8000")
        print("   API Docs: http://localhost:8000/docs")
        
        return True
    else:
        print("\n❌ Setup incomplete. Please resolve the issues above.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

