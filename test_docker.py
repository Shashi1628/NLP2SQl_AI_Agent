#!/usr/bin/env python3
"""
Docker-based system test to verify the complete Financial AI Agent works
"""
import subprocess
import time
import requests
import json
import os
from pathlib import Path


def run_command(cmd, cwd=None):
    """Run a command and return the result"""
    try:
        result = subprocess.run(
            cmd, 
            shell=True, 
            cwd=cwd, 
            capture_output=True, 
            text=True, 
            timeout=300
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"


def test_docker_setup():
    """Test Docker setup"""
    print("🐳 Testing Docker setup...")
    
    # Check if Docker is running
    success, stdout, stderr = run_command("docker --version")
    if not success:
        print("   ❌ Docker not found or not running")
        return False
    
    print(f"   ✓ Docker version: {stdout.strip()}")
    
    # Check if docker-compose is available
    success, stdout, stderr = run_command("docker-compose --version")
    if not success:
        print("   ❌ Docker Compose not found")
        return False
    
    print(f"   ✓ Docker Compose version: {stdout.strip()}")
    return True


def test_docker_build():
    """Test Docker image building"""
    print("🔨 Testing Docker image building...")
    
    # Build the images
    success, stdout, stderr = run_command("docker-compose build")
    if not success:
        print(f"   ❌ Docker build failed: {stderr}")
        return False
    
    print("   ✓ Docker images built successfully")
    return True


def test_services_start():
    """Test starting services"""
    print("🚀 Testing service startup...")
    
    # Start services
    success, stdout, stderr = run_command("docker-compose up -d")
    if not success:
        print(f"   ❌ Failed to start services: {stderr}")
        return False
    
    print("   ✓ Services started successfully")
    
    # Wait for services to be ready
    print("   ⏳ Waiting for services to be ready...")
    time.sleep(30)
    
    return True


def test_api_health():
    """Test API health endpoint"""
    print("🏥 Testing API health...")
    
    max_retries = 10
    for i in range(max_retries):
        try:
            response = requests.get("http://localhost:8000/api/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✓ API is healthy: {data}")
                return True
        except requests.exceptions.RequestException:
            pass
        
        print(f"   ⏳ Retrying API health check ({i+1}/{max_retries})...")
        time.sleep(5)
    
    print("   ❌ API health check failed")
    return False


def test_csv_upload():
    """Test CSV upload functionality"""
    print("📊 Testing CSV upload...")
    
    # Check if sample CSV exists
    csv_path = "sample_data/transactions.csv"
    if not os.path.exists(csv_path):
        print(f"   ❌ Sample CSV not found at {csv_path}")
        return False
    
    # Upload CSV
    try:
        with open(csv_path, 'rb') as f:
            files = {'file': ('transactions.csv', f, 'text/csv')}
            response = requests.post(
                "http://localhost:8000/api/ingest",
                files=files,
                timeout=30
            )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ CSV uploaded successfully: {data['row_count']} rows")
            return True
        else:
            print(f"   ❌ CSV upload failed: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ CSV upload request failed: {e}")
        return False


def test_query_processing():
    """Test query processing"""
    print("🤖 Testing query processing...")
    
    query_data = {
        "dataset": "transactions",
        "question": "What is the total spend per merchant? Show top 5.",
        "role_mode": "analyst",
        "max_rows": 100,
        "settings": {
            "currency": "USD",
            "timezone": "America/New_York",
            "pii_masking": "none"
        }
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/ask",
            json=query_data,
            timeout=60
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✓ Query processed successfully")
            print(f"   ✓ Answer: {data['answer_text'][:100]}...")
            print(f"   ✓ SQL: {data['sql'][:100]}...")
            print(f"   ✓ Confidence: {data['confidence']}")
            print(f"   ✓ Timing: {data['timing_ms']}ms")
            return True
        else:
            print(f"   ❌ Query processing failed: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Query processing request failed: {e}")
        return False


def test_frontend():
    """Test frontend accessibility"""
    print("🌐 Testing frontend...")
    
    try:
        response = requests.get("http://localhost:3000", timeout=10)
        if response.status_code == 200:
            print("   ✓ Frontend is accessible")
            return True
        else:
            print(f"   ❌ Frontend returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"   ❌ Frontend not accessible: {e}")
        return False


def cleanup():
    """Clean up Docker resources"""
    print("🧹 Cleaning up Docker resources...")
    run_command("docker-compose down -v")
    print("   ✓ Cleanup completed")


def main():
    """Run all Docker tests"""
    print("🚀 Starting Docker-based System Tests for Financial AI Agent")
    print("=" * 70)
    
    tests = [
        ("Docker Setup", test_docker_setup),
        ("Docker Build", test_docker_build),
        ("Service Startup", test_services_start),
        ("API Health", test_api_health),
        ("CSV Upload", test_csv_upload),
        ("Query Processing", test_query_processing),
        ("Frontend", test_frontend)
    ]
    
    passed = 0
    total = len(tests)
    
    try:
        for test_name, test_func in tests:
            print(f"\n📋 Running: {test_name}")
            try:
                if test_func():
                    passed += 1
                    print(f"   ✅ {test_name} PASSED")
                else:
                    print(f"   ❌ {test_name} FAILED")
            except Exception as e:
                print(f"   💥 {test_name} CRASHED: {e}")
    
    finally:
        cleanup()
    
    print("\n" + "=" * 70)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All Docker tests passed! The Financial AI Agent is working correctly.")
        print("\n🌐 Access your application:")
        print("   Frontend: http://localhost:3000")
        print("   API Docs: http://localhost:8000/docs")
        return True
    else:
        print("❌ Some tests failed. Check the logs above for details.")
        return False


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)


