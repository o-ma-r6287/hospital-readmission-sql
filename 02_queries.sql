-- Q1. Preview admissions
SELECT * FROM admissions LIMIT 10;

-- Q2. Overall 30-day readmission rate
SELECT COUNT(*) AS total_admissions,
       SUM(readmitted_30_days) AS total_readmissions,
       ROUND(AVG(readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions;

-- Q3. Readmission rate by primary diagnosis
SELECT primary_diagnosis,
       COUNT(*) AS admissions,
       SUM(readmitted_30_days) AS readmissions,
       ROUND(AVG(readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions
GROUP BY primary_diagnosis ORDER BY readmission_rate_pct DESC;

-- Q4. Readmission rate by hospital type
SELECT h.hospital_type,
       COUNT(*) AS admissions,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions a JOIN hospitals h ON a.hospital_id = h.hospital_id
GROUP BY h.hospital_type ORDER BY readmission_rate_pct DESC;

-- Q5. Readmission rate by insurance type
SELECT p.insurance_type,
       COUNT(*) AS admissions,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions a JOIN patients p ON a.patient_id = p.patient_id
GROUP BY p.insurance_type ORDER BY readmission_rate_pct DESC;

-- Q6. Average length of stay by age group
SELECT p.age_group,
       ROUND(AVG(a.length_of_stay), 1) AS avg_los,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions a JOIN patients p ON a.patient_id = p.patient_id
GROUP BY p.age_group
ORDER BY CASE p.age_group WHEN '18-44' THEN 1 WHEN '45-64' THEN 2 WHEN '65-74' THEN 3 WHEN '75-84' THEN 4 WHEN '85+' THEN 5 END;

-- Q7. Impact of comorbidities on readmission
SELECT
    ROUND(AVG(CASE WHEN p.has_chf = 1 THEN a.readmitted_30_days END) * 100, 1) AS chf_readmit_pct,
    ROUND(AVG(CASE WHEN p.has_copd = 1 THEN a.readmitted_30_days END) * 100, 1) AS copd_readmit_pct,
    ROUND(AVG(CASE WHEN p.has_diabetes = 1 THEN a.readmitted_30_days END) * 100, 1) AS diabetes_readmit_pct,
    ROUND(AVG(CASE WHEN p.has_hypertension = 1 THEN a.readmitted_30_days END) * 100, 1) AS htn_readmit_pct
FROM admissions a JOIN patients p ON a.patient_id = p.patient_id;

-- Q8. Discharge disposition vs readmission rate
SELECT p.discharge_disposition,
       COUNT(*) AS count,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions a JOIN patients p ON a.patient_id = p.patient_id
GROUP BY p.discharge_disposition ORDER BY readmission_rate_pct DESC;

-- Q9. Top 10 hospitals by readmission rate (min 20 admissions)
SELECT h.hospital_name, h.hospital_type, h.state,
       COUNT(*) AS admissions,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions a JOIN hospitals h ON a.hospital_id = h.hospital_id
GROUP BY h.hospital_name, h.hospital_type, h.state
HAVING COUNT(*) >= 20
ORDER BY readmission_rate_pct DESC LIMIT 10;

-- Q10. Readmission rate by race/ethnicity
SELECT p.race_ethnicity,
       COUNT(*) AS admissions,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions a JOIN patients p ON a.patient_id = p.patient_id
GROUP BY p.race_ethnicity ORDER BY readmission_rate_pct DESC;

-- Q11. Monthly admission volume and readmission trend
SELECT EXTRACT(YEAR FROM admission_date) AS year,
       EXTRACT(MONTH FROM admission_date) AS month,
       COUNT(*) AS admissions,
       ROUND(AVG(readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions
GROUP BY year, month ORDER BY year, month;

-- Q12. Length of stay by diagnosis
SELECT primary_diagnosis,
       ROUND(AVG(length_of_stay), 1) AS avg_los,
       MIN(length_of_stay) AS min_los,
       MAX(length_of_stay) AS max_los
FROM admissions
GROUP BY primary_diagnosis ORDER BY avg_los DESC;

-- Q13. Magnet hospital readmission advantage
SELECT h.magnet_status,
       COUNT(*) AS admissions,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct
FROM admissions a JOIN hospitals h ON a.hospital_id = h.hospital_id
GROUP BY h.magnet_status ORDER BY magnet_status DESC;

-- Q14. High-risk patient profile (CHF + uninsured or Medicaid)
SELECT COUNT(*) AS high_risk_patients,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct,
       ROUND(AVG(a.length_of_stay), 1) AS avg_los
FROM admissions a
JOIN patients p ON a.patient_id = p.patient_id
WHERE p.has_chf = 1 AND p.insurance_type IN ('Uninsured', 'Medicaid');

-- Q15. Full readmission risk profile by diagnosis and insurance
SELECT a.primary_diagnosis,
       p.insurance_type,
       COUNT(*) AS admissions,
       ROUND(AVG(a.readmitted_30_days) * 100, 1) AS readmission_rate_pct,
       ROUND(AVG(a.length_of_stay), 1) AS avg_los,
       ROUND(AVG(CASE WHEN p.has_chf = 1 OR p.has_copd = 1 THEN 1.0 ELSE 0.0 END) * 100, 1) AS high_comorbidity_pct
FROM admissions a
JOIN patients p ON a.patient_id = p.patient_id
GROUP BY a.primary_diagnosis, p.insurance_type
ORDER BY readmission_rate_pct DESC;
