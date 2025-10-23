#!/usr/bin/env python3
"""
Basic system test that verifies the core components work without heavy dependencies
"""
import sys
import os
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        from services.models.config import Config
        print("   ✓ Config module imported")
        
        from services.pii import PIIEngine
        print("   ✓ PII engine imported")
        
        from services.nlp import PromptTemplates
        print("   ✓ NLP templates imported")
        
        return True
    except ImportError as e:
        print(f"   ❌ Import failed: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("📋 Testing configuration...")
    
    try:
        from services.models.config import Config
        config = Config()
        
        assert config.model.runtime == "ollama"
        assert config.model.name == "llama3.1:8b-instruct"
        assert config.data.backend == "duckdb"
        assert config.data.currency == "USD"
        
        print("   ✓ Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"   ❌ Configuration test failed: {e}")
        return False

def test_pii_engine():
    """Test PII engine functionality"""
    print("🔒 Testing PII engine...")
    
    try:
        from services.pii import PIIEngine
        import asyncio
        
        async def test_pii():
            engine = PIIEngine()
            
            # Test data
            test_data = [
                {"email": "user@example.com", "phone": "555-123-4567", "amount": 100}
            ]
            
            # Test masking
            masked = await engine.mask_data(test_data, policy="last4")
            assert len(masked) == 1
            assert "user@example.com" not in masked[0]["email"]
            
            # Test detection
            detected = engine.detect_pii("Contact us at user@example.com or call 555-123-4567")
            assert "email" in detected
            assert "phone" in detected
            
            return True
        
        result = asyncio.run(test_pii())
        if result:
            print("   ✓ PII engine working correctly")
            return True
        else:
            print("   ❌ PII engine test failed")
            return False
            
    except Exception as e:
        print(f"   ❌ PII engine test failed: {e}")
        return False

def test_prompt_templates():
    """Test prompt templates"""
    print("💬 Testing prompt templates...")
    
    try:
        from services.nlp import PromptTemplates
        
        prompts = PromptTemplates()
        
        # Test planning prompt
        planning_prompt = prompts.get_planning_prompt(
            question="Test question",
            dataset="test_dataset",
            schema={"columns": []},
            role_mode="analyst"
        )
        
        assert "Test question" in planning_prompt
        assert "test_dataset" in planning_prompt
        
        # Test answer prompt
        answer_prompt = prompts.get_answer_prompt(
            question="Test question",
            sql="SELECT * FROM test",
            preview_rows=[{"amount": 100}],
            row_count=1,
            validations={}
        )
        
        assert "Test question" in answer_prompt
        assert "SELECT * FROM test" in answer_prompt
        
        print("   ✓ Prompt templates working correctly")
        return True
        
    except Exception as e:
        print(f"   ❌ Prompt templates test failed: {e}")
        return False

def test_file_structure():
    """Test that all required files exist"""
    print("📁 Testing file structure...")
    
    required_files = [
        "main.py",
        "config.yaml",
        "docker-compose.yml",
        "Dockerfile.api",
        "Dockerfile.frontend",
        "requirements.txt",
        "Makefile",
        "README.md",
        "services/__init__.py",
        "services/models/__init__.py",
        "services/models/config.py",
        "services/models/runtime.py",
        "services/data_engine.py",
        "services/tools.py",
        "services/agent.py",
        "services/validate.py",
        "services/charts.py",
        "services/pii.py",
        "services/nlp.py",
        "api/__init__.py",
        "api/health.py",
        "api/ingestion.py",
        "api/query.py",
        "frontend/package.json",
        "frontend/src/App.tsx",
        "frontend/src/main.tsx",
        "sample_data/transactions.csv"
    ]
    
    missing_files = []
    for file_path in required_files:
        if not os.path.exists(file_path):
            missing_files.append(file_path)
    
    if missing_files:
        print(f"   ❌ Missing files: {missing_files}")
        return False
    else:
        print(f"   ✓ All {len(required_files)} required files present")
        return True

def main():
    """Run all tests"""
    print("🚀 Starting Basic System Tests for Financial AI Agent")
    print("=" * 60)
    
    tests = [
        test_file_structure,
        test_imports,
        test_config,
        test_pii_engine,
        test_prompt_templates
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            print()
        except Exception as e:
            print(f"   ❌ Test {test.__name__} crashed: {e}")
            print()
    
    print("=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All basic tests passed! The system structure is correct.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Start with Docker: docker-compose up")
        print("3. Access the app at: http://localhost:3000")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


