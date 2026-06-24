-- Hospital 30-Day Readmission Analysis – Database Schema

CREATE TABLE hospitals (
    hospital_id   SERIAL PRIMARY KEY,
    hospital_name TEXT NOT NULL,
    state         TEXT NOT NULL,
    region        TEXT NOT NULL,
    hospital_type TEXT NOT NULL,  -- 'Academic Medical Center', 'Community Hospital', 'Safety Net', 'Critical Access', 'VA'
    bed_count     INTEGER NOT NULL,
    magnet_status INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE patients (
    patient_id           SERIAL PRIMARY KEY,
    age_group            TEXT NOT NULL,       -- '18-44', '45-64', '65-74', '75-84', '85+'
    sex                  TEXT NOT NULL,
    race_ethnicity       TEXT NOT NULL,
    insurance_type       TEXT NOT NULL,       -- 'Medicare', 'Medicaid', 'Private', 'Uninsured'
    has_diabetes         INTEGER NOT NULL DEFAULT 0,
    has_chf              INTEGER NOT NULL DEFAULT 0,
    has_copd             INTEGER NOT NULL DEFAULT 0,
    has_hypertension     INTEGER NOT NULL DEFAULT 0,
    discharge_disposition TEXT NOT NULL       -- 'Home', 'Home Health', 'SNF', 'AMA', 'Expired'
);

CREATE TABLE admissions (
    admission_id        SERIAL PRIMARY KEY,
    patient_id          INTEGER REFERENCES patients(patient_id),
    hospital_id         INTEGER REFERENCES hospitals(hospital_id),
    admission_date      DATE NOT NULL,
    discharge_date      DATE NOT NULL,
    primary_diagnosis   TEXT NOT NULL,        -- 'Heart Failure', 'Pneumonia', 'COPD', 'Hip/Knee Replacement', 'AMI'
    drg_code            TEXT NOT NULL,
    length_of_stay      INTEGER NOT NULL,
    readmitted_30_days  INTEGER NOT NULL DEFAULT 0,
    readmission_reason  TEXT
);
