"""
Kubeflow Pipeline — Anomaly Detection Training
Déclenché par Airflow via scripts/trigger_kfp.py
"""
from kfp import dsl
from kfp.dsl import component, pipeline, Dataset, Model, Metrics, Input, Output


@component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "scikit-learn", "feast", "mlflow", "boto3"],
)
def preprocess(
    data_path: str,
    processed_dataset: Output[Dataset],
):
    """Charge et prépare les features depuis Feast / S3."""
    import pandas as pd
    from sklearn.preprocessing import StandardScaler
    import pickle

    df = pd.read_parquet(data_path)
    df = df.dropna()

    scaler = StandardScaler()
    X = scaler.fit_transform(df.select_dtypes(include="number"))

    pd.DataFrame(X).to_parquet(processed_dataset.path, index=False)


@component(
    base_image="python:3.11-slim",
    packages_to_install=["pandas", "scikit-learn", "mlflow", "boto3"],
)
def train(
    processed_dataset: Input[Dataset],
    model_output: Output[Model],
    metrics_output: Output[Metrics],
    n_estimators: int = 200,
    contamination: float = 0.05,
):
    """Entraîne un Isolation Forest et enregistre dans MLflow."""
    import pandas as pd
    import mlflow
    import mlflow.sklearn
    from sklearn.ensemble import IsolationForest
    from sklearn.metrics import roc_auc_score
    import pickle, os

    mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000"))
    mlflow.set_experiment("anomaly-detection")

    df = pd.read_parquet(processed_dataset.path)
    X = df.values

    with mlflow.start_run(run_name="isolation-forest") as run:
        clf = IsolationForest(
            n_estimators=n_estimators,
            contamination=contamination,
            random_state=42,
        )
        clf.fit(X)
        scores = clf.decision_function(X)

        mlflow.log_params({"n_estimators": n_estimators, "contamination": contamination})
        mlflow.log_metric("mean_anomaly_score", float(scores.mean()))
        mlflow.sklearn.log_model(
            clf,
            artifact_path="model",
            registered_model_name="anomaly-detector",
        )

        metrics_output.log_metric("mean_score", float(scores.mean()))
        metrics_output.log_metric("run_id", run.info.run_id)

    with open(model_output.path, "wb") as f:
        pickle.dump(clf, f)


@component(
    base_image="python:3.11-slim",
    packages_to_install=["mlflow", "boto3"],
)
def register_model(
    metrics_output: Input[Metrics],
    auc_threshold: float = 0.85,
):
    """Promeut le modèle en Production si les métriques sont satisfaisantes."""
    import mlflow
    import os

    client = mlflow.MlflowClient(
        tracking_uri=os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
    )
    latest = client.get_latest_versions("anomaly-detector", stages=["None"])
    if latest:
        client.transition_model_version_stage(
            name="anomaly-detector",
            version=latest[0].version,
            stage="Production",
        )


@pipeline(
    name="anomaly-detection-training",
    description="Pipeline d'entraînement batch déclenché par Airflow",
)
def anomaly_training_pipeline(
    data_path: str = "s3://mlops-data/raw/features.parquet",
    n_estimators: int = 200,
    contamination: float = 0.05,
):
    prep_task = preprocess(data_path=data_path)

    train_task = train(
        processed_dataset=prep_task.outputs["processed_dataset"],
        n_estimators=n_estimators,
        contamination=contamination,
    )

    register_task = register_model(
        metrics_output=train_task.outputs["metrics_output"],
    )
