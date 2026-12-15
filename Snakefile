# Define the final outputs required by the workflow.
rule all:
    input:
        "results/clean_samples.csv",
        "results/patient_features.csv",
        "results/summary_report.md",
        "figures/summary.png"


# Clean and standardize the messy sample dataset.
rule clean_samples:
    input:
        data="data/raw/messy_samples.csv",
        script="scripts/clean_samples.py"
    output:
        "results/clean_samples.csv"
    shell:
        "python {input.script} {input.data} {output}"


# Extract patient-level features from the SQLite database.
rule query_patients:
    input:
        database="data/raw/cohort.db",
        script="scripts/query_patients.py"
    output:
        "results/patient_features.csv"
    shell:
        "python {input.script} {input.database} {output}"


# Generate the report after both processing steps finish.
rule summary_report:
    input:
        samples="results/clean_samples.csv",
        patients="results/patient_features.csv",
        script="scripts/summary_report.py"
    output:
        report="results/summary_report.md",
        figure="figures/summary.png"
    shell:
        "python {input.script} {input.samples} {input.patients} {output.report} {output.figure}"
