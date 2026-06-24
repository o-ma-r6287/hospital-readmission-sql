# Hospital 30-Day Readmission Analysis

SQL analysis of 1,000 simulated hospital admissions (2021–2023) examining 30-day readmission rates across hospital types, patient demographics, diagnoses, and insurance status. Modeled after real CMS Hospital Readmissions Reduction Program (HRRP) metrics.

## Key Findings

- **Safety Net and Critical Access hospitals have nearly 2x the readmission rate of Academic Medical Centers (27.4% vs 14.2%)**
- **AMA (Against Medical Advice) discharges carry the highest readmission risk at 37.5%**
- **Magnet-certified hospitals outperform non-Magnet hospitals by 7.3 percentage points (15.7% vs 23.0%)**
- **Heart Failure + Uninsured is the highest-risk combination at 47.1% readmission rate**

## SQL Concepts Covered

`SERIAL` · Multi-table `JOIN`s · `CASE` statements · `AVG`/`COUNT` aggregations · `GROUP BY` · Date arithmetic · Window functions · `NULLIF` · Correlated subqueries

## Project Structure

| File | Description |
|------|-------------|
| `01_schema.sql` | Table definitions for `hospitals`, `patients`, `admissions` |
| `02_queries.sql` | 15 analytical queries covering readmission rates, LOS, comorbidities, and hospital performance |
| `seed.py` | Python script to populate the database with 1,000 epidemiologically-weighted admissions |

## Setup

**Prerequisites:** PostgreSQL, Python 3, psycopg2-binary

```bash
# Create the database
psql -U <user> -c "CREATE DATABASE hospital_readmissions;"

# Apply schema
psql -U <user> -d hospital_readmissions -f 01_schema.sql

# Seed data (uses random.seed(42) for reproducibility)
pip install psycopg2-binary
python seed.py

# Run queries
psql -U <user> -d hospital_readmissions -f 02_queries.sql
```

## Dataset Overview

| Dimension | Detail |
|-----------|--------|
| Total admissions | 1,000 (2021–2023) |
| Hospital types | Academic Medical Center, Community Hospital, Safety Net, Critical Access, VA |
| Diagnoses | Heart Failure, Pneumonia, COPD, Hip/Knee Replacement, AMI |
| Insurance types | Medicare, Medicaid, Private, Uninsured |
| Comorbidities tracked | CHF, COPD, Diabetes, Hypertension |
| Overall readmission rate | 20.3% |
