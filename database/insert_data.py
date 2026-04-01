"""Insert normalized heart disease CSV data into MySQL.

Usage (PowerShell):
  python database/insert_data.py --csv data/heart_disease.csv --truncate

MySQL connection defaults can be overridden via env vars:
  MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
"""

from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path
from typing import Dict

import mysql.connector
from mysql.connector import Error

INSERT_SQL = """
INSERT INTO heart_disease (
    HeartDisease,
    BMI,
    Smoking,
    AlcoholDrinking,
    Stroke,
    PhysicalHealth,
    MentalHealth,
    DiffWalking,
    Sex,
    AgeCategory,
    Race,
    Diabetic,
    PhysicalActivity,
    GenHealth,
    SleepTime,
    Asthma,
    KidneyDisease,
    SkinCancer
) VALUES (
    %(HeartDisease)s,
    %(BMI)s,
    %(Smoking)s,
    %(AlcoholDrinking)s,
    %(Stroke)s,
    %(PhysicalHealth)s,
    %(MentalHealth)s,
    %(DiffWalking)s,
    %(Sex)s,
    %(AgeCategory)s,
    %(Race)s,
    %(Diabetic)s,
    %(PhysicalActivity)s,
    %(GenHealth)s,
    %(SleepTime)s,
    %(Asthma)s,
    %(KidneyDisease)s,
    %(SkinCancer)s
)
"""


def to_int(value, default=0):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def normalize_record(row: Dict[str, str]) -> Dict[str, object]:
    return {
        "HeartDisease": str(row.get("HeartDisease", "No")),
        "BMI": to_float(row.get("BMI")),
        "Smoking": str(row.get("Smoking", "No")),
        "AlcoholDrinking": str(row.get("AlcoholDrinking", "No")),
        "Stroke": str(row.get("Stroke", "No")),
        "PhysicalHealth": to_int(row.get("PhysicalHealth")),
        "MentalHealth": to_int(row.get("MentalHealth")),
        "DiffWalking": str(row.get("DiffWalking", "No")),
        "Sex": str(row.get("Sex", "Unknown")),
        "AgeCategory": str(row.get("AgeCategory", "Unknown")),
        "Race": str(row.get("Race", "Unknown")),
        "Diabetic": str(row.get("Diabetic", "No")),
        "PhysicalActivity": str(row.get("PhysicalActivity", "No")),
        "GenHealth": str(row.get("GenHealth", "Unknown")),
        "SleepTime": to_int(row.get("SleepTime")),
        "Asthma": str(row.get("Asthma", "No")),
        "KidneyDisease": str(row.get("KidneyDisease", "No")),
        "SkinCancer": str(row.get("SkinCancer", "No")),
    }


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", "root"),
        database=os.getenv("MYSQL_DATABASE", "heart_disease_dashboard"),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Insert normalized heart disease CSV into MySQL")
    parser.add_argument("--csv", default="data/heart_disease.csv", help="Path to normalized CSV")
    parser.add_argument(
        "--truncate",
        action="store_true",
        help="Truncate heart_disease table before insert",
    )
    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    connection = None
    inserted = 0

    try:
        connection = get_connection()
        cursor = connection.cursor()

        if args.truncate:
            cursor.execute("TRUNCATE TABLE heart_disease")

        with csv_path.open("r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                cursor.execute(INSERT_SQL, normalize_record(row))
                inserted += 1

        connection.commit()
        print(f"Inserted {inserted} rows into heart_disease_dashboard.heart_disease")

    except Error as exc:
        if connection:
            connection.rollback()
        raise RuntimeError(f"MySQL insert failed: {exc}") from exc

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    main()
