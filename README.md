# Lab 5: Scalable Analysis Workflow Using Snakemake

Marium Kalhoro  
PUBH 4201 - Practical Computing in Health Data Science  
George Washington University  
Fall 2026

## Project Overview

The purpose of this lab is to develop a reproducible and scalable computational workflow using Snakemake. In previous labs, data cleaning, database queries, and analysis were performed using individual scripts. Although individual scripts are useful, managing them separately can become difficult as the number of processing steps increases.

For this lab, I created a workflow that connects data cleaning, SQL feature extraction, statistical summaries, and visualization. Snakemake manages the dependencies between these steps and determines which scripts need to run based on the availability of output files and changes to input files.

An important part of this assignment was demonstrating that the workflow could be executed from a clean state and that changing one input would only cause the affected steps to run again.

## Objectives

The main objectives of this lab were to:

- Develop a reproducible workflow using Snakemake.
- Apply regular expressions to clean inconsistent sample records.
- Use SQL to extract patient-level features from a relational database.
- Clearly define the inputs and outputs of each processing step.
- Generate descriptive statistics and visualizations.
- Demonstrate a successful full clean run.
- Demonstrate incremental execution through a partial re-run.
- Document the workflow so another person can reproduce the results.

## Data Sources

The datasets used in this lab were obtained from the Applied Computing in Health Data Science course repository.

Course repository:
https://github.com/gwcbi/applied-computing-HDS

### Lab 3: Messy Sample Data

[Lab 3 Data Directory](https://github.com/gwcbi/applied-computing-HDS/tree/main/data/raw/lab3-messy-data)

Input file: messy_samples.csv

This dataset contains sample records with inconsistent formatting. Some variables require standardization before they can be used for analysis.

The variables used in this workflow include:

- Sample identifiers
- Sex
- Enrollment site
- Glucose measurements
- Glucose measurement units

The cleaning process focuses on improving consistency and identifying potentially invalid or missing measurements.

### Lab 4: Clinical and Genomic Database

[Lab 4 Data Directory](https://github.com/gwcbi/applied-computing-HDS/tree/main/data/raw/lab4-cbioportal-luad)

Input file: cohort.db

This SQLite database contains clinical and genomic information organized into four tables:

| Table | Description |
|---|---|
| patients | Patient demographics and clinical information |
| samples | Sample information and genomic measurements |
| genes | Gene information |
| mutations | Genetic mutation records |

The database is queried to create a structured patient-level feature table that can be used for further analysis.

The original input datasets are excluded from this repository through the .gitignore file. Instructions for retrieving them are provided below.

## Software and Tools

| Tool | Purpose |
|---|---|
| Python | Data processing and analysis |
| Snakemake | Workflow management and dependency tracking |
| Pandas | Data cleaning and manipulation |
| SQLite | Querying the clinical and genomic database |
| Regular expressions | Standardizing inconsistent identifiers |
| Matplotlib | Creating visualizations |
| Git | Tracking changes during development |
| GitHub | Repository hosting and version control |
| GitHub Codespaces | Development and testing environment |

Snakemake version 9.27.2 was used during development.

## Repository Structure

```text
lab5mariumkalhoro/
├── README.md
├── AI_USAGE.md
├── Snakefile
├── requirements.txt
├── .gitignore
├── data/
│   └── raw/
│       ├── messy_samples.csv
│       └── cohort.db
├── scripts/
│   ├── clean_samples.py
│   ├── query_patients.py
│   └── summary_report.py
├── results/
│   ├── clean_samples.csv
│   ├── patient_features.csv
│   └── summary_report.md
├── figures/
│   └── summary.png
└── evidence/
    ├── full_clean_run.txt
    └── partial_rerun.txt
```

The data/raw directory is created locally when the original datasets are downloaded. It is not tracked by Git.

The scripts directory contains the individual processing steps, while the Snakefile defines how those steps are connected.

The results and figures directories contain the final outputs required for the assignment. The evidence directory contains the terminal logs demonstrating successful workflow execution.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/mariumkalhoro11/lab5mariumkalhoro.git
cd lab5mariumkalhoro
```

### 2. Install Dependencies

Install the Python packages listed in requirements.txt.

```bash
python -m pip install -r requirements.txt
```

Verify that Snakemake is installed:

```bash
snakemake --version
```

### 3. Retrieve the Input Datasets

Create the local data directory:

```bash
mkdir -p data/raw
```

Clone the original course repository:

```bash
git clone https://github.com/gwcbi/applied-computing-HDS.git /tmp/hds-lab5-source
```

Copy the required input files:

```bash
cp /tmp/hds-lab5-source/data/raw/lab3-messy-data/messy_samples.csv data/raw/
cp /tmp/hds-lab5-source/data/raw/lab4-cbioportal-luad/cohort.db data/raw/
```

If the course repository has already been cloned to this location, the existing copy can be reused.

Confirm that both files are available:

```bash
ls -lh data/raw/
```

### 4. Run the Workflow

```bash
snakemake --cores 2
```

Using two cores allows Snakemake to execute independent processing steps concurrently when possible.

## Methodology

### Stage 1: Sample Data Cleaning

Script: scripts/clean_samples.py

Input: data/raw/messy_samples.csv

Output: results/clean_samples.csv

The first processing step prepares the messy sample dataset for analysis.

Regular expressions are used to identify inconsistent sample identifiers and enrollment site names. Sample identifiers are converted into a consistent format, and enrollment site names are standardized.

Sex labels are also standardized so that different representations of the same category are recorded consistently.

Glucose measurements are converted into numeric values. Measurements recorded in mmol/L are converted to mg/dL using a conversion factor of 18.0182.

Missing measurements and values outside the selected data quality review range are flagged. These records are retained for review rather than automatically removed from the cleaned dataset.

The glucose review thresholds are intended to identify potentially unusual records and are not clinical diagnostic criteria.

Names and dates of birth are excluded from the output because they are not necessary for this analysis. Invalid sample identifiers and exact duplicate records are removed.

The resulting CSV contains standardized sample records suitable for descriptive analysis.

### Stage 2: SQL Feature Extraction

Script: scripts/query_patients.py

Input: data/raw/cohort.db

Output: results/patient_features.csv

The second processing step extracts clinical and genomic information from the SQLite database.

SQL queries are used to combine relevant information from the patients, samples, and mutations tables.

Common table expressions are used to calculate sample-level and mutation-level features separately before joining them to the patient table.

This approach helps prevent repeated mutation records from incorrectly increasing sample counts or affecting average sample measurements.

The extracted features include:

- Patient identifier
- Sex
- Age at diagnosis
- Clinical stage
- Vital status
- Follow-up duration
- Number of samples
- Mean tumor mutation burden
- Mean aneuploidy score
- Mean microsatellite instability score
- Number of mutation records
- Number of distinct mutated genes

The database is opened in read-only mode to prevent accidental changes to the original data.

Validation checks confirm that the final feature table contains one row per patient, that patient identifiers are unique, and that the number of extracted patients matches the patient count in the database.

### Stage 3: Summary Report and Visualization

Script: scripts/summary_report.py

Inputs:

- results/clean_samples.csv
- results/patient_features.csv

Outputs:

- results/summary_report.md
- figures/summary.png

The final processing stage uses both processed datasets to generate descriptive statistics and visualizations.

For the sample dataset, glucose measurements flagged during cleaning are excluded from the calculation of the mean and median.

For the patient feature table, the script summarizes the number of patients, mean age at diagnosis, total sample count, and total mutation records.

Two histograms are generated to display the distribution of glucose measurements and age at diagnosis.

The datasets are summarized separately because a shared patient identifier has not been established. Merging unrelated patient records could create inaccurate associations.

This also follows the revised Lab 5 instructions, which removed the requirement to merge the two datasets into a single analytic table.

## Workflow Design

Snakemake uses a directed acyclic graph, also known as a DAG, to determine the order in which processing steps must be executed.

Each workflow rule specifies the files it requires and the files it produces. Snakemake uses these relationships to determine which rules need to run.

The workflow contains the following rules:

| Rule | Input | Output |
|---|---|---|
| clean_samples | Messy CSV and cleaning script | Cleaned sample table |
| query_patients | SQLite database and SQL script | Patient feature table |
| summary_report | Both processed tables and report script | Summary report and figure |
| all | All required final outputs | Final workflow target |

The workflow structure is shown below:

```mermaid
flowchart TD
    A[messy_samples.csv] --> B[clean_samples]
    C[cohort.db] --> D[query_patients]
    B --> E[clean_samples.csv]
    D --> F[patient_features.csv]
    E --> G[summary_report]
    F --> G
    G --> H[summary_report.md]
    G --> I[summary.png]
```

The sample cleaning and SQL extraction rules are independent of each other. However, the summary report depends on the completion of both processing steps.

Each processing rule also declares its Python script as an input. This allows Snakemake to recognize changes to the scripts themselves rather than only changes to the datasets.

## Workflow Testing

### Full Clean Run

A full clean run was performed to demonstrate that the workflow could generate all required outputs without depending on previously created results.

The generated files were removed using the following command:

```bash
rm -f results/clean_samples.csv results/patient_features.csv results/summary_report.md figures/summary.png
```

The workflow was then executed using:

```bash
mkdir -p evidence
snakemake --cores 2 2>&1 | tee evidence/full_clean_run.txt
```

Snakemake executed the sample cleaning, SQL extraction, and summary report rules to regenerate the required files.

The full run demonstrated that the individual scripts were correctly connected and that the workflow could produce its outputs from the original input datasets.

The execution evidence is available here:

[Full Clean Run Evidence](evidence/full_clean_run.txt)

### Partial Re-run

The second test examined whether Snakemake could identify changes to an upstream input without unnecessarily executing every processing step.

First, a backup of the original sample dataset was created:

```bash
cp data/raw/messy_samples.csv /tmp/messy_samples_backup.csv
```

A temporary test record was then added to the sample dataset:

```bash
printf '\nS9999,Test Sample,1990-01-01,F,Site A,120,mg/dL,\n' >> data/raw/messy_samples.csv
```

This record was created only for testing the workflow and was not part of the original dataset.

Snakemake was executed again:

```bash
snakemake --cores 2 2>&1 | tee evidence/partial_rerun.txt
```

The following rules were affected:

| Rule | Behavior | Reason |
|---|---|---|
| clean_samples | Executed | The source CSV was modified |
| query_patients | Skipped | The SQLite database was unchanged |
| summary_report | Executed | The cleaned sample table was updated |
| all | Completed | Required outputs were available |

The partial re-run successfully completed three of three steps, including the final target rule.

This demonstrated that Snakemake could identify the affected branch of the workflow without repeating the unchanged SQL extraction step.

The execution evidence is available here:

[Partial Re-run Evidence](evidence/partial_rerun.txt)

### Restoring the Original Dataset

After testing incremental execution, the original dataset was restored.

```bash
cp /tmp/messy_samples_backup.csv data/raw/messy_samples.csv
snakemake --cores 2
```

The workflow was rerun so that the final outputs would reflect the original dataset rather than the temporary test record.

## Results

### Sample Data Analysis

| Measurement | Result |
|---|---:|
| Mean glucose | 152.48 mg/dL |
| Median glucose | 147.05 mg/dL |

The glucose measurements were standardized to mg/dL before calculating descriptive statistics.

Flagged measurements were excluded from these calculations to reduce the influence of potentially invalid values.

The mean glucose measurement was slightly higher than the median. This may reflect the influence of higher glucose measurements within the dataset.

### Patient Feature Analysis

| Measurement | Result |
|---|---:|
| Total patients | 566 |
| Mean age at diagnosis | 65.28 years |
| Total cohort samples | 566 |
| Total mutation records | 200,789 |

The SQL extraction produced a structured patient-level dataset containing clinical and genomic features.

The mean age at diagnosis was approximately 65 years. The mutation count represents the total mutation records across the extracted patient cohort rather than the number of individual patients with mutations.

### Visualizations

![Summary Visualizations](figures/summary.png)

The glucose histogram displays the distribution of usable glucose measurements after unit standardization and data quality filtering.

The age histogram displays the distribution of age at diagnosis among patients with available age information.

Both visualizations provide a descriptive overview of the datasets.

## Validation and Quality Control

Several checks were included throughout the workflow to improve the reliability of the outputs.

For the sample dataset, inconsistent identifiers and categories were standardized, exact duplicates were removed, and unusual glucose measurements were flagged.

For the SQL feature table, assertions were used to confirm that patient identifiers were unique and that the number of output records matched the number of patients in the original database.

The full clean run verified that all required outputs could be recreated.

The partial re-run verified that the workflow dependencies were correctly defined and that an unchanged processing step did not need to run again.

## Limitations

There are several limitations to this workflow.

- The sample dataset contains inconsistent and potentially missing information.
- The glucose quality review thresholds are not intended for clinical interpretation.
- The two datasets do not have an established shared patient identifier.
- The analysis is descriptive and does not establish relationships between the two populations.
- The workflow was tested in GitHub Codespaces rather than multiple operating systems.
- The original datasets must be retrieved from the course repository before execution.
- Dependency versions beyond the recorded Snakemake version may vary between environments.

The primary purpose of this assignment is to demonstrate workflow management and reproducibility rather than conduct a complete clinical or genomic investigation.

## Reproducibility and Scalability

This lab demonstrates how workflow management can improve the organization of computational projects.

Instead of manually executing each Python script, Snakemake determines the correct execution order based on the declared dependencies.

Independent steps can be executed concurrently, while dependent steps wait until their required inputs are available.

When an input changes, only the affected rules need to run again. This can reduce unnecessary processing and improve efficiency, especially in larger projects involving many datasets or computationally expensive analyses.

Although this lab uses a relatively small workflow, the same principles can be applied to larger public health and genomic data projects.

## Version Control

Git and GitHub were used throughout the development process to track changes.

Separate commits were created during environment setup, data cleaning, SQL feature extraction, visualization, workflow development, and documentation.

The repository includes a .gitignore file to prevent temporary files, local raw datasets, Python environments, and Snakemake working files from being committed.

The required output tables, summary report, visualization, and execution evidence are retained in the repository.

## Final Deliverables

- [Snakefile](Snakefile)
- [Python cleaning script](scripts/clean_samples.py)
- [SQL extraction script](scripts/query_patients.py)
- [Summary report script](scripts/summary_report.py)
- [Cleaned sample dataset](results/clean_samples.csv)
- [Patient feature table](results/patient_features.csv)
- [Summary report](results/summary_report.md)
- [Summary visualization](figures/summary.png)
- [Full clean run evidence](evidence/full_clean_run.txt)
- [Partial re-run evidence](evidence/partial_rerun.txt)
- [Software dependencies](requirements.txt)
- [AI usage documentation](AI_USAGE.md)

## AI Assistance

ChatGPT was used to assist with drafting Python code and Snakemake rules, data cleaning, identifying errors, and troubleshooting.

I executed the scripts, reviewed the outputs, and tested the full workflow and partial re-run.

Additional information is provided in [AI_USAGE.md](AI_USAGE.md).

## Conclusion

This lab provided practical experience with developing a reproducible computational workflow using Snakemake.

By organizing data cleaning, SQL extraction, and reporting into connected rules, I was able to demonstrate how workflow management tools handle dependencies and automate analysis.

The full clean run showed that the required outputs could be regenerated, while the partial re-run demonstrated that unchanged processing steps could be skipped.

Overall, this assignment helped me better understand the importance of reproducibility, clear documentation, data quality checks, and efficient workflow management in health data science.
