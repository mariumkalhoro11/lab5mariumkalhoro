"""Clean and standardize sample data."""

import sys
import re
from pathlib import Path
import pandas as pd


def clean_sample_id(value):
    """Standardize sample identifiers."""
    match = re.fullmatch(
        r"s[\s_-]*(\d+)", str(value).strip(), re.I
    )
    return f"S{int(match.group(1)):04d}" if match else None


def clean_site(value):
    """Standardize enrollment site names."""
    match = re.fullmatch(
        r"site[\s_-]*([a-z])", str(value).strip(), re.I
    )
    return f"Site {match.group(1).upper()}" if match else None


def main():
    input_file = Path(sys.argv[1])
    output_file = Path(sys.argv[2])

    df = pd.read_csv(input_file)
    original_count = len(df)

    # Standardize sample identifiers and enrollment sites.
    df["sample_id"] = df["sample_id"].apply(clean_sample_id)
    df["enrollment_site"] = df["enrollment_site"].apply(clean_site)

    # Standardize inconsistent sex labels.
    df["sex"] = (
        df["sex"].astype(str).str.strip().str.lower()
        .map({
            "f": "Female",
            "female": "Female",
            "m": "Male",
            "male": "Male"
        }).fillna("Unknown")
    )

    # Convert glucose measurements to a consistent unit.
    glucose = pd.to_numeric(
        df["glucose_value"], errors="coerce"
    )

    units = (
        df["glucose_unit"].astype(str)
        .str.strip().str.lower()
        .str.replace(" ", "", regex=False)
    )

    df["glucose_mg_dl"] = glucose.where(units == "mg/dl")

    mask = units == "mmol/l"
    df.loc[mask, "glucose_mg_dl"] = glucose[mask] * 18.0182

    df["glucose_mg_dl"] = df["glucose_mg_dl"].round(2)

    # Flag missing or unusual measurements for further review.
    df["glucose_review"] = (
        df["glucose_mg_dl"].isna()
        | ~df["glucose_mg_dl"].between(20, 1000)
    )

    # Exclude names and birth dates from the public output.
    df = df[[
        "sample_id",
        "sex",
        "enrollment_site",
        "glucose_mg_dl",
        "glucose_review"
    ]]

    # Remove invalid identifiers and exact duplicate rows.
    df = df.dropna(subset=["sample_id"])
    df = df.drop_duplicates()

    output_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_file, index=False)

    print(f"Original records: {original_count}")
    print(f"Cleaned records: {len(df)}")
    print(f"Flagged glucose values: {df['glucose_review'].sum()}")
    print(f"Output saved to: {output_file}")


if __name__ == "__main__":
    main()
