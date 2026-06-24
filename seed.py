import psycopg2
import random
from datetime import date, timedelta

random.seed(42)

conn = psycopg2.connect(dbname="hospital_readmissions", user="omara-rahman", host="localhost", port=5432)
cur = conn.cursor()

# ── Hospitals ─────────────────────────────────────────────────────────────────

HOSPITALS = [
    # Academic Medical Centers (low readmission, high bed count)
    ("Johns Hopkins Hospital", "MD", "Northeast", "Academic Medical Center", 1100, 1),
    ("Massachusetts General Hospital", "MA", "Northeast", "Academic Medical Center", 1019, 1),
    ("UCSF Medical Center", "CA", "West", "Academic Medical Center", 800, 1),
    ("Mayo Clinic - Rochester", "MN", "Midwest", "Academic Medical Center", 1265, 1),
    ("Vanderbilt University Medical Center", "TN", "South", "Academic Medical Center", 1000, 1),
    # Community Hospitals (moderate readmission)
    ("St. Mary's Medical Center", "OH", "Midwest", "Community Hospital", 420, 0),
    ("Regional Medical Center", "TX", "South", "Community Hospital", 380, 0),
    ("Providence Hospital", "WA", "West", "Community Hospital", 310, 1),
    ("Memorial General Hospital", "FL", "South", "Community Hospital", 450, 0),
    ("Valley Medical Center", "PA", "Northeast", "Community Hospital", 290, 1),
    ("Mercy Hospital", "MO", "Midwest", "Community Hospital", 340, 0),
    ("St. Luke's Medical Center", "ID", "West", "Community Hospital", 260, 0),
    # Safety Net (higher readmission, serve Medicaid/uninsured)
    ("Cook County Health", "IL", "Midwest", "Safety Net", 730, 0),
    ("Grady Memorial Hospital", "GA", "South", "Safety Net", 953, 0),
    ("LA County-USC Medical Center", "CA", "West", "Safety Net", 600, 0),
    ("Bellevue Hospital Center", "NY", "Northeast", "Safety Net", 828, 0),
    ("Parkland Memorial Hospital", "TX", "South", "Safety Net", 862, 0),
    # Critical Access (highest readmission, rural, limited resources)
    ("Lincoln County Medical Center", "NM", "West", "Critical Access", 25, 0),
    ("Wishek Community Hospital", "ND", "Midwest", "Critical Access", 18, 0),
    ("Blue Mountain Hospital", "OR", "West", "Critical Access", 20, 0),
    ("Calhoun Memorial Hospital", "GA", "South", "Critical Access", 15, 0),
    ("Delta County Memorial", "MI", "Midwest", "Critical Access", 22, 0),
    # VA Hospitals
    ("VA Boston Healthcare System", "MA", "Northeast", "VA", 361, 0),
    ("VA Greater LA Healthcare", "CA", "West", "VA", 1200, 0),
    ("VA Tennessee Valley", "TN", "South", "VA", 423, 0),
]

cur.executemany(
    "INSERT INTO hospitals (hospital_name, state, region, hospital_type, bed_count, magnet_status) VALUES (%s,%s,%s,%s,%s,%s)",
    HOSPITALS
)

# ── Readmission rate by hospital type ─────────────────────────────────────────
HOSP_TYPE_READMIT = {
    "Academic Medical Center": 0.10,
    "Community Hospital":      0.17,
    "Safety Net":              0.24,
    "Critical Access":         0.28,
    "VA":                      0.15,
}

# ── Reference tables ───────────────────────────────────────────────────────────
AGE_GROUPS   = ["18-44", "45-64", "65-74", "75-84", "85+"]
AGE_WEIGHTS  = [0.08, 0.22, 0.30, 0.28, 0.12]

SEXES        = ["Male", "Female"]
SEX_WEIGHTS  = [0.48, 0.52]

RACES = [
    "White Non-Hispanic", "Black Non-Hispanic", "Hispanic",
    "Asian", "Other/Unknown"
]
RACE_WEIGHTS = [0.52, 0.20, 0.16, 0.07, 0.05]

INSURANCE_TYPES = ["Medicare", "Medicaid", "Private", "Uninsured"]

DISPOSITIONS = ["Home", "Home Health", "SNF", "AMA", "Expired"]

DIAGNOSES = [
    ("Heart Failure",       "DRG-291"),
    ("Pneumonia",           "DRG-193"),
    ("COPD",                "DRG-190"),
    ("Hip/Knee Replacement","DRG-470"),
    ("AMI",                 "DRG-280"),
]
# Base readmit rates by diagnosis (additive to hospital/insurance adjustments)
DX_READMIT_BASE = {
    "Heart Failure":       0.24,
    "Pneumonia":           0.18,
    "COPD":                0.20,
    "Hip/Knee Replacement":0.05,
    "AMI":                 0.16,
}

# Insurance mix by hospital type
INSURANCE_MIX = {
    "Academic Medical Center": [0.40, 0.10, 0.40, 0.10],
    "Community Hospital":      [0.45, 0.15, 0.35, 0.05],
    "Safety Net":              [0.25, 0.35, 0.15, 0.25],
    "Critical Access":         [0.50, 0.20, 0.25, 0.05],
    "VA":                      [0.55, 0.05, 0.35, 0.05],
}

# Diagnosis mix by hospital type
DX_MIX = {
    "Academic Medical Center": [0.20, 0.15, 0.10, 0.30, 0.25],
    "Community Hospital":      [0.22, 0.20, 0.18, 0.25, 0.15],
    "Safety Net":              [0.28, 0.22, 0.22, 0.10, 0.18],
    "Critical Access":         [0.20, 0.28, 0.25, 0.12, 0.15],
    "VA":                      [0.22, 0.18, 0.22, 0.20, 0.18],
}

READMISSION_REASONS = [
    "Worsening of primary condition",
    "Infection/sepsis",
    "Medication non-adherence",
    "Inadequate follow-up care",
    "New acute condition",
    "Dehydration/electrolyte imbalance",
    "Fall/injury",
]

def pick(choices, weights):
    return random.choices(choices, weights=weights, k=1)[0]

def los_days(age_group, dx):
    base = {"Heart Failure": 5, "Pneumonia": 5, "COPD": 4,
            "Hip/Knee Replacement": 3, "AMI": 5}[dx]
    age_bump = {"18-44": 0, "45-64": 1, "65-74": 1, "75-84": 2, "85+": 3}[age_group]
    return max(1, base + age_bump + random.randint(-1, 3))

def readmit_prob(hosp_type, insurance, dx, disposition, has_chf, has_copd, age_group):
    # Start from diagnosis base rate, then apply multipliers
    p = DX_READMIT_BASE[dx]
    # Hospital type modifier (scale toward hospital's typical rate)
    hosp_target = HOSP_TYPE_READMIT[hosp_type]
    p = (p + hosp_target) / 2.0
    # Insurance modifiers
    if insurance == "Uninsured":  p *= 1.30
    if insurance == "Medicaid":   p *= 1.20
    if insurance == "Medicare":   p *= 1.05
    # Comorbidity modifiers
    if has_chf and dx != "Heart Failure":  p *= 1.15
    if has_copd and dx != "COPD":          p *= 1.12
    # AMA discharge — strong predictor
    if disposition == "AMA":  p *= 1.50
    # Age modifier
    if age_group in ("75-84", "85+"):  p *= 1.10
    return min(p, 0.60)   # cap at 60%

# ── Fetch hospital IDs and types ───────────────────────────────────────────────
cur.execute("SELECT hospital_id, hospital_type FROM hospitals ORDER BY hospital_id")
hospitals_db = cur.fetchall()   # list of (id, type)

# Build hospital list weighted by bed count representation
hosp_weights = []
for _, htype in hospitals_db:
    w = {"Academic Medical Center": 1.5, "Community Hospital": 2.0,
         "Safety Net": 1.5, "Critical Access": 0.5, "VA": 0.8}[htype]
    hosp_weights.append(w)

# ── Seed 1000 admissions ───────────────────────────────────────────────────────
start_date = date(2021, 1, 1)
end_date   = date(2023, 12, 31)
date_range = (end_date - start_date).days

for _ in range(1000):
    hosp_id, hosp_type = random.choices(hospitals_db, weights=hosp_weights, k=1)[0]

    # Patient demographics
    age_group  = pick(AGE_GROUPS, AGE_WEIGHTS)
    sex        = pick(SEXES, SEX_WEIGHTS)
    race       = pick(RACES, RACE_WEIGHTS)
    insurance  = pick(INSURANCE_TYPES, INSURANCE_MIX[hosp_type])

    # Comorbidities — correlated with age and insurance
    age_factor = {"18-44": 0.5, "45-64": 0.8, "65-74": 1.0, "75-84": 1.2, "85+": 1.3}[age_group]
    ins_factor = {"Medicare": 1.2, "Medicaid": 1.1, "Private": 0.8, "Uninsured": 1.0}[insurance]
    f = age_factor * ins_factor
    has_diabetes    = 1 if random.random() < min(0.28 * f, 0.65) else 0
    has_chf         = 1 if random.random() < min(0.18 * f, 0.55) else 0
    has_copd        = 1 if random.random() < min(0.14 * f, 0.50) else 0
    has_hypertension= 1 if random.random() < min(0.42 * f, 0.85) else 0

    # Discharge disposition — AMA rare but higher in Uninsured/younger
    ama_prob   = 0.04 if insurance == "Uninsured" else 0.015
    if age_group in ("18-44", "45-64"): ama_prob *= 1.5
    exp_prob   = 0.02 if age_group == "85+" else 0.01
    snf_prob   = 0.30 if age_group in ("75-84", "85+") else 0.08
    hh_prob    = 0.25 if age_group in ("65-74", "75-84") else 0.15
    # Normalize remaining to Home
    other = ama_prob + exp_prob + snf_prob + hh_prob
    home_prob = max(0.05, 1.0 - other)
    disposition = pick(
        DISPOSITIONS,
        [home_prob, hh_prob, snf_prob, ama_prob, exp_prob]
    )

    # Insert patient
    cur.execute(
        """INSERT INTO patients
           (age_group, sex, race_ethnicity, insurance_type,
            has_diabetes, has_chf, has_copd, has_hypertension, discharge_disposition)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING patient_id""",
        (age_group, sex, race, insurance, has_diabetes, has_chf, has_copd,
         has_hypertension, disposition)
    )
    patient_id = cur.fetchone()[0]

    # Diagnosis
    dx, drg = random.choices(DIAGNOSES, weights=DX_MIX[hosp_type], k=1)[0]

    # Dates
    adm_offset = random.randint(0, date_range)
    admission_date = start_date + timedelta(days=adm_offset)
    los = los_days(age_group, dx)
    discharge_date = admission_date + timedelta(days=los)

    # Readmission
    p_readmit = readmit_prob(hosp_type, insurance, dx, disposition, has_chf, has_copd, age_group)
    readmitted = 1 if random.random() < p_readmit else 0
    reason = random.choice(READMISSION_REASONS) if readmitted else None

    cur.execute(
        """INSERT INTO admissions
           (patient_id, hospital_id, admission_date, discharge_date,
            primary_diagnosis, drg_code, length_of_stay,
            readmitted_30_days, readmission_reason)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (patient_id, hosp_id, admission_date, discharge_date,
         dx, drg, los, readmitted, reason)
    )

conn.commit()
cur.close()
conn.close()
print("Done.")
