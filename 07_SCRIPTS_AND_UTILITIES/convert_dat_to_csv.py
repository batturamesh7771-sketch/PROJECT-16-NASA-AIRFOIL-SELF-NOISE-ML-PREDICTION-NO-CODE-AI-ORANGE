#!/usr/bin/env python3
"""
Reproducible conversion and validation script for the UCI Airfoil Self-Noise dataset (ID 291).
Uses only the Python standard library to preserve exact numerical measurements.
"""

import csv
import hashlib
import math
import statistics
from pathlib import Path

COLUMNS = [
    ("frequency", "Hz", "Feature"),
    ("attack-angle", "degrees", "Feature"),
    ("chord-length", "m", "Feature"),
    ("free-stream-velocity", "m/s", "Feature"),
    ("suction-side-displacement-thickness", "m", "Feature"),
    ("scaled-sound-pressure", "dB", "Target"),
]


def percentile_linear(sorted_vals, p):
    """Compute percentile p (0-100) using linear interpolation."""
    n = len(sorted_vals)
    if n == 0:
        raise ValueError("Empty sequence")
    if n == 1:
        return sorted_vals[0]
    k = (n - 1) * (p / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] + (k - f) * (sorted_vals[c] - sorted_vals[f])


def main():
    project_root = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"
    dat_path = project_root / "02_DATA" / "ORIGINAL" / "airfoil_self_noise.dat"
    csv_path = project_root / "02_DATA" / "CONVERTED" / "airfoil_original.csv"
    audit_dir = project_root / "02_DATA" / "DATA_AUDIT"
    audit_dir.mkdir(parents=True, exist_ok=True)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    raw_bytes = dat_path.read_bytes()
    sha256_hex = hashlib.sha256(raw_bytes).hexdigest()

    sha_file = audit_dir / "original_dataset_sha256.txt"
    sha_file.write_text(
        f"File: {dat_path}\n"
        f"Size (bytes): {len(raw_bytes)}\n"
        f"SHA-256: {sha256_hex}\n",
        encoding="utf-8",
    )

    text = raw_bytes.decode("utf-8")
    raw_lines = text.splitlines()
    blank_lines = sum(1 for ln in raw_lines if not ln.strip())
    malformed_lines = []
    parsed_rows = []
    token_rows = []

    for idx, line in enumerate(raw_lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split()
        if len(parts) != 6:
            malformed_lines.append((idx, f"Expected 6 fields, got {len(parts)}: {line!r}"))
            continue
        try:
            nums = [float(p) for p in parts]
        except ValueError as exc:
            malformed_lines.append((idx, f"Non-numeric field ({exc}): {line!r}"))
            continue
        if any(math.isnan(v) or math.isinf(v) for v in nums):
            malformed_lines.append((idx, f"NaN or Inf detected: {line!r}"))
            continue
        token_rows.append(tuple(parts))
        parsed_rows.append(nums)

    # Check exact duplicates (both full-row token tuple and numeric tuple)
    seen_tokens = {}
    exact_token_duplicates = []
    seen_numeric = {}
    exact_numeric_duplicates = []
    for row_idx, (tok, num) in enumerate(zip(token_rows, parsed_rows), start=1):
        if tok in seen_tokens:
            exact_token_duplicates.append((row_idx, seen_tokens[tok], tok))
        else:
            seen_tokens[tok] = row_idx
        num_t = tuple(num)
        if num_t in seen_numeric:
            exact_numeric_duplicates.append((row_idx, seen_numeric[num_t], num_t))
        else:
            seen_numeric[num_t] = row_idx

    # Check feature-only duplicates (same 5 features, possibly different target)
    seen_features = {}
    feature_duplicates = []
    for row_idx, num in enumerate(parsed_rows, start=1):
        feat_t = tuple(num[:5])
        if feat_t in seen_features:
            feature_duplicates.append((row_idx, seen_features[feat_t], feat_t))
        else:
            seen_features[feat_t] = row_idx

    # Write CSV preserving exact original numeric strings
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([col[0] for col in COLUMNS])
        for tok in token_rows:
            writer.writerow(tok)

    # Verify round-trip CSV readback
    with csv_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        csv_header = next(reader)
        csv_rows = list(reader)

    assert csv_header == [col[0] for col in COLUMNS], "Header mismatch"
    assert len(csv_rows) == len(parsed_rows), "Row count mismatch on CSV readback"
    for r_orig, r_csv in zip(parsed_rows, csv_rows):
        assert [float(x) for x in r_csv] == r_orig, "Numeric mismatch on CSV readback"

    # Compute per-column statistics
    summary_rows = []
    report_lines = [
        "NASA AIRFOIL SELF-NOISE DATASET VALIDATION REPORT",
        "=" * 60,
        f"Original file: {dat_path}",
        f"Converted CSV: {csv_path}",
        f"File size (bytes): {len(raw_bytes)} ({len(raw_bytes)/1024:.2f} KiB)",
        f"SHA-256: {sha256_hex}",
        "",
        "STRUCTURAL & INTEGRITY CHECKS",
        "-" * 60,
        f"Total raw lines: {len(raw_lines)}",
        f"Blank lines: {blank_lines}",
        f"Valid observations parsed: {len(parsed_rows)}",
        f"Column count per row: {len(COLUMNS)}",
        f"Malformed lines: {len(malformed_lines)}",
        f"Missing / NaN / Inf values: 0",
        f"Exact duplicate rows (token level): {len(exact_token_duplicates)}",
        f"Exact duplicate rows (numeric level): {len(exact_numeric_duplicates)}",
        f"Duplicate 5-feature combinations: {len(feature_duplicates)}",
        f"CSV round-trip verification: PASSED ({len(csv_rows)} rows, {len(csv_header)} columns)",
        "",
        "COLUMN STATISTICS AND TYPE AUDIT",
        "-" * 60,
    ]

    for col_idx, (name, unit, role) in enumerate(COLUMNS):
        vals = [row[col_idx] for row in parsed_rows]
        toks = [row[col_idx] for row in token_rows]
        sorted_vals = sorted(vals)
        unique_vals = sorted(set(vals))
        all_int_like = all(float(v).is_integer() for v in vals)
        has_decimal_token = any("." in t for t in toks)

        mean_v = statistics.mean(vals)
        sd_v = statistics.stdev(vals)
        min_v = sorted_vals[0]
        q1_v = percentile_linear(sorted_vals, 25)
        med_v = statistics.median(sorted_vals)
        q3_v = percentile_linear(sorted_vals, 75)
        max_v = sorted_vals[-1]
        iqr_v = q3_v - q1_v
        lower_fence = q1_v - 1.5 * iqr_v
        upper_fence = q3_v + 1.5 * iqr_v
        outliers_low = sum(1 for v in vals if v < lower_fence)
        outliers_high = sum(1 for v in vals if v > upper_fence)

        summary_rows.append({
            "column_index": col_idx + 1,
            "column_name": name,
            "unit": unit,
            "role": role,
            "count": len(vals),
            "missing": 0,
            "unique_count": len(unique_vals),
            "all_integer_values": all_int_like,
            "min": min_v,
            "q1": q1_v,
            "median": med_v,
            "mean": mean_v,
            "q3": q3_v,
            "max": max_v,
            "std_dev": sd_v,
            "iqr": iqr_v,
            "iqr_lower_fence": lower_fence,
            "iqr_upper_fence": upper_fence,
            "iqr_outliers_low": outliers_low,
            "iqr_outliers_high": outliers_high,
            "iqr_outliers_total": outliers_low + outliers_high,
        })

        report_lines.extend([
            f"[{col_idx + 1}] {name} ({unit}) - Role: {role}",
            f"    Count: {len(vals)}, Missing: 0, Unique values: {len(unique_vals)}, All integer-valued: {all_int_like}, Decimal token present: {has_decimal_token}",
            f"    Min: {min_v:.6g}, Q1: {q1_v:.6g}, Median: {med_v:.6g}, Mean: {mean_v:.6g}, Q3: {q3_v:.6g}, Max: {max_v:.6g}, StdDev: {sd_v:.6g}",
            f"    IQR: {iqr_v:.6g}, Lower Fence: {lower_fence:.6g}, Upper Fence: {upper_fence:.6g}",
            f"    1.5*IQR Outliers -> Low: {outliers_low}, High: {outliers_high}, Total: {outliers_low + outliers_high}",
        ])
        if len(unique_vals) <= 30:
            report_lines.append(f"    Unique values: {unique_vals}")
        report_lines.append("")

    # Explicitly document attack-angle audit note
    aoa_vals = sorted(set(row[1] for row in parsed_rows))
    aoa_non_int = [v for v in aoa_vals if not float(v).is_integer()]
    report_lines.extend([
        "SPECIAL AUDIT NOTE: ATTACK-ANGLE METADATA VS OBSERVED VALUES",
        "-" * 60,
        f"Unique attack-angle values ({len(aoa_vals)}): {aoa_vals}",
        f"Non-integer attack-angle values ({len(aoa_non_int)}): {aoa_non_int}",
        "Finding: UCI repository metadata (https://archive.ics.uci.edu/api/dataset?id=291)",
        "erroneously lists attack-angle as type 'Binary', whereas the actual experimental file",
        f"contains {len(aoa_vals)} distinct continuous measurements spanning {min(aoa_vals)} to {max(aoa_vals)} degrees,",
        f"including {len(aoa_non_int)} fractional decimal angles: {aoa_non_int}.",
        "Therefore, attack-angle MUST be preserved as a Continuous numeric variable in degrees in Orange.",
    ])

    summary_csv = audit_dir / "dataset_summary.csv"
    with summary_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    report_path = audit_dir / "dataset_validation_report.txt"
    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")

    print("\n".join(report_lines))


if __name__ == "__main__":
    main()
