"""Extract patient-level features from the SQLite database."""

import sys
import sqlite3
from pathlib import Path

import pandas as pd


def main():
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])

    # Aggregate sample measurements separately to avoid
    # counting the same sample multiple times after joining.
    query = """
    WITH sample_features AS (
        SELECT
            patient_id,
            COUNT(DISTINCT sample_id) AS sample_count,
            AVG(tmb_nonsynonymous) AS mean_tmb,
            AVG(aneuploidy_score) AS mean_aneuploidy,
            AVG(msi_mantis_score) AS mean_msi
        FROM samples
        GROUP BY patient_id
    ),
    mutation_features AS (
        SELECT
            s.patient_id,
            COUNT(m.mutation_id) AS mutation_count,
            COUNT(DISTINCT m.gene_symbol) AS mutated_genes
        FROM samples s
        LEFT JOIN mutations m
            ON s.sample_id = m.sample_id
        GROUP BY s.patient_id
    )
    SELECT
        p.patient_id,
        p.sex,
        p.age_at_diagnosis,
        p.stage,
        p.vital_status,
        p.followup_months,
        COALESCE(s.sample_count, 0) AS sample_count,
        s.mean_tmb,
        s.mean_aneuploidy,
        s.mean_msi,
        COALESCE(m.mutation_count, 0) AS mutation_count,
        COALESCE(m.mutated_genes, 0) AS mutated_genes
    FROM patients p
    LEFT JOIN sample_features s
        ON p.patient_id = s.patient_id
    LEFT JOIN mutation_features m
        ON p.patient_id = m.patient_id
    ORDER BY p.patient_id
    """

    # Open the database in read-only mode to protect the source.
    with sqlite3.connect(
        input_file.resolve().as_uri() + "?mode=ro",
        uri=True
    ) as conn:
        df = pd.read_sql_query(query, conn)

        patient_count = conn.execute(
            "SELECT COUNT(*) FROM patients"
        ).fetchone()[0]

    # Confirm that the output contains one row per patient.
    assert df["patient_id"].is_unique
    assert len(df) == patient_count
    assert df["patient_id"].notna().all()

    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)

    print(f"Patients extracted: {len(df)}")
    print(f"Feature columns: {len(df.columns)}")
    print("Validation passed: one row per patient")
    print(f"Output saved to: {output_file}")


if __name__ == "__main__":
    main()
