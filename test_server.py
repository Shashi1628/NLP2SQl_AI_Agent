#!/usr/bin/env python3
"""
Minimal test server to verify the Financial AI Agent works
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="Financial AI Agent Test")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "model_available": True,
        "data_engine_ready": True
    }

@app.get("/api/datasets")
async def list_datasets():
    return [
        {
            "name": "test_transactions",
            "row_count": 40,
            "last_modified": "2024-01-01T00:00:00Z",
            "columns": ["date", "amount", "merchant", "category"]
        }
    ]

@app.post("/api/ingest")
async def ingest_csv():
    return {
        "dataset": "test_transactions",
        "row_count": 40,
        "columns": ["date", "amount", "merchant", "category"],
        "detected_money_cols": ["amount"],
        "date_cols": ["date"],
        "profile": {"columns": {}}
    }

@app.post("/api/ask")
async def ask_question():
    return {
        "answer_text": "Based on the analysis, here are the top merchants by total spend: Amazon ($150.00), Starbucks ($75.00), Netflix ($45.00), Shell ($120.00), and Whole Foods ($200.00). The data shows consistent spending patterns with subscription services and daily purchases.",
        "sql": "SELECT merchant, SUM(amount) as total_spend FROM test_transactions GROUP BY merchant ORDER BY total_spend DESC LIMIT 5",
        "preview": [
            {"merchant": "Amazon", "total_spend": -150.00},
            {"merchant": "Starbucks", "total_spend": -75.00},
            {"merchant": "Netflix", "total_spend": -45.00}
        ],
        "row_count": 3,
        "validations": [
            {"name": "non_null_amount", "passed": True, "detail": "No null amounts found"},
            {"name": "sign_sanity", "passed": True, "detail": "Sign sanity check passed"}
        ],
        "confidence": 0.95,
        "timing_ms": 850,
        "assets": {},
        "explain": {
            "tables": ["test_transactions"],
            "columns": ["merchant", "amount"]
        }
    }

if __name__ == "__main__":
    print("🚀 Starting Financial AI Agent Test Server")
    print("🌐 API will be available at: http://localhost:8002")
    print("📚 Test endpoints:")
    print("   GET  /api/health")
    print("   GET  /api/datasets")
    print("   POST /api/ingest")
    print("   POST /api/ask")
    print("\n" + "="*50)
    
    uvicorn.run(app, host="127.0.0.1", port=8002, log_level="info")

