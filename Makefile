.PHONY: help infra-up infra-down airflow-up api-up test lint clean

COMPOSE = docker compose -f infra/docker/docker-compose.yml

help:  ## Affiche cette aide
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── INFRASTRUCTURE ───────────────────────────────────────────────

infra-up:  ## Lance PostgreSQL, MinIO, Redis, MLflow, Prometheus, Grafana
	$(COMPOSE) up -d postgres minio redis mlflow prometheus grafana
	@echo "✅ Infrastructure démarrée"
	@echo "   MLflow  → http://localhost:5000"
	@echo "   MinIO   → http://localhost:9001"
	@echo "   Grafana → http://localhost:3000"

infra-down:  ## Arrête toute l'infrastructure
	$(COMPOSE) down -v

airflow-up:  ## Lance Airflow (webserver + scheduler)
	$(COMPOSE) up -d airflow-webserver airflow-scheduler
	@echo "✅ Airflow → http://localhost:8080 (admin/admin)"

airflow-init:  ## Initialise la DB Airflow et crée l'admin
	$(COMPOSE) run --rm airflow-webserver airflow db init
	$(COMPOSE) run --rm airflow-webserver airflow users create \
		--username admin --password admin \
		--firstname Admin --lastname User \
		--role Admin --email admin@example.com

api-up:  ## Lance l'API FastAPI
	$(COMPOSE) up -d api
	@echo "✅ API → http://localhost:8000/docs"

all-up: infra-up airflow-up api-up  ## Lance tout le stack

# ── DÉVELOPPEMENT ────────────────────────────────────────────────

install:  ## Installe les dépendances de développement
	pip install -r requirements/dev.txt
	pre-commit install

lint:  ## Lint + type check
	ruff check src/ dags/ pipelines/
	mypy src/api/

format:  ## Formate le code
	ruff format src/ dags/ pipelines/

test:  ## Lance les tests unitaires
	pytest tests/unit/ -v --cov=src --cov-report=term-missing

test-integration:  ## Lance les tests d'intégration (nécessite Docker)
	pytest tests/integration/ -v

# ── KUBEFLOW ────────────────────────────────────────────────────

pipeline-compile:  ## Compile le pipeline Kubeflow en YAML
	python -c "from kfp import compiler; from pipelines.train_pipeline import anomaly_training_pipeline; compiler.Compiler().compile(anomaly_training_pipeline, 'pipeline.yaml')"

pipeline-run:  ## Déclenche le pipeline manuellement
	python scripts/trigger_kfp.py --pipeline anomaly-training

# ── NETTOYAGE ───────────────────────────────────────────────────

clean:  ## Supprime les fichiers temporaires
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	rm -rf .coverage coverage.xml reports/
