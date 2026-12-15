"""Create a descriptive summary and visualization."""

import sys
from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

samples = pd.read_csv(sys.argv[1])
patients = pd.read_csv(sys.argv[2])

report = Path(sys.argv[3])
figure = Path(sys.argv[4])

report.parent.mkdir(parents=True, exist_ok=True)
figure.parent.mkdir(parents=True, exist_ok=True)

# Exclude flagged glucose values from the summary.
glucose = samples.loc[
    ~samples["glucose_review"], "glucose_mg_dl"
].dropna()

ages = patients["age_at_diagnosis"].dropna()

# Summarize the datasets separately because they
# do not have an established shared patient identifier.
lines = [
    "# Lab 5 Summary Report",
    "",
    "## Sample Data",
    f"Cleaned samples: {len(samples)}",
    f"Flagged glucose values: {samples['glucose_review'].sum()}",
    f"Mean glucose: {glucose.mean():.2f} mg/dL",
    f"Median glucose: {glucose.median():.2f} mg/dL",
    "",
    "## Patient Data",
    f"Total patients: {len(patients)}",
    f"Mean age: {ages.mean():.2f} years",
    f"Total samples: {patients['sample_count'].sum()}",
    f"Total mutations: {patients['mutation_count'].sum()}",
    "",
    "The datasets were analyzed separately to avoid",
    "incorrectly linking unrelated patient records."
]

report.write_text("\n".join(lines) + "\n")

# Visualize glucose measurements and age at diagnosis.
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

axes[0].hist(glucose, bins=10, color="steelblue")
axes[0].set_title("Glucose Distribution")
axes[0].set_xlabel("Glucose (mg/dL)")
axes[0].set_ylabel("Sample Count")

axes[1].hist(ages, bins=15, color="seagreen")
axes[1].set_title("Age at Diagnosis")
axes[1].set_xlabel("Age (years)")
axes[1].set_ylabel("Patient Count")

# Save the figure for the final report.
fig.tight_layout()
fig.savefig(figure, dpi=300)
plt.close(fig)

print("Summary report created successfully!")
print("Visualization created successfully!")
