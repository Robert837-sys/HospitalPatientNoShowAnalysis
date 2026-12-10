"""
Reproduces the analyses in README.md that need more than one filter at a time
(SMS by lead time, age group by lead time, health flags, patient history).

Usage (from the repository root):
    python analysis/stratified_analysis.py

Applies the same exclusions as the Power Query solution:
  - Age < 0
  - Appointment date before scheduled date (negative lead time)
"""
import pandas as pd
from scipy.stats import chi2_contingency

CSV = "data/KaggleV2-May-2016.csv"
LEAD_BINS = [-1, 0, 3, 7, 14, 10**6]
LEAD_LABELS = ["Same Day", "1-3 Days", "4-7 Days", "8-14 Days", "15+ Days"]
AGE_LABELS = ["Infant", "Child", "Adolescent", "Young Adult", "Middle-aged Adult", "Older Adult"]


def age_group(age):
    if age <= 1: return "Infant"
    if age <= 12: return "Child"
    if age <= 17: return "Adolescent"
    if age <= 35: return "Young Adult"
    if age <= 59: return "Middle-aged Adult"
    return "Older Adult"


df = pd.read_csv(CSV, dtype=str)
df["Age"] = df["Age"].astype(int)
sched = pd.to_datetime(df["ScheduledDay"], utc=True).dt.tz_localize(None).dt.normalize()
appt = pd.to_datetime(df["AppointmentDay"], utc=True).dt.tz_localize(None).dt.normalize()
df["lead"] = (appt - sched).dt.days
df["appt_date"] = appt
df["noshow"] = (df["No-show"] == "Yes").astype(int)

d = df[(df["Age"] >= 0) & (df["lead"] >= 0)].copy()
d["sms"] = d["SMS_received"].astype(int)
d["lead_cat"] = pd.cut(d["lead"], LEAD_BINS, labels=LEAD_LABELS)
d["age_group"] = d["Age"].map(age_group)
print(f"Rows: {len(d):,} | No-show rate: {d['noshow'].mean():.2%}\n")

# 1. SMS vs no SMS within each lead-time band
print("SMS effect within lead-time bands (no-show rate)")
t = d.groupby(["lead_cat", "sms"], observed=True)["noshow"].agg(["size", "mean"]).unstack()
print(t.round(4), "\n")
for band in LEAD_LABELS[1:]:
    z = d[d["lead_cat"] == band]
    p = chi2_contingency(pd.crosstab(z["sms"], z["noshow"]))[1]
    print(f"  {band}: chi-square p = {p:.2g}")
z = d[d["lead"] >= 3]
print("\nAppointments booked 3+ days ahead (SMS is only ever sent from 3 days):")
print(z.groupby("sms")["noshow"].agg(["size", "mean"]).round(4), "\n")

# 2. Age group x lead time
print("No-show rate (%) by age group and lead time")
m = d.pivot_table(index="age_group", columns="lead_cat", values="noshow", aggfunc="mean", observed=True)
print((m * 100).round(1).reindex(AGE_LABELS), "\n")

# 3. Health and benefit flags
d["Handcap_any"] = (d["Handcap"].astype(int) > 0).astype(int)
for col in ["Scholarship", "Hipertension", "Diabetes", "Alcoholism", "Handcap_any"]:
    d[col] = d[col].astype(int)
    print(col, d.groupby(col)["noshow"].agg(["size", "mean"]).round(4).to_dict("index"))

# 4. Patient history: earlier appointment date with a no-show
g = d.groupby(["PatientId", "appt_date"])["noshow"].agg(["sum", "size"]).reset_index()
g = g.sort_values(["PatientId", "appt_date"])
g["prior_noshows"] = g.groupby("PatientId")["sum"].cumsum() - g["sum"]
g["prior_appts"] = g.groupby("PatientId")["size"].cumsum() - g["size"]
h = d.merge(g[["PatientId", "appt_date", "prior_noshows", "prior_appts"]], on=["PatientId", "appt_date"])
h = h[h["prior_appts"] > 0]
print("\nPatients with an earlier appointment in the data:")
print("  had a prior no-show:", h[h["prior_noshows"] > 0]["noshow"].agg(["size", "mean"]).round(4).to_dict())
print("  no prior no-show:   ", h[h["prior_noshows"] == 0]["noshow"].agg(["size", "mean"]).round(4).to_dict())
