#!/usr/bin/env python3
import uvicorn
import os

if __name__ == "__main__":
    os.environ["OLLAMA_BASE_URL"] = "http://localhost:11434"
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
