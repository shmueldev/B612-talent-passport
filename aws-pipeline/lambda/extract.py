"""
B612 Talent Passport Analytics — Lambda Extract
------------------------------------------------
Extrae las tablas necesarias del PostgreSQL B612 (VPS) y las sube
a S3 en formato CSV particionado por fecha.

Idempotencia: si s3://bucket/raw/_control/date=YYYY-MM-DD/.completed
ya existe, retorna status='skipped' sin tocar la BD.

Driver: pg8000 (Python puro, sin compilación nativa).
"""
import os
import io
import csv
import json
import logging
from datetime import datetime, timezone

import boto3
import pg8000.native as pg8000

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# ─── Tablas a extraer ─────────────────────────────────────────
# Solo columnas necesarias para los KPIs definidos en el catálogo.
TABLES = {
    # Dimensiones de persona y organización
    "users": """
        SELECT id, first_name, last_name, email,
               gender, status, role, campus_id
        FROM users
    """,
    "coders": "SELECT user_id, cohort_id, clan_id FROM coders",
    "campuses": "SELECT id, name FROM campuses",
    "cohorts": "SELECT id, campus_id, name FROM cohorts",
    "clans": "SELECT id, cohort_id, name FROM clans",
    "cells": "SELECT id, clan_id, name FROM cells",
    "clan_tl": "SELECT id, clan_id, user_id, tl_type FROM clan_tl",
    # Scrum / sprints / rotación
    "sprints": """
        SELECT id, clan_id, number, start_date, end_date, status
        FROM sprints
    """,
    "cell_assignments": """
        SELECT id, sprint_id, cell_id, coder_id, role_in_cell, status
        FROM cell_assignments
    """,
    "projects": "SELECT id, sprint_id, cell_id, name FROM projects",
    "backlogs": "SELECT id, project_id FROM backlogs",
    "user_stories": """
        SELECT id, backlog_id, board_id, kanban_status,
               assignee_coder_id, estimate, priority
        FROM user_stories
    """,
    "ceremonies": """
        SELECT id, project_id, ceremony_type, date, status
        FROM ceremonies
    """,
    # Evaluaciones
    "evaluation_criteria": "SELECT id, name, scope, active FROM evaluation_criteria",
    "evaluations": """
        SELECT id, ceremony_type, evaluator_user_id,
               project_id, user_id, weight, eval_type
        FROM evaluations
    """,
    "evaluation_scores": """
        SELECT id, evaluation_id, criterion_id, score, comment
        FROM evaluation_scores
    """,
    # Gamificación
    "roses": "SELECT id, sprint_id, cell_id FROM roses",
    "coder_roses": "SELECT id, coder_id, rose_id FROM coder_roses",
}


# ─── Helpers ──────────────────────────────────────────────────
def get_db_credentials() -> dict:
    """Lee credenciales desde AWS Secrets Manager."""
    client = boto3.client("secretsmanager",
                          region_name=os.environ["AWS_REGION_NAME"])
    secret = client.get_secret_value(SecretId=os.environ["SECRET_NAME"])
    return json.loads(secret["SecretString"])


def connect(creds: dict):
    """Abre conexión pg8000 en modo read-only."""
    return pg8000.Connection(
        host=creds["host"],
        port=int(creds["port"]),
        database=creds["dbname"],
        user=creds["username"],
        password=creds["password"],
        timeout=15,
    )


def s3_key_exists(s3_client, bucket: str, key: str) -> bool:
    try:
        s3_client.head_object(Bucket=bucket, Key=key)
        return True
    except Exception:
        return False


def rows_to_csv(columns: list, rows: list) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(columns)
    for row in rows:
        writer.writerow(
            ["" if v is None else str(v) for v in row]
        )
    return buf.getvalue().encode("utf-8")


# ─── Handler ──────────────────────────────────────────────────
def lambda_handler(event: dict, context) -> dict:
    """
    Entrada esperada (inyectada por Step Functions):
      { "execution_date": "2026-06-26T12:00:00Z" }

    Salida:
      { "execution_date": "2026-06-26",
        "partition": "year=2026/month=06/day=26",
        "status": "completed" | "skipped",
        "tables_extracted": { "table": row_count, ... } }
    """
    bucket = os.environ["S3_BUCKET"]
    s3 = boto3.client("s3")

    # ── Determinar fecha de ejecución ─────────────────────────
    raw_date = event.get("execution_date",
                         datetime.now(timezone.utc).isoformat())
    if isinstance(raw_date, str):
        dt = datetime.fromisoformat(raw_date.replace("Z", "+00:00"))
    else:
        dt = datetime.now(timezone.utc)

    date_str = dt.strftime("%Y-%m-%d")
    partition = f"year={dt.year}/month={dt.month:02d}/day={dt.day:02d}"
    idempotency_key = f"raw/_control/date={date_str}/.completed"

    # ── Idempotencia ──────────────────────────────────────────
    if s3_key_exists(s3, bucket, idempotency_key):
        logger.info("Extracción ya ejecutada para %s. Saltando.", date_str)
        return {"execution_date": date_str, "status": "skipped"}

    # ── Conexión a PostgreSQL ─────────────────────────────────
    logger.info("Iniciando extracción para %s", date_str)
    creds = get_db_credentials()
    conn = connect(creds)

    results = {}
    errors = []

    for table_name, query in TABLES.items():
        try:
            rows = conn.run(query.strip())
            columns = [col["name"] for col in conn.columns]

            csv_bytes = rows_to_csv(columns, rows)
            key = f"raw/{table_name}/{partition}/data.csv"

            s3.put_object(
                Bucket=bucket,
                Key=key,
                Body=csv_bytes,
                ContentType="text/csv",
            )

            results[table_name] = len(rows)
            logger.info("  %-25s %6d filas → %s", table_name, len(rows), key)

        except Exception as exc:
            logger.error("ERROR extrayendo %s: %s", table_name, exc)
            errors.append({"table": table_name, "error": str(exc)})

    conn.close()

    # ── Abortar si hubo errores ───────────────────────────────
    if errors:
        raise RuntimeError(f"Extracción fallida en {len(errors)} tabla(s): {errors}")

    # ── Marcar como completado (idempotency marker) ───────────
    s3.put_object(
        Bucket=bucket,
        Key=idempotency_key,
        Body=json.dumps({
            "date": date_str,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "tables": results,
        }).encode(),
        ContentType="application/json",
    )

    logger.info("Extracción completada: %s", results)
    return {
        "execution_date": date_str,
        "partition": partition,
        "status": "completed",
        "tables_extracted": results,
    }
