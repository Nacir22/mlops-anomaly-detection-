# 🔍 MLOps Anomaly Detection Platform

> Pipeline batch de détection d'anomalies — Airflow · Kubeflow · MLflow · FastAPI · Kubernetes

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![Airflow](https://img.shields.io/badge/Airflow-2.9-red)
![MLflow](https://img.shields.io/badge/MLflow-2.13-orange)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)
![Docker](https://img.shields.io/badge/Docker-✓-blue)
![Kubernetes](https://img.shields.io/badge/Kubernetes-✓-blue)

---

## 📋 Table des matières

1. [Vue d'ensemble](#-vue-densemble)
2. [Architecture](#-architecture)
3. [Stack technologique](#-stack-technologique)
4. [Prérequis](#-prérequis)
5. [Installation](#-installation)
6. [Configuration de l'environnement](#-configuration-de-lenvironnement)
7. [Étapes d'exécution](#-étapes-dexécution)
8. [API Reference](#-api-reference)
9. [Monitoring](#-monitoring)
10. [Structure du projet](#-structure-du-projet)
11. [Tests](#-tests)
12. [Déploiement Kubernetes](#-déploiement-kubernetes)
13. [FAQ](#-faq)

---

## 🎯 Vue d'ensemble

Ce projet implémente une plateforme MLOps complète pour la **détection d'anomalies sur données tabulaires**. Il couvre l'intégralité du cycle de vie ML : ingestion des données, feature engineering, entraînement automatisé, serving en production et monitoring continu avec retraining automatique sur détection de drift.

**Cas d'usage typiques :**
- Détection de fraudes bancaires (transactions)
- Surveillance de capteurs industriels (température, vibration, pression)
- Monitoring d'infrastructure IT (CPU, mémoire, latence)
- Détection de comportements anormaux (e-commerce, cybersécurité)

**Pipeline quotidien automatisé :**
```
Données brutes → Features → Entraînement → Évaluation → Serving → Monitoring → Retraining
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  KUBERNETES CLUSTER                          │
│                                                              │
│  ┌─────────────┐   ┌──────────────┐   ┌─────────────────┐  │
│  │  DATA PLANE │   │   ML PLANE   │   │  SERVING PLANE  │  │
│  │             │   │              │   │                 │  │
│  │  Airflow    │──▶│  Kubeflow    │──▶│  FastAPI        │  │
│  │  (DAG batch)│   │  Pipelines   │   │  /predict       │  │
│  │             │   │              │   │  /predict/batch  │  │
│  │  Feast      │   │  MLflow      │   │                 │  │
│  │  (features) │   │  (registry)  │   │  HPA (2-20 pods)│  │
│  └─────────────┘   └──────────────┘   └─────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  OBSERVABILITY : Prometheus · Grafana · Evidently    │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  STORAGE : PostgreSQL · MinIO/S3 · Redis             │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Stack technologique

| Domaine | Outil | Rôle |
|---|---|---|
| Orchestration data | Apache Airflow 2.9 | DAG batch quotidien |
| Orchestration ML | Kubeflow Pipelines 2.7 | DAG d'entraînement sur K8s |
| Tracking | MLflow 2.13 | Expériences, model registry |
| Serving | FastAPI 0.111 | API REST de prédiction |
| Feature Store | Feast + Redis | Features online/offline |
| Monitoring ML | Evidently AI | Détection de drift |
| Métriques | Prometheus + Grafana | Dashboards et alerting |
| Storage | MinIO + PostgreSQL | Artifacts et metadata |
| Infra | Docker + Kubernetes + Helm | Conteneurisation et déploiement |
| CI/CD | GitHub Actions + ArgoCD | Livraison continue |

---

## ✅ Prérequis

### Logiciels requis

| Outil | Version minimale | Vérification |
|---|---|---|
| Python | 3.11+ | `python --version` |
| Docker | 24.0+ | `docker --version` |
| Docker Compose | 2.20+ | `docker compose version` |
| kubectl | 1.28+ | `kubectl version --client` |
| Helm | 3.13+ | `helm version` |
| Git | 2.40+ | `git --version` |
| Make | 4.0+ | `make --version` |

### Ressources matérielles recommandées

| Ressource | Minimum | Recommandé |
|---|---|---|
| CPU | 4 cœurs | 8 cœurs |
| RAM | 8 Go | 16 Go |
| Disque | 20 Go | 50 Go |

### Comptes et accès

- Un compte **GitHub** avec accès au repository
- Accès à un cluster **Kubernetes** (local via Minikube/Kind, ou cloud EKS/GKE/AKS)
- *(Optionnel)* Compte AWS/GCP/Azure pour le stockage cloud

---

## 📦 Installation

### Étape 1 — Cloner le repository

```bash
git clone https://github.com/your-org/mlops-anomaly-detection.git
cd mlops-anomaly-detection
```

### Étape 2 — Créer l'environnement virtuel Python

```bash
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# ou
.venv\Scripts\activate           # Windows
```

### Étape 3 — Installer les dépendances

```bash
# Dépendances de développement complètes (Airflow, KFP, tests, linting…)
make install

# Ou manuellement :
pip install -r requirements/dev.txt
pre-commit install
```

### Étape 4 — Vérifier l'installation

```bash
make lint   # vérification du code
make test   # tests unitaires
```

---

## ⚙️ Configuration de l'environnement

### Étape 1 — Créer le fichier `.env`

```bash
cp .env.example .env
```

### Étape 2 — Renseigner les variables

Ouvrir `.env` et configurer les variables suivantes :

```bash
# ── POSTGRESQL ────────────────────────────────────────────
POSTGRES_USER=mlops
POSTGRES_PASSWORD=change_me_in_prod
POSTGRES_DB=mlops

# ── MINIO (stockage artifacts) ────────────────────────────
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=change_me_in_prod
MINIO_ENDPOINT=http://minio:9000
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=change_me_in_prod

# ── MLFLOW ────────────────────────────────────────────────
MLFLOW_TRACKING_URI=http://mlflow:5000
MLFLOW_S3_ENDPOINT_URL=http://minio:9000
MLFLOW_EXPERIMENT_NAME=anomaly-detection
MLFLOW_MODEL_NAME=anomaly-detector

# ── AIRFLOW ───────────────────────────────────────────────
AIRFLOW__CORE__FERNET_KEY=           # voir étape 3
AIRFLOW__WEBSERVER__SECRET_KEY=change_me
AIRFLOW_ADMIN_USER=admin
AIRFLOW_ADMIN_PASSWORD=admin

# ── REDIS ─────────────────────────────────────────────────
REDIS_URL=redis://redis:6379/0

# ── API ───────────────────────────────────────────────────
API_PORT=8000
ANOMALY_THRESHOLD=0.75

# ── MONITORING ────────────────────────────────────────────
DRIFT_PSI_THRESHOLD=0.2
ALERT_EMAIL=mlops@company.com
```

### Étape 3 — Générer la clé Fernet pour Airflow

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# Copier la valeur générée dans AIRFLOW__CORE__FERNET_KEY dans .env
```

### Étape 4 — Créer les buckets MinIO

```bash
# Après avoir lancé MinIO (make infra-up), créer les buckets :
python scripts/setup_minio.py
# Buckets créés : mlops-data, mlflow-artifacts, feast-offline
```

---

## 🚀 Étapes d'exécution

### Phase 1 — Démarrage de l'infrastructure

```bash
make infra-up
```

Lance dans l'ordre : PostgreSQL → MinIO → Redis → MLflow → Prometheus → Grafana.

Attendre que tous les services soient healthy (~60 secondes) :

```bash
docker compose -f infra/docker/docker-compose.yml ps
# Tous les services doivent afficher "healthy"
```

**Interfaces disponibles :**

| Service | URL | Identifiants |
|---|---|---|
| MLflow | http://localhost:5000 | — |
| MinIO Console | http://localhost:9001 | minioadmin / minioadmin |
| Grafana | http://localhost:3000 | admin / admin |
| Prometheus | http://localhost:9090 | — |

---

### Phase 2 — Initialisation et démarrage d'Airflow

```bash
# Première fois uniquement : initialise la DB et crée l'utilisateur admin
make airflow-init

# Démarrer Airflow (webserver + scheduler)
make airflow-up
```

**Interface Airflow :** http://localhost:8080 (admin / admin)

Le DAG `anomaly_detection_pipeline` apparaît dans la liste. Il est **pausé par défaut** — l'activer manuellement lors du premier run.

---

### Phase 3 — Préparation des données initiales

```bash
# Uploader le dataset de référence dans MinIO
python scripts/upload_data.py \
  --path data/raw/features.parquet \
  --bucket mlops-data \
  --key raw/features.parquet
```

Le fichier doit être un **Parquet ou CSV avec colonnes numériques**.
Exemple de structure attendue :

```
entity_id | feature_1 | feature_2 | feature_3 | timestamp
user_001  |   0.12    |   3.45    |  -1.23    | 2024-01-01
user_002  |   5.67    |   0.89    |   2.34    | 2024-01-01
```

---

### Phase 4 — Premier entraînement

```bash
# Via CLI Airflow
airflow dags trigger anomaly_detection_pipeline

# Ou via l'interface web : bouton ▶ "Trigger DAG"
```

**Progression des tâches dans l'ordre :**

```
ingestion.extract_raw_data              ✅ ~30s
       ↓
feature_engineering.compute_features   ✅ ~60s
       ↓
feature_engineering.store_to_feast     ✅ ~20s
       ↓
training.trigger_kubeflow_pipeline     ✅ ~5-10min
       ↓
evaluation.evaluate_model              ✅ ~30s
       ↓
evaluation.check_data_drift            ✅ ~30s
       ↓
promote_to_production                  ✅ ~10s
```

Suivre la progression sur http://localhost:8080 → DAG `anomaly_detection_pipeline` → Graph View.

---

### Phase 5 — Vérification du modèle dans MLflow

```bash
python -c "
import mlflow
client = mlflow.MlflowClient('http://localhost:5000')
versions = client.get_latest_versions('anomaly-detector', stages=['Production'])
print(f'Modèle en production : version {versions[0].version}')
"
```

Sur http://localhost:5000 → **Models** → `anomaly-detector` → stage `Production`.

---

### Phase 6 — Démarrage de l'API

```bash
make api-up
```

Vérification :

```bash
curl http://localhost:8000/health
# → {"status": "ok", "model_loaded": true}
```

Documentation interactive : http://localhost:8000/docs

---

### Phase 7 — Prédictions

**Prédiction unitaire :**

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"entity_id": "user_42", "features": [0.12, 3.45, -1.23, 0.98]}'
```

Réponse :
```json
{
  "entity_id": "user_42",
  "anomaly_score": 0.87,
  "is_anomaly": true,
  "threshold": 0.75
}
```

**Prédiction batch :**

```bash
curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{
    "records": [
      {"entity_id": "u1", "features": [0.1, 0.5, 1.2, 3.3]},
      {"entity_id": "u2", "features": [9.8, 7.6, 8.1, 9.2]},
      {"entity_id": "u3", "features": [0.2, 0.3, 0.1, 0.4]}
    ]
  }'
```

Réponse :
```json
{
  "total": 3,
  "anomalies": 1,
  "results": [...]
}
```

---

### Phase 8 — Exécution automatique quotidienne

À partir de là, **tout tourne automatiquement**. Le DAG Airflow se déclenche chaque jour à 6h00 :

```
Chaque jour à 6h00 :
  1. Extraction des nouvelles données
  2. Calcul des features
  3. Entraînement si drift détecté (PSI > 0.2)
  4. Promotion automatique si métriques OK
  5. Remplacement du modèle en production
```

Pour modifier la fréquence, éditer `dags/anomaly_detection_dag.py` :
```python
schedule_interval="0 6 * * *"    # quotidien à 6h
schedule_interval="0 */6 * * *"  # toutes les 6 heures
schedule_interval="@hourly"      # toutes les heures
```

---

## 📡 API Reference

| Endpoint | Méthode | Description |
|---|---|---|
| `/health` | GET | Statut du service et du modèle |
| `/predict` | POST | Prédiction unitaire synchrone |
| `/predict/batch` | POST | Prédiction sur liste d'entités |
| `/metrics` | GET | Métriques Prometheus |
| `/docs` | GET | Documentation Swagger interactive |

**Interprétation du score d'anomalie :**

| Score | Interprétation |
|---|---|
| 0.00 – 0.50 | Normal |
| 0.50 – 0.75 | Suspect |
| 0.75 – 1.00 | Anomalie confirmée |

---

## 📊 Monitoring

### Grafana — Dashboards disponibles

| Dashboard | Description |
|---|---|
| API Performance | Latence P50/P95/P99, throughput, taux d'erreurs |
| Model Monitoring | Taux d'anomalies, distribution des scores |
| Data Drift | Évolution PSI par feature, alertes drift |
| Infrastructure | CPU, mémoire, réseau des pods K8s |

Accès : http://localhost:3000 (admin / admin)

### Alertes configurées

- **Drift PSI > 0.2** → retraining automatique déclenché
- **Latence P99 > 500ms** → alerte email
- **Taux d'erreurs API > 1%** → alerte email
- **Taux d'anomalies > 10%** → alerte email

---

## 📁 Structure du projet

```
mlops-anomaly-detection/
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml              # CI/CD : test → build → deploy
│
├── dags/
│   └── anomaly_detection_dag.py   # DAG Airflow (pipeline quotidien)
│
├── pipelines/
│   └── train_pipeline.py          # DAG Kubeflow (entraînement K8s)
│
├── src/
│   ├── api/
│   │   └── main.py                # FastAPI : endpoints de prédiction
│   └── monitoring/
│       └── drift.py               # Evidently : détection de drift
│
├── infra/
│   └── docker/
│       ├── docker-compose.yml     # Stack local complet
│       └── Dockerfile.api         # Image production FastAPI
│
├── tests/
│   └── unit/
│       └── test_api.py            # Tests pytest des endpoints
│
├── requirements/
│   ├── api.txt                    # Dépendances production
│   └── dev.txt                    # Dépendances développement
│
├── .env.example                   # Template variables d'environnement
├── Makefile                       # Commandes du projet
├── pyproject.toml                 # Config ruff, mypy, pytest
└── README.md
```

---

## 🧪 Tests

```bash
# Tests unitaires
make test

# Tests avec rapport de couverture
pytest tests/unit/ --cov=src --cov-report=html
open htmlcov/index.html

# Tests d'intégration (nécessite Docker)
make test-integration

# Lint + type check
make lint
```

---

## ☸️ Déploiement Kubernetes

```bash
# 1. Compiler le pipeline Kubeflow
make pipeline-compile

# 2. Déployer sur le cluster avec Helm
helm upgrade --install anomaly-detection infra/helm/anomaly-detection/ \
  --namespace mlops \
  --create-namespace \
  --set image.tag=latest \
  --set mlflow.trackingUri=http://mlflow:5000

# 3. Vérifier le déploiement
kubectl get pods -n mlops
kubectl logs -f deployment/anomaly-api -n mlops
```

---

## ❓ FAQ

**Le modèle ne se charge pas au démarrage de l'API ?**
```bash
curl http://localhost:5000/api/2.0/mlflow/registered-models/get?name=anomaly-detector
# Vérifier qu'un modèle est en stage Production
```

**Le DAG Airflow ne se déclenche pas ?**
```bash
docker compose logs airflow-scheduler | tail -20
# Vérifier que le DAG est activé (toggle ON dans l'interface)
```

**Comment réinitialiser complètement l'environnement ?**
```bash
make infra-down   # arrête et supprime tous les volumes
make infra-up     # repart de zéro
make airflow-init
```

**Comment changer le modèle de détection ?**
Modifier `pipelines/train_pipeline.py`, fonction `train()`. Remplacer `IsolationForest` par `LocalOutlierFactor`, `OneClassSVM`, ou un Autoencoder PyTorch selon le cas d'usage.

---

## 📄 Licence

MIT — voir [LICENSE](LICENSE)
