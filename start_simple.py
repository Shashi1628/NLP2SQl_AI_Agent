#!/usr/bin/env python3
"""
Simple startup script that runs the Financial AI Agent without Ollama
This is useful for testing the basic functionality and UI
"""
import asyncio
import uvicorn
import os
import sys
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Mock the Ollama service for testing
class MockModelRuntime:
    """Mock model runtime for testing without Ollama"""
    
    async def generate_tools(self, prompt, stop=None, json_schema=None):
        """Mock tool generation"""
        return '{"intent": "Test query", "entities": ["amount", "merchant"], "constraints": {}, "tool_calls": [{"tool": "build_sql", "input": {"intent": "Test", "entities": [], "constraints": {}}}, {"tool": "run_sql", "input": {"sql": "SELECT merchant, SUM(amount) as total FROM test_transactions GROUP BY merchant LIMIT 5", "dataset": "test_transactions"}}], "expected_output": "List of merchants with totals"}'
    
    async def generate_text(self, prompt, stop=None):
        """Mock text generation"""
        return "Based on the analysis, here are the top merchants by total spend: Amazon ($150.00), Starbucks ($75.00), Netflix ($45.00), Shell ($120.00), and Whole Foods ($200.00). The data shows consistent spending patterns with subscription services and daily purchases."
    
    async def close(self):
        """Mock close"""
        pass

# Patch the model runtime
import services.models.runtime
services.models.runtime.ModelRuntime = lambda config: MockModelRuntime()

# Set environment variables
os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"

def main():
    """Start the application"""
    print("🚀 Starting Financial AI Agent (Simple Mode)")
    print("📝 Note: This runs without Ollama for testing purposes")
    print("🌐 Frontend will be available at: http://localhost:3000")
    print("🔧 API will be available at: http://localhost:8000")
    print("📚 API docs at: http://localhost:8000/docs")
    print("\n⚠️  To use with real AI, install Ollama and run:")
    print("   ollama pull llama3.1:8b-instruct")
    print("   ollama serve")
    print("\n" + "="*60)
    
    try:
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        print("Make sure you have installed the dependencies:")
        print("pip install fastapi uvicorn pydantic duckdb pandas pyarrow matplotlib")

if __name__ == "__main__":
    main()

