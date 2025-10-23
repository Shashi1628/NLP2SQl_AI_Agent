# Financial AI Agent - Quick Start Guide

## 🚀 Get Started in 3 Steps

### 1. Start the System
```bash
# Clone and navigate to the project
cd NLP_Chatbot

# Start all services with Docker
docker-compose up -d

# Wait for services to be ready (about 2-3 minutes)
```

### 2. Access the Application
- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/health

### 3. Upload Data and Ask Questions
1. Go to http://localhost:3000
2. Upload `sample_data/transactions.csv`
3. Try these example queries:
   - "What is the total spend per merchant? Show top 10 with a bar chart."
   - "Show monthly P&L with variance vs previous month."
   - "Find recurring subscriptions over $20/month."
   - "Cash-in vs cash-out by channel for the last 90 days."

## 🛠️ Development Commands

```bash
# Install dependencies locally
make setup

# Run tests
make test

# Run linting
make lint

# Start development servers
make dev

# Stop all services
make down
```

## 📊 What You Get

- **Local GPU AI**: Ollama with llama3.1:8b-instruct
- **One-shot Analysis**: Full CSV context in every query
- **Financial Intelligence**: Built-in P&L, cash flow, and validation
- **Modern UI**: React with Tailwind CSS
- **Enterprise Ready**: Comprehensive testing and security

## 🔧 Configuration

Edit `config.yaml` to customize:
- Model settings (temperature, quantization)
- Data processing (timezone, currency)
- Security (PII masking, network access)
- Performance (caching, row limits)

## 📈 Example Queries

### Financial Reporting
- "Generate monthly P&L statement for Q2 2024"
- "Show year-over-year revenue growth by quarter"
- "Calculate gross margin by product category"

### Spending Analysis
- "Top 10 merchants by total spend this year"
- "Average transaction size by day of week"
- "Spending patterns by geographic location"

### Cash Flow
- "Daily cash flow for the last 30 days"
- "Identify unusual spending spikes"
- "Monthly subscription costs breakdown"

### Operational Insights
- "Transaction volume by hour of day"
- "Success rate by payment channel"
- "Customer lifetime value analysis"

## 🚨 Troubleshooting

### Services Won't Start
```bash
# Check Docker status
docker-compose ps

# View logs
docker-compose logs

# Restart services
docker-compose restart
```

### Model Issues
```bash
# Check Ollama status
docker-compose logs model

# Pull model manually
docker exec -it financial-ai-model ollama pull llama3.1:8b-instruct
```

### Performance Issues
- Reduce `max_rows_returned` in config.yaml
- Use smaller model (7b instead of 8b)
- Check GPU availability with `nvidia-smi`

## 📚 Next Steps

1. **Customize Models**: Try different Ollama models
2. **Add Data Sources**: Connect to databases or APIs
3. **Extend Analysis**: Add custom financial metrics
4. **Scale Up**: Deploy to production with proper security

## 🆘 Need Help?

- Check the full [README.md](README.md) for detailed documentation
- Review API docs at http://localhost:8000/docs
- Run `python test_basic.py` to verify system health
- Create an issue on GitHub for bugs or feature requests

---

**Happy Analyzing! 🎉**


