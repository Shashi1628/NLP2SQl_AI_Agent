# Financial AI Agent

## Overview
The Financial AI Agent is a local-first AI chatbot for financial data analysis. It allows users to query financial and transactional CSV data using plain English, automatically translating queries into optimized SQL, executing them against DuckDB, and returning both textual answers and visualizations. The system is built with a React + TailwindCSS frontend, a FastAPI backend, and integrates Ollama-powered local LLMs for natural language understanding. Key design goals are local-only execution, enterprise-grade security, PII masking, and an agentic planning–execution–verification loop for reliable insights.

---

## Project Architecture


### High-Level Structure
```
Financial AI Agent
├─ 🎨 Frontend (React + Vite + TailwindCSS + shadcn/ui)
│  ├─ components/
│  │  ├─ ui/              # Base UI elements
│  │  ├─ AnswerPanel      # Query responses
│  │  ├─ ChartPanel       # Charts and graphs
│  │  ├─ SQLPanel         # Generated SQL queries
│  │  └─ SourcesPanel     # Data sources
│  ├─ pages/              # Main views
│  ├─ lib/                # API clients and utilities
│  ├─ hooks/              # Custom React hooks
│  └─ App.tsx             # Root component
│
├─ ⚡ Backend (FastAPI + DuckDB + Ollama)
│  ├─ api/                # REST API endpoints
│  ├─ services/
│  │  ├─ agent.py         # Planner → Executor → Verifier loop
│  │  ├─ data_engine.py   # CSV → Arrow → DuckDB pipeline
│  │  ├─ nlp.py           # English → SQL translation
│  │  └─ charts.py        # Chart generation
│  └─ data/               # Local storage
│
└─ 🛠️ Infrastructure
   ├─ docker-compose.yml  # Orchestration
   ├─ config.yaml         # Model + database config
   └─ Makefile            # Setup, linting, automation
```

## Tech Stack

Frontend
- React 18 + TypeScript
- Vite (build tooling)
- TailwindCSS (utility-first CSS)
- shadcn/ui (component library)
- React Router (routing)
- Axios (API client)

Backend
- FastAPI (Python framework)
- DuckDB (analytical SQL database)
- Pandas (data manipulation)
- Ollama (local LLM runtime)
- Matplotlib / Plotly (charting)

---

## Setup & Installation

Prerequisites
- Node.js 18+
- Python 3.10+
- Docker + Docker Compose
- NVIDIA GPU with CUDA (optional; CPU fallback supported)
- 8GB+ RAM recommended

Development Setup

Frontend
1) cd frontend
2) npm install
3) npm run dev

Backend
1) python -m venv venv
2) source venv/bin/activate   (on Windows: venv\Scripts\activate)
3) pip install -r requirements.txt
4) uvicorn main:app --reload --port 8000

Environment Configuration
- frontend/.env
  VITE_API_URL=http://localhost:8000
- backend/config.yaml
  model:
    runtime: ollama
    name: llama3.1:8b-instruct

Docker (optional)
- make up
- docker-compose up -d

---

## Core Features

1) Natural Language Query Processing
   - English → SQL translation
   - Context-aware interpretation
   - Financial domain optimization

2) Data Analysis
   - One-shot CSV ingestion
   - DuckDB analytical queries
   - Real-time execution with previews

3) Visualization
   - Bar, line, pie, scatter charts
   - Interactive exploration
   - Base64 PNG export

4) Security & Privacy
   - Local-only execution (no external calls)
   - PII masking options (none, last4, hash)
   - SQL allowlist enforcing SELECT-only queries
   - Built-in rate limiting

---

## Example Queries

- What is the total revenue for Q2 2024?
- Show monthly expenses by category as a pie chart.
- Find recurring subscriptions over $20/month.
- Cash-in vs cash-out by channel for the last 90 days.

---

## API Reference

Data Ingestion
- POST /api/ingest  (Upload and process CSV)
  Body (multipart/form-data):
    file: <csv_file>
    dataset_name: "transactions"

Query Execution
- POST /api/ask  (Execute natural language queries)
  JSON body:
    {
      "dataset": "transactions",
      "question": "What is the total spend per merchant?",
      "options": {
        "visualize": true,
        "mask_pii": true
      }
    }

Example Response
{
  "answer_text": "Top 10 merchants by spend",
  "sql": "SELECT merchant, SUM(amount) AS total FROM transactions GROUP BY merchant ORDER BY total DESC LIMIT 10;",
  "preview": [{"merchant": "Amazon", "total": 1000}],
  "row_count": 150,
  "confidence": 0.95,
  "assets": {"chart_png": "base64_encoded_image"}
}

---

## Financial Intelligence

Built-in Validations
- Null Amount Check
- Sign Sanity (credit/debit)
- Date Range Continuity
- Outlier Detection
- Cross-query Consistency

Supported Analysis
- Profit & Loss Statements
- Cash Flow Analysis
- Spending Pattern Detection
- Subscription Tracking
- Variance Analysis

Security & Privacy (Summary)
- PII Masking: none | last4 | hash
- Local Only: no outbound connections
- SQL Allowlist: SELECT-only
- Rate Limiting: request throttling built in

---

## Development Guidelines

Frontend
- TypeScript, ESLint, Prettier

Backend
- Python type hints, Black, isort, Ruff

Testing
- pytest (backend), npm test (frontend)

CI/CD
- Makefile targets and Docker automation

---

## Troubleshooting

- Model not loading → Verify Ollama installation and GPU drivers
- CSV upload fails → Validate CSV format (<100MB) and column headers
- Slow performance → Use a smaller model (e.g., 7B), reduce dataset size, check nvidia-smi

Logs
- docker-compose logs -f
- docker-compose logs -f api
- docker-compose logs -f frontend

---

## Contributing

1) Fork repository
2) Create a feature branch
3) Add tests & run linters
4) Open a pull request


