.PHONY: setup dev lint test docker up down clean

setup:
	@echo "Setting up development environment..."
	pip install -r requirements.txt
	cd frontend && npm install
	@echo "Setup complete!"

dev:
	@echo "Starting development servers..."
	uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
	cd frontend && npm run dev

lint:
	@echo "Running linters..."
	ruff check .
	black --check .
	mypy .
	cd frontend && npm run lint

test:
	@echo "Running tests..."
	pytest tests/ -v
	cd frontend && npm run test

docker:
	@echo "Building Docker images..."
	docker-compose build

up:
	@echo "Starting services with Docker Compose..."
	docker-compose up -d
	@echo "Services started! API: http://localhost:8000, Frontend: http://localhost:3000"

down:
	@echo "Stopping services..."
	docker-compose down -v

clean:
	@echo "Cleaning up..."
	docker-compose down -v --rmi all
	docker system prune -f
	rm -rf data/*.duckdb data/*.json


