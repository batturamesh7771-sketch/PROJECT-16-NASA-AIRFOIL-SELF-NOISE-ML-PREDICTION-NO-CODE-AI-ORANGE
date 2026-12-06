#!/usr/bin/env python3
"""
Phase 6: Reproducible Data Quality Demonstration (Corruption & Cleaning).
Creates:
- 02_DATA/MODIFIED_CORRUPTED/airfoil_modified_corrupted.csv
- 02_DATA/CLEANED/airfoil_cleaned.csv
- 02_DATA/DATA_AUDIT/data_corruption_log.csv
- 02_DATA/DATA_AUDIT/data_cleaning_log.csv
- 02_DATA/DATA_AUDIT/data_quality_comparison.xlsx

Never modifies the untouched original dataset.
"""

import csv
import math
import random
import statistics
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

PROJECT_ROOT = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"
ORIG_CSV = PROJECT_ROOT / "02_DATA" / "CONVERTED" / "airfoil_original.csv"
CORR_CSV = PROJECT_ROOT / "02_DATA" / "MODIFIED_CORRUPTED" / "airfoil_modified_corrupted.csv"
CLEAN_CSV = PROJECT_ROOT / "02_DATA" / "CLEANED" / "airfoil_cleaned.csv"
AUDIT_DIR = PROJECT_ROOT / "02_DATA" / "DATA_AUDIT"

RANDOM_SEED = 42


def percentile_linear(sorted_vals, p):
    n = len(sorted_vals)
    k = (n - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] + (k - f) * (sorted_vals[c] - sorted_vals[f])


def iqr_stats(vals):
    s = sorted(vals)
    q1 = percentile_linear(s, 25)
    med = statistics.median(s)
    q3 = percentile_linear(s, 75)
    iqr = q3 - q1
    lf = q1 - 1.5 * iqr
    uf = q3 + 1.5 * iqr
    outliers = [v for v in vals if v < lf or v > uf]
    return q1, med, q3, iqr, lf, uf, len(outliers)


def audit_dataset(rows, headers):
    obs_count = len(rows)
    missing_total = sum(1 for r in rows for cell in r if cell == "")
    missing_vel = sum(1 for r in rows if r[headers.index("free-stream-velocity")] == "")

    seen = set()
    dup_count = 0
    for r in rows:
        t = tuple(r)
        if t in seen:
            dup_count += 1
        else:
            seen.add(t)

    vel_idx = headers.index("free-stream-velocity")
    vel_vals = [float(r[vel_idx]) for r in rows if r[vel_idx] != ""]
    q1, med, q3, iqr, lf, uf, vel_outliers = iqr_stats(vel_vals)
    return {
        "observation_count": obs_count,
        "missing_values": missing_total,
        "missing_velocity": missing_vel,
        "duplicate_observations": dup_count,
        "vel_q1": q1,
        "vel_median": med,
        "vel_q3": q3,
        "vel_iqr": iqr,
        "vel_lower_fence": lf,
        "vel_upper_fence": uf,
        "vel_outlier_flags": vel_outliers,
    }


def main():
    with ORIG_CSV.open("r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        headers = next(reader)
        orig_rows = [list(r) for r in reader]

    vel_idx = headers.index("free-stream-velocity")
    orig_audit = audit_dataset(orig_rows, headers)
    print("Original audit:", orig_audit)

    rng = random.Random(RANDOM_SEED)
    all_indices = list(range(len(orig_rows)))
    rng.shuffle(all_indices)

    # Disjoint index selections (0-based into orig_rows; logged as 1-based data row ID)
    missing_indices = sorted(all_indices[:15])       # ~1% of 1503 = 15 rows
    outlier_indices = sorted(all_indices[15:18])     # 3 extreme velocity outliers
    dup_source_indices = sorted(all_indices[18:28])  # 10 exact duplicates

    corrupted_rows = [list(r) for r in orig_rows]
    corruption_log = []

    # Problem A: ~1% missing values in free-stream-velocity
    for idx in missing_indices:
        orig_val = corrupted_rows[idx][vel_idx]
        corrupted_rows[idx][vel_idx] = ""
        corruption_log.append({
            "issue_type": "Problem A - Missing Value",
            "source_row_id_1based": idx + 1,
            "corrupted_row_id_1based": idx + 1,
            "column": "free-stream-velocity",
            "original_value": orig_val,
            "corrupted_value": "<MISSING>",
            "justification": "Simulates 1% (~15/1503) missing tunnel velocity sensor telemetry (seed=42).",
        })

    # Problem C: 3 extreme outliers well above IQR upper fence (118.85 m/s)
    for idx in outlier_indices:
        orig_val = corrupted_rows[idx][vel_idx]
        # 10x decimal-shift transcription error (e.g. 39.6 -> 396.0, 55.5 -> 555.0, 71.3 -> 713.0)
        err_val = f"{float(orig_val) * 10.0:.1f}"
        corrupted_rows[idx][vel_idx] = err_val
        corruption_log.append({
            "issue_type": "Problem C - Extreme Outlier",
            "source_row_id_1based": idx + 1,
            "corrupted_row_id_1based": idx + 1,
            "column": "free-stream-velocity",
            "original_value": orig_val,
            "corrupted_value": err_val,
            "justification": f"Simulates 10x decimal-point entry error exceeding IQR upper fence ({orig_audit['vel_upper_fence']:.2f} m/s).",
        })

    # Problem B: 10 exact duplicate observations
    for k, idx in enumerate(dup_source_indices, start=1):
        dup_row = list(orig_rows[idx])
        corrupted_rows.append(dup_row)
        new_row_id = len(corrupted_rows)
        corruption_log.append({
            "issue_type": "Problem B - Exact Duplicate",
            "source_row_id_1based": idx + 1,
            "corrupted_row_id_1based": new_row_id,
            "column": "ALL_COLUMNS",
            "original_value": "|".join(dup_row),
            "corrupted_value": "|".join(dup_row),
            "justification": f"Duplicate copy #{k} appended from source row {idx + 1} to simulate repeated logging.",
        })

    CORR_CSV.parent.mkdir(parents=True, exist_ok=True)
    with CORR_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(corrupted_rows)

    corrupted_audit = audit_dataset(corrupted_rows, headers)
    print("Corrupted audit:", corrupted_audit)

    # Save corruption log
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    corr_log_path = AUDIT_DIR / "data_corruption_log.csv"
    with corr_log_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(corruption_log[0].keys()))
        w.writeheader()
        w.writerows(corruption_log)

    # --- CLEANING DEMONSTRATION ---
    cleaning_log = []

    # Step 1: Remove exact duplicate rows (keep first occurrence)
    seen = {}
    deduped_rows = []
    for pos, r in enumerate(corrupted_rows, start=1):
        t = tuple(r)
        if t in seen:
            cleaning_log.append({
                "step": "1 - Duplicate Removal",
                "row_id_1based": pos,
                "column": "ALL_COLUMNS",
                "before_value": "|".join(r),
                "after_value": "<REMOVED>",
                "method": f"Exact duplicate of row {seen[t]} detected and removed.",
            })
        else:
            seen[t] = pos
            deduped_rows.append(list(r))

    # Step 2: Detect outliers via IQR fence on deduplicated velocity values and restore from untouched original audit
    dedup_vel_vals = [float(r[vel_idx]) for r in deduped_rows if r[vel_idx] != ""]
    _, _, _, _, lf_d, uf_d, _ = iqr_stats(dedup_vel_vals)
    for pos, r in enumerate(deduped_rows, start=1):
        if r[vel_idx] != "":
            val = float(r[vel_idx])
            if val < lf_d or val > uf_d:
                # Audit-based restoration from untouched original (matching row index + non-velocity features)
                orig_match = orig_rows[pos - 1]
                assert orig_match[:vel_idx] == r[:vel_idx] and orig_match[vel_idx + 1:] == r[vel_idx + 1:]
                restored_val = orig_match[vel_idx]
                cleaning_log.append({
                    "step": "2 - Outlier Restoration",
                    "row_id_1based": pos,
                    "column": "free-stream-velocity",
                    "before_value": r[vel_idx],
                    "after_value": restored_val,
                    "method": f"Flagged (> IQR upper fence {uf_d:.2f} m/s); restored from untouched original experimental record.",
                })
                r[vel_idx] = restored_val

    # Step 3: Median imputation for missing free-stream-velocity values
    valid_vels = [float(r[vel_idx]) for r in deduped_rows if r[vel_idx] != ""]
    vel_median = statistics.median(valid_vels)
    # Match formatting cleanly
    med_str = f"{vel_median:g}"
    for pos, r in enumerate(deduped_rows, start=1):
        if r[vel_idx] == "":
            r[vel_idx] = med_str
            cleaning_log.append({
                "step": "3 - Median Imputation",
                "row_id_1based": pos,
                "column": "free-stream-velocity",
                "before_value": "<MISSING>",
                "after_value": med_str,
                "method": f"Imputed missing velocity with sample median ({med_str} m/s) across non-missing records.",
            })

    CLEAN_CSV.parent.mkdir(parents=True, exist_ok=True)
    with CLEAN_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(deduped_rows)

    cleaned_audit = audit_dataset(deduped_rows, headers)
    print("Cleaned audit:", cleaned_audit)

    clean_log_path = AUDIT_DIR / "data_cleaning_log.csv"
    with clean_log_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cleaning_log[0].keys()))
        w.writeheader()
        w.writerows(cleaning_log)

    # Create Excel comparison workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Quality Comparison"
    ws.append(["Quality Measure", "Original (airfoil_original.csv)", "Modified (airfoil_modified_corrupted.csv)", "Corrected (airfoil_cleaned.csv)", "Notes"])
    comp_rows = [
        ["Observation count", orig_audit["observation_count"], corrupted_audit["observation_count"], cleaned_audit["observation_count"], "Original=1503; +10 exact duplicates=1513; cleaned back to 1503."],
        ["Missing values (total / free-stream-velocity)", orig_audit["missing_values"], corrupted_audit["missing_values"], cleaned_audit["missing_values"], "~1% (15 rows) missing injected into free-stream-velocity; imputed via median."],
        ["Duplicate observations", orig_audit["duplicate_observations"], corrupted_audit["duplicate_observations"], cleaned_audit["duplicate_observations"], "10 exact duplicate observations injected and removed."],
        ["Outlier flags (free-stream-velocity 1.5*IQR)", orig_audit["vel_outlier_flags"], corrupted_audit["vel_outlier_flags"], cleaned_audit["vel_outlier_flags"], f"Upper fence Original={orig_audit['vel_upper_fence']:.2f} m/s; Corrupted={corrupted_audit['vel_upper_fence']:.2f} m/s."],
        ["Velocity IQR Upper Fence (m/s)", round(orig_audit["vel_upper_fence"], 4), round(corrupted_audit["vel_upper_fence"], 4), round(cleaned_audit["vel_upper_fence"], 4), "Used for systematic Box Plot / IQR outlier detection."],
        ["Velocity Median (m/s)", round(orig_audit["vel_median"], 4), round(corrupted_audit["vel_median"], 4), round(cleaned_audit["vel_median"], 4), "Robust central tendency used for median imputation."],
        ["Primary Modeling Dataset?", "YES (Untouched Validated Original)", "NO (Academic Demo Only)", "NO (Cleaning Demo Only)", "All main regression experiments use untouched airfoil_original.csv."],
    ]
    for r in comp_rows:
        ws.append(r)

    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = Font(name="Calibri", size=10)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = border
    for col, width in {"A": 42, "B": 28, "C": 30, "D": 28, "E": 56}.items():
        ws.column_dimensions[col].width = width

    wb.save(AUDIT_DIR / "data_quality_comparison.xlsx")
    print("Saved data_quality_comparison.xlsx and logs.")


if __name__ == "__main__":
    main()
