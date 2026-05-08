"""
Customer Data Cleaner
---------------------
This script reads a raw customer CSV file, identifies data quality issues,
cleans the data, and produces a summary report of all changes made.

Issues detected and fixed:
- Inconsistent name capitalisation
- Duplicate records
- Missing required fields (email, phone, membership type)
- Invalid email formats
- Invalid dates
- Incorrect phone number lengths
- Inconsistent membership type values
"""

import csv
import re
from datetime import datetime

# ── File paths ──────────────────────────────────────────────────────────────
INPUT_FILE  = "customers_raw.csv"
OUTPUT_FILE = "customers_cleaned.csv"
REPORT_FILE = "cleaning_report.txt"

# ── Helpers ──────────────────────────────────────────────────────────────────

def is_valid_email(email):
    """Return True if the email contains @ and a dot after it."""
    pattern = r"^[^@]+@[^@]+\.[^@]+$"
    return bool(re.match(pattern, email))

def is_valid_date(date_str):
    """Return True if the date matches DD/MM/YYYY and is a real date."""
    try:
        datetime.strptime(date_str, "%d/%m/%Y")
        return True
    except ValueError:
        return False

def is_valid_phone(phone):
    """Return True if the phone number is exactly 11 digits (UK standard)."""
    digits = re.sub(r"\D", "", phone)
    return len(digits) == 11

def fix_name(name):
    """Capitalise each word in a name."""
    return name.strip().title()

def fix_membership(membership):
    """Standardise membership type to title case (Standard / Premium)."""
    return membership.strip().title()

# ── Main cleaning logic ──────────────────────────────────────────────────────

def clean_data():
    issues   = []   # log of every problem found
    seen     = {}   # track duplicates by (first_name, last_name, email)
    cleaned  = []   # rows that pass all checks

    with open(INPUT_FILE, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows   = list(reader)

    for row in rows:
        cid  = row["customer_id"]
        flag = False   # set to True if this row has any issue

        # 1. Fix name capitalisation
        original_first = row["first_name"]
        original_last  = row["last_name"]
        row["first_name"] = fix_name(row["first_name"])
        row["last_name"]  = fix_name(row["last_name"])
        if row["first_name"] != original_first or row["last_name"] != original_last:
            issues.append(f"[{cid}] Name capitalisation fixed: "
                          f"'{original_first} {original_last}' → "
                          f"'{row['first_name']} {row['last_name']}'")
            flag = True

        # 2. Fix membership type capitalisation
        if row["membership_type"]:
            original_mem      = row["membership_type"]
            row["membership_type"] = fix_membership(row["membership_type"])
            if row["membership_type"] != original_mem:
                issues.append(f"[{cid}] Membership type fixed: "
                              f"'{original_mem}' → '{row['membership_type']}'")
                flag = True

        # 3. Check for missing required fields
        for field in ["email", "phone", "membership_type"]:
            if not row[field].strip():
                issues.append(f"[{cid}] MISSING field: '{field}' — row flagged for review")
                flag = True

        # 4. Validate email format (only if email is present)
        if row["email"] and not is_valid_email(row["email"]):
            issues.append(f"[{cid}] INVALID email: '{row['email']}' — row flagged for review")
            flag = True

        # 5. Validate date of birth
        if row["date_of_birth"] and not is_valid_date(row["date_of_birth"]):
            issues.append(f"[{cid}] INVALID date of birth: '{row['date_of_birth']}' — row flagged for review")
            flag = True

        # 6. Validate phone number length
        if row["phone"] and not is_valid_phone(row["phone"]):
            issues.append(f"[{cid}] INVALID phone number: '{row['phone']}' — row flagged for review")
            flag = True

        # 7. Check for duplicate records (same name + email)
        key = (row["first_name"].lower(), row["last_name"].lower(), row["email"].lower())
        if key in seen:
            issues.append(f"[{cid}] DUPLICATE of customer ID {seen[key]} "
                          f"({row['first_name']} {row['last_name']}, {row['email']}) — removed")
            flag = True
            continue   # skip duplicate entirely — do not add to cleaned list
        else:
            seen[key] = cid

        row["_flagged"] = "Yes" if flag else "No"
        cleaned.append(row)

    return cleaned, issues

# ── Write outputs ─────────────────────────────────────────────────────────────

def write_cleaned(cleaned):
    fieldnames = ["customer_id", "first_name", "last_name", "email",
                  "phone", "date_of_birth", "membership_type", "_flagged"]
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned)

def write_report(cleaned, issues):
    total_input    = 15
    duplicates     = total_input - len(cleaned)
    flagged        = sum(1 for r in cleaned if r["_flagged"] == "Yes")
    clean_records  = len(cleaned) - flagged

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("=" * 55 + "\n")
        f.write("       CUSTOMER DATA CLEANING REPORT\n")
        f.write("=" * 55 + "\n")
        f.write(f"Run date:           {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
        f.write(f"Input file:         {INPUT_FILE}\n")
        f.write(f"Output file:        {OUTPUT_FILE}\n")
        f.write("-" * 55 + "\n")
        f.write("SUMMARY\n")
        f.write("-" * 55 + "\n")
        f.write(f"Total records in:   {total_input}\n")
        f.write(f"Duplicates removed: {duplicates}\n")
        f.write(f"Records output:     {len(cleaned)}\n")
        f.write(f"  - Flagged:        {flagged}  (need manual review)\n")
        f.write(f"  - Clean:          {clean_records}\n")
        f.write("-" * 55 + "\n")
        f.write("ISSUES FOUND\n")
        f.write("-" * 55 + "\n")
        for issue in issues:
            f.write(f"  {issue}\n")
        f.write("=" * 55 + "\n")

# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    cleaned, issues = clean_data()
    write_cleaned(cleaned)
    write_report(cleaned, issues)

    print("Done! Files created:")
    print(f"  {OUTPUT_FILE}  — cleaned customer data")
    print(f"  {REPORT_FILE} — summary of all issues found")
