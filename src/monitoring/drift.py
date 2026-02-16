"""
Monitoring — Data & Model Drift avec Evidently AI
Appelé depuis le DAG Airflow (task: check_data_drift)
"""
import pandas as pd
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset, DataQualityPreset
from evidently.metrics import ColumnDriftMetric
import logging, json
from pathlib import Path

logger = logging.getLogger(__name__)
DRIFT_THRESHOLD = 0.2  # PSI threshold


def check_drift(
    reference_path: str,
    current_path: str,
    report_output: str = "reports/drift_report.html",
) -> dict:
    """
    Compare la distribution des features actuelles vs référence.
    Retourne un dict avec le statut de drift.
    """
    reference = pd.read_parquet(reference_path)
    current = pd.read_parquet(current_path)

    report = Report(metrics=[
        DataDriftPreset(),
        DataQualityPreset(),
    ])
    report.run(reference_data=reference, current_data=current)

    Path(report_output).parent.mkdir(parents=True, exist_ok=True)
    report.save_html(report_output)

    result = report.as_dict()
    drift_detected = result["metrics"][0]["result"]["dataset_drift"]
    drift_share   = result["metrics"][0]["result"]["share_of_drifted_columns"]

    logger.info(f"Drift detected: {drift_detected} | Share: {drift_share:.2%}")

    if drift_detected:
        logger.warning(
            f"⚠️  Data drift détecté ({drift_share:.0%} des colonnes). "
            f"Retraining recommandé."
        )

    return {
        "drift_detected": drift_detected,
        "drift_share": drift_share,
        "report_path": report_output,
    }


def should_retrain(drift_result: dict) -> bool:
    """Décide si un retraining doit être déclenché."""
    return drift_result["drift_share"] > DRIFT_THRESHOLD
