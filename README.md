# Hospital Patient Appointment & No-Show Analytics

An end-to-end healthcare business intelligence project that turns 110,527 raw hospital appointment records into operational insights about patient no-shows. Data profiling and cleaning were done in Power Query, the model and KPIs in Power BI and DAX, and the findings below were validated against the raw data.

**Headline result:** about **1 in 5 appointments (20.19%) is missed**, and the biggest driver in this data is **how far ahead the appointment was booked**. Same-day appointments are missed 4.65% of the time, compared with 32.74% for appointments booked 15 or more days ahead.

## Project status

| Area | Status |
|---|---|
| Data quality assessment and cleaning | Complete (see [data_quality_report.md](data_quality_report.md)) |
| Data model and DAX measures | Complete |
| Analysis, findings and recommendations | Complete (this document) |
| Five-page Power BI report (per the project requirements document) | In progress |

## Business problem

Patients who book an appointment and do not attend leave clinic slots unused, lengthen waiting lists and make scheduling harder. This project asks:

1. What is the overall no-show rate?
2. Which patient groups, booking patterns, days and neighbourhoods have relatively high no-show rates?
3. How does booking lead time relate to attendance?
4. Do appointments with a recorded SMS reminder differ from those without?
5. What practical steps could management test to reduce no-shows?

The full scope and requirements are in `PROJECT SCOPE AND REQUIREMENTS DOCUMENT.docx`.

## Dataset

- **Source:** [Medical Appointment No Shows](https://www.kaggle.com/datasets/joniarroba/noshowappointments) (Kaggle), appointment records from Brazil.
- **Raw size:** 110,527 rows, 14 columns. The original file is preserved unmodified in `data/`.
- **Appointment dates:** 29 Apr 2016 to 8 Jun 2016 (27 days with data, Monday to Saturday).
- **Final analysis dataset:** 110,521 rows, after removing 1 record with a negative age and 5 records where the appointment date was before the scheduled date.

## Tools

Microsoft Power Query, Power BI, DAX, Microsoft Excel (validation), Python with pandas and SciPy (cross-checks and multi-factor analysis), Git and GitHub.

## Method

### Data cleaning (Power Query)
Documented in [data_quality_report.md](data_quality_report.md). Main steps: type correction, `AppointmentDate` and `ScheduledDate` derived from the timestamps, age groups (Infant, Child, Adolescent, Young Adult, Middle-aged Adult, Older Adult), booking lead time in days and lead-time categories, weekday and month attributes, `AttendanceStatus`, readable SMS labels, and exclusion of the invalid age and invalid lead time records.

### Data model (Power BI)
- **Fact table:** `Appointments`
- **Dimensions:** `Dim Date` (marked as the date table), `Dim Age Group`, `Dim Lead Time`, `Dim Neighbourhood`. Sort orders are set in the model so categories appear in natural order.
- **Measures** (in `_Measures`): Total Appointments, Unique Patients, Total No-Shows, Total Attended, No-Show Rate, Attendance Rate, SMS Appointments, SMS Coverage Rate, Average Lead Time, Average Appointments per Patient, Avg Appointments per Day, Overall No-Show Rate, No-Show Rate vs Overall, Neighbourhood Risk Rank, No-Show Rate 7D Avg, Neighbourhood Volume Status.

### Validation
Measure results were checked against independent calculations from the raw CSV (`powerbi_measure_validation.xlsx`). Analyses that combine several factors at once (SMS by lead time, age group by lead time, patient history) were calculated in Python and can be reproduced with `analysis/stratified_analysis.py`.

## Key performance indicators

| KPI | Value |
|---|---|
| Total appointments | 110,521 |
| Attended | 88,207 (79.81%) |
| No-shows | 22,314 (20.19%) |
| Unique patients | 62,298 |
| Average appointments per patient | 1.77 |
| Appointments with a recorded SMS | 35,482 (32.1%) |

*Figures use the final cleaned dataset. Rates in earlier screenshots may differ by up to 0.01 percentage points because they were taken before the last exclusion.*

## Findings

### 1. Booking lead time is the strongest pattern
The no-show rate rises steadily with the time between booking and appointment.

| Lead time | Appointments | No-show rate |
|---|---|---|
| Same day | 38,562 | 4.65% |
| 1-3 days | 14,675 | 22.89% |
| 4-7 days | 17,510 | 25.20% |
| 8-14 days | 12,025 | 30.47% |
| 15+ days | 27,749 | 32.74% |

Appointments booked 15 or more days ahead are 25% of all appointments but account for **41% of all no-shows**. Same-day appointments are 35% of the volume but only 8% of no-shows, which pulls the overall rate down.

### 2. SMS reminders look worse at first glance, but are associated with fewer no-shows once lead time is considered
Overall, appointments with an SMS had a higher no-show rate (27.57%) than those without (16.70%). This is misleading, because **SMS reminders were only recorded for appointments booked at least 3 days ahead**, and long-lead appointments are missed more often. Comparing like with like:

| Lead time | Without SMS | With SMS | Difference |
|---|---|---|---|
| 1-3 days | 22.99% | 21.30% | -1.7 pts (not significant, only 906 with SMS) |
| 4-7 days | 27.11% | 23.97% | -3.1 pts |
| 8-14 days | 33.76% | 28.11% | -5.6 pts |
| 15+ days | 37.11% | 29.95% | -7.2 pts |

Among appointments booked 3 or more days ahead, the no-show rate was **27.57% with an SMS and 32.69% without** (about 5 points lower). The gap is statistically significant in the 4-7, 8-14 and 15+ day groups. 40.9% of appointments booked 3+ days ahead still had no recorded SMS.

### 3. Younger patients miss more appointments; older adults miss the fewest

| Age group | Appointments | No-show rate |
|---|---|---|
| Adolescent (13-17) | 6,343 | 26.64% |
| Young Adult (18-35) | 25,622 | 23.81% |
| Child (2-12) | 15,223 | 21.36% |
| Middle-aged Adult (36-59) | 36,349 | 19.19% |
| Infant (0-1) | 5,812 | 18.13% |
| Older Adult (60+) | 21,172 | 15.31% |

The age pattern holds across lead-time bands: older adults have the lowest rate in every band beyond same day (18.0% to 22.7%), while adolescents and young adults are highest in most bands.

### 4. The highest-risk segments combine long lead time, young age and no SMS
Among segments with at least 500 appointments:

| Segment | Appointments | No-show rate |
|---|---|---|
| Adolescent, 15+ days, no SMS | 632 | 43.7% |
| Young Adult, 15+ days, no SMS | 2,389 | 43.1% |
| Child, 15+ days, no SMS | 1,541 | 42.5% |

By contrast, same-day appointments are around 3% for middle-aged adults, older adults and infants.

### 5. A patient's earlier no-show is associated with a higher risk
For appointments where the patient had an earlier appointment (on an earlier date) in the data, the no-show rate was **26.9% if they had previously missed one** and **18.9% if they had not** (14,114 and 30,119 appointments). The result is almost unchanged after removing the near-duplicate records. The history window is only about six weeks.

### 6. Some neighbourhoods have both high volume and high no-show rates
Only neighbourhoods with at least 100 appointments are ranked (74 of 81), because very small groups give extreme rates (for example, one neighbourhood has 2 appointments, both missed).

| Neighbourhood | Appointments | No-show rate |
|---|---|---|
| SANTOS DUMONT | 1,276 | 28.92% |
| SANTA CECÍLIA | 448 | 27.46% |
| SANTA CLARA | 506 | 26.48% |
| ITARARÉ | 3,514 | 26.27% |
| JESUS DE NAZARETH | 2,853 | 24.40% |

The neighbourhoods with the most no-shows above what the overall rate would predict are **ITARARÉ (about 214 extra)**, **JESUS DE NAZARETH (about 120)** and **SANTOS DUMONT (about 111)**. SANTA MARTHA (15.84%) and JARDIM DA PENHA (16.28%) are among the lowest rates among the larger neighbourhoods.

### 7. Weekday and gender differences are small
- **Weekday:** Friday 21.23%, Monday 20.64%, Tuesday 20.09%, Wednesday 19.69%, Thursday 19.35%. The spread is under 2 points. Saturday (23.08%) has only 39 appointments and is not reliable.
- **Volume per day:** only 27 of 41 calendar days have data (for example 23, 26 and 27 May are missing), so weekday totals partly reflect how many of each weekday exist. Average appointments per day with data: Monday 4,543, Tuesday 4,273, Wednesday 4,311, Thursday 4,312, Friday 3,804.
- **Gender:** female 20.31%, male 19.96%. The difference is negligible.

### 8. Other patient characteristics
- **Scholarship** (welfare benefit recipients): 23.74% vs 19.80% for non-recipients. The gap holds in most age groups.
- **Hypertension, diabetes and disability indicator (any non-zero value):** lower no-show rates (17.30%, 18.00% and 18.09%), but these conditions are strongly tied to age, and the hypertension difference shrinks among middle-aged adults and reverses among older adults. Treat them as age effects, not independent factors.
- **Alcoholism:** no difference (20.15% vs 20.19%).

## Recommendations

These are hypotheses to test, since the data is observational (see Limitations).

1. **Focus on long-lead bookings.** Appointments booked 15+ days ahead produce 41% of no-shows. Consider confirmation calls or a second reminder closer to the date for these bookings, and consider offering waiting-list or shorter booking windows where clinically appropriate.
2. **Extend SMS reminders to all bookings made 3+ days ahead, and pilot short-lead reminders.** Roughly 4 in 10 of these appointments had no recorded SMS, and SMS was associated with a 5-point lower no-show rate. Run a controlled pilot (for example, SMS for a random half of the currently uncovered appointments) to find out whether the reminder itself causes the difference.
3. **Target the highest-risk segments first.** Young patients booked 15+ days ahead without an SMS (43% no-show) are the clearest priority. For children and adolescents, reminders may need to reach a parent or guardian.
4. **Use patient history to prioritise follow-up.** A previous missed appointment is associated with a higher chance of another. A simple rule, such as "confirm by phone if the patient previously missed an appointment", could focus staff effort, applied with care for privacy and fairness.
5. **Investigate high-volume, high-rate neighbourhoods.** ITARARÉ, JESUS DE NAZARETH and SANTOS DUMONT are the best candidates for a pilot and for finding out why patients miss (transport, distance, opening hours). This data cannot answer why.
6. **Do not prioritise weekday or gender.** Differences are small. Collect more weeks of data before adjusting weekday scheduling.
7. **Protect short-notice capacity.** Same-day appointments are almost always attended (95.35%). If clinically suitable, keeping more same-day slots may use capacity better than long-range booking. Same-day patients are probably a different group (for example, urgent cases), so this needs testing.

## Limitations

- The data comes from Brazil (2016) and cannot be assumed to apply to a hospital in Kenya or elsewhere.
- The analysis is observational. It shows associations, not causes. For example, the SMS comparison cannot rule out that SMS reminders went to different kinds of patients.
- The rules for who received an SMS are unknown. SMS receipt does not show that the message was read or acted on.
- The data covers six weeks with 27 days of appointments, so it cannot show seasonal patterns or reliable monthly trends.
- The neighbourhood is where the patient lives, not where the clinic is.
- 618 near-duplicate records (same patient, time and outcome but different appointment IDs) were kept because they cannot be told apart from genuine repeat bookings. This affects under 1% of rows and did not change the patient-history result.
- The patient-history finding only covers earlier appointments inside the six-week window.
- Actual financial losses and staff utilisation cannot be calculated without additional hospital data.

## Repository structure

```
.
├── README.md
├── PROJECT SCOPE AND REQUIREMENTS DOCUMENT.docx
├── data_quality_report.md
├── HospitalAppointmentAnalytics.pbix
├── powerbi_measure_validation.xlsx
├── analysis/
│   └── stratified_analysis.py
└── data/
    └── KaggleV2-May-2016.csv
```

## How to reproduce

**Power BI report:** open `HospitalAppointmentAnalytics.pbix`. The file reads the CSV from a local path, so update it first: **Transform data** > select the `Appointments` query > edit the **Source** step to point to `data/KaggleV2-May-2016.csv` on your machine, then **Close & Apply**.

**Multi-factor analysis:**
```bash
pip install pandas scipy
python analysis/stratified_analysis.py
```

## Data source and attribution

Dataset: *Medical Appointment No Shows*, Kaggle, <https://www.kaggle.com/datasets/joniarroba/noshowappointments>. Patient identifiers are treated as analytical IDs and are not displayed in the report.
