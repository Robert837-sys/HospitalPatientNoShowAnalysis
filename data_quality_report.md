# Data Quality Report

**Project:** Hospital Patient Appointment & No-Show Analytics
**Source file:** `data/KaggleV2-May-2016.csv` (original, unmodified)
**Profiled:** 110,527 rows, 14 columns

## 1. Summary

| Check | Result | Action |
|---|---|---|
| Missing / null values | None in any column | None needed |
| Blank strings | None | None needed |
| Duplicate `AppointmentID` | 0 | None needed |
| Fully duplicated rows | 0 | None needed |
| Same record under different `AppointmentID` | 618 extra rows (581 groups) | Kept, see 2.1 |
| Negative age | 1 row (`Age = -1`) | Removed |
| Age = 0 | 3,539 rows | Kept (valid for infants under 1 year) |
| Age above 100 | 7 rows (values 102 and 115) | Kept (implausible but possible, no basis to remove) |
| Appointment date before scheduled date | 5 rows | Removed |
| `PatientId` in scientific notation | 5 rows (e.g. `9377952927E-5`) | Kept as text, see 2.2 |
| `Handcap` values above 1 | 199 rows (values 2, 3, 4) | Kept, see 2.3 |
| Categorical consistency (`Gender`, `No-show`, binary flags) | Clean: only F/M, Yes/No, 0/1 | None needed |
| `Neighbourhood` consistency | 81 distinct values, no case or spacing problems | None needed |
| Date formats | `ScheduledDay` has a timestamp, `AppointmentDay` is always midnight | Lead time calculated on dates only |

## 2. Findings and decisions

### 2.1 Near-duplicate appointments
618 rows match another row on every field except `AppointmentID` (same patient, same scheduled timestamp, same appointment day, same outcome). They have distinct appointment IDs, so they may be genuine multiple bookings, or double-entry. **Decision:** keep them, because the data gives no reliable way to tell the two apart. Impact: at most 618 of 110,527 rows (about 0.6%).

### 2.2 PatientId format
Five IDs appear in scientific notation (e.g. `9377952927E-5`), which comes from the original export. `PatientId` is kept as **text** so values are not altered, and it is used only for distinct counts, not displayed on the dashboard.

### 2.3 Handcap
The field is documented as a disability indicator, but holds values 0 to 4 (most likely a count or level). **Decision:** keep the original values and do not treat the field as a Yes/No flag.

### 2.4 Invalid age
One record has `Age = -1`. Removed in Power Query (Age Group = "Invalid Age", filtered out).

### 2.5 Appointment date before scheduled date
Five records have a negative booking lead time (all five are no-shows). Removed in Power Query (LeadTimeCategory = "Invalid Lead Time", filtered out).

### 2.6 Data coverage
- Appointment dates: 29 Apr 2016 to 8 Jun 2016 (about six weeks).
- Scheduled dates: 10 Nov 2015 to 8 Jun 2016.
- Appointments fall on Monday to Saturday. There are none on Sunday, and only 39 on Saturday, so Saturday rates are unreliable.
- Monthly trends cover only three partial months (April has 2 days, June has 8), so they should not be read as seasonal.

## 3. Rows after cleaning

| Step | Rows |
|---|---|
| Raw file | 110,527 |
| Removed: invalid age | 1 |
| Removed: invalid lead time | 5 |
| **Final dataset** | **110,521** |

## 4. Limitations
- Overall no-show rate is 20.19% on the raw data and does not change materially after the exclusions.
- Neighbourhoods with very few appointments (for example, 2) produce extreme rates, so rankings use a minimum volume of 100 appointments.
