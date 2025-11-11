.PHONY: install run dev test clean docker-build docker-up docker-down

install:
	pip install -r requirements.txt

run:
	python run.py

dev:
	uvicorn app.main:app --reload --port 8000

test:
	pytest tests/ -v

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.db" -delete

docker-build:
	docker build -t url-shortener-backend .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f api

format:
	black app/
	isort app/

lint:
	flake8 app/
	mypy app/

