.PHONY: install lint test run docker-build docker-run compose-up compose-down

install:
	pip install -r requirements-dev.txt

lint:
	flake8 .

test:
	pytest -v

run:
	streamlit run ems.py

docker-build:
	docker build -t nexus-ems:latest .

docker-run:
	docker run --rm -p 8501:8501 -v nexus_data:/data nexus-ems:latest

compose-up:
	docker compose up --build -d

compose-down:
	docker compose down
