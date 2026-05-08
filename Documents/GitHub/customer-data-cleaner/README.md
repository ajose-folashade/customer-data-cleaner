# Customer Data Cleaner

This is a Python project that reads a raw customer CSV file, identifies data quality issues, cleans the data, and produces a report of all changes made.

It was built to demonstrate practical data quality and database administration skills.

---

## What it does

The script scans every record in the input file and checks for:

- **Duplicate records** — same name and email appearing more than once
- **Missing required fields** — email, phone number, or membership type left blank
- **Invalid email format** — e.g. missing @ symbol
- **Invalid dates** — e.g. 45/13/1989 or 29/02/1993 (not a real date)
- **Incorrect phone number length** — UK numbers should be 11 digits
- **Inconsistent capitalisation** — e.g. `MICHAEL` or `sarah` corrected to `Michael` / `Sarah`
- **Inconsistent values** — e.g. `standard` standardised to `Standard`

Duplicate records are removed entirely. All other problem records are kept but flagged for manual review, so nothing is silently lost.

---

## Files

| File | Description |
|---|---|
| `customers_raw.csv` | Raw input data with intentional errors |
| `clean_customers.py` | Main cleaning script |
| `customers_cleaned.csv` | Output file generated after running the script |
| `cleaning_report.txt` | Summary report of all issues found |

---


```
python clean_customers.py
```

Two files will be created: `customers_cleaned.csv` and `cleaning_report.txt`

---

## Example report output

```
=======================================================
       CUSTOMER DATA CLEANING REPORT
=======================================================
Total records in:   15
Duplicates removed: 2
Records output:     13
  - Flagged:        11  (need manual review)
  - Clean:          2
-------------------------------------------------------
ISSUES FOUND
-------------------------------------------------------
  [1002] Name capitalisation fixed: 'sarah jones' → 'Sarah Jones'
  [1003] MISSING field: 'phone' — row flagged for review
  [1004] INVALID email: 'emily.davisATgmail.com' — row flagged for review
  [1005] DUPLICATE of customer ID 1001 (James Wilson) — removed
  [1008] INVALID date of birth: '45/13/1989' — row flagged for review
  ...
=======================================================
```

---

## Why I built this

This project reflects the kind of data quality work involved in database administration — identifying duplicates, errors, and omissions in customer records, and ensuring data remains accurate and consistent across systems.
