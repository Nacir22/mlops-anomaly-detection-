"""
DAG principal — Anomaly Detection Pipeline
Fréquence : quotidienne (ou horaire selon le cas d'usage)
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup

default_args = {
    "owner": "mlops-team",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
    "email_on_failure": True,
    "email": ["mlops@company.com"],
}

with DAG(
    dag_id="anomaly_detection_pipeline",
    default_args=default_args,
    description="Pipeline batch de détection d'anomalies",
    schedule_interval="0 6 * * *",  # Tous les jours à 6h
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["mlops", "anomaly-detection"],
) as dag:

    # ── 1. INGESTION ─────────────────────────────────────────────
    with TaskGroup("ingestion") as tg_ingestion:
        extract_raw = PythonOperator(
            task_id="extract_raw_data",
            python_callable=lambda: print("extract raw data"),
        )

    # ── 2. FEATURE ENGINEERING ───────────────────────────────────
    with TaskGroup("feature_engineering") as tg_features:
        compute_features = PythonOperator(
            task_id="compute_features",
            python_callable=lambda: print("compute features"),
        )
        store_features = PythonOperator(
            task_id="store_to_feast",
            python_callable=lambda: print("store to feast"),
        )
        compute_features >> store_features

    # ── 3. TRAINING (via Kubeflow) ────────────────────────────────
    with TaskGroup("training") as tg_training:
        trigger_kubeflow = BashOperator(
            task_id="trigger_kubeflow_pipeline",
            bash_command="python scripts/trigger_kfp.py --pipeline anomaly-training",
        )

    # ── 4. EVALUATION ─────────────────────────────────────────────
    with TaskGroup("evaluation") as tg_eval:
        evaluate_model = PythonOperator(
            task_id="evaluate_model",
            python_callable=lambda: print("evaluate model"),
        )
        check_drift = PythonOperator(
            task_id="check_data_drift",
            python_callable=lambda: print("check drift"),
        )

    # ── 5. PROMOTION ──────────────────────────────────────────────
    promote_model = PythonOperator(
        task_id="promote_to_production",
        python_callable=lambda: print("promote model"),
    )

    # ── ORCHESTRATION ─────────────────────────────────────────────
    tg_ingestion >> tg_features >> tg_training >> tg_eval >> promote_model
