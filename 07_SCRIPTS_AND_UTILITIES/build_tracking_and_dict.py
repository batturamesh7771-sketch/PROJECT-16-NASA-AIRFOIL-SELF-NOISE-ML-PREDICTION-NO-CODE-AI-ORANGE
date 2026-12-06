#!/usr/bin/env python3
"""
Create 02_DATA/DATA_AUDIT/data_dictionary.xlsx,
01_PROJECT_MANAGEMENT/ASSIGNMENT_COMPLIANCE_MATRIX.xlsx,
and 01_PROJECT_MANAGEMENT/PROGRESS_LEDGER.csv.
Run using Orange's Python environment (which includes openpyxl).
"""

import csv
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

PROJECT_ROOT = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"


def style_sheet(ws, col_widths, header_fill_hex="1F4E78"):
    header_fill = PatternFill(start_color=header_fill_hex, end_color=header_fill_hex, fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = body_font
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = border

    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = width
    ws.freeze_panes = "A2"


def build_data_dictionary():
    summary_csv = PROJECT_ROOT / "02_DATA" / "DATA_AUDIT" / "dataset_summary.csv"
    with summary_csv.open("r", encoding="utf-8") as f:
        stats = {row["column_name"]: row for row in csv.DictReader(f)}

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Data Dictionary"
    headers = [
        "Column #",
        "Variable Name",
        "Unit",
        "ML Role",
        "UCI Summary Type",
        "Observed Data Type",
        "Orange Variable Type",
        "Unique Values",
        "Missing Count",
        "Min",
        "Median",
        "Mean",
        "Max",
        "Engineering Description & Audit Notes",
    ]
    ws.append(headers)

    descriptions = {
        "frequency": (
            "Integer",
            "Integer (21 1/3-octave bands)",
            "Continuous (Numeric)",
            "Acoustic measurement frequency in one-third octave center bands (200 Hz to 20,000 Hz).",
        ),
        "attack-angle": (
            "Binary (per UCI dataset metadata table)",
            "Floating-point decimal (27 unique values, 0.0 to 22.2 deg; 23 fractional)",
            "Continuous (Numeric)",
            "Geometric angle of attack between the NACA 0012 airfoil chord line and free-stream flow. "
            "Audit note: UCI metadata (API/page) lists type 'Binary', whereas the raw .dat file contains "
            "27 continuous numeric angles in degrees (0.0 to 22.2 deg; 23 fractional), so it is preserved as Continuous numeric in Orange.",
        ),
        "chord-length": (
            "Continuous",
            "Floating-point decimal (6 discrete lengths)",
            "Continuous (Numeric)",
            "Airfoil chord length c in meters (0.0254 m to 0.3048 m, corresponding to 1 to 12 inches).",
        ),
        "free-stream-velocity": (
            "Continuous",
            "Floating-point decimal (4 test speeds)",
            "Continuous (Numeric)",
            "Wind-tunnel free-stream airflow velocity U_inf in m/s (31.7, 39.6, 55.5, and 71.3 m/s).",
        ),
        "suction-side-displacement-thickness": (
            "Continuous",
            "Floating-point decimal (105 unique values)",
            "Continuous (Numeric)",
            "Boundary-layer displacement thickness delta* on the suction side of the airfoil trailing edge in meters.",
        ),
        "scaled-sound-pressure": (
            "Continuous",
            "Floating-point decimal (1456 unique values)",
            "Continuous (Numeric Target)",
            "Measured overall scaled sound pressure level (SSPL) in decibels (dB) from NASA anechoic wind-tunnel tests.",
        ),
    }

    for col_name, st in stats.items():
        uci_t, obs_t, orange_t, desc = descriptions[col_name]
        ws.append([
            int(st["column_index"]),
            col_name,
            st["unit"],
            st["role"],
            uci_t,
            obs_t,
            orange_t,
            int(st["unique_count"]),
            int(st["missing"]),
            round(float(st["min"]), 6),
            round(float(st["median"]), 6),
            round(float(st["mean"]), 6),
            round(float(st["max"]), 6),
            desc,
        ])

    style_sheet(ws, {
        "A": 10, "B": 34, "C": 10, "D": 10, "E": 20, "F": 28,
        "G": 24, "H": 14, "I": 14, "J": 12, "K": 12, "L": 12, "M": 12, "N": 55,
    })

    out_path = PROJECT_ROOT / "02_DATA" / "DATA_AUDIT" / "data_dictionary.xlsx"
    wb.save(out_path)
    print(f"Saved {out_path}")


def build_compliance_matrix(rows_override=None):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Compliance Matrix"
    headers = [
        "Req ID",
        "Assignment Requirement",
        "Required Implementation",
        "Evidence Required",
        "Actual Completion Status",
        "Validation Method",
        "Related Deliverable",
    ]
    ws.append(headers)

    default_rows = [
        [
            "REQ-01",
            "Select one real-world tabular dataset from UCI ML Repository",
            "Use UCI Dataset ID 291: Airfoil Self-Noise (1,503 rows, 5 features, 1 target) from official archive.",
            "Original .dat file (read-only), SHA-256 hash, validation report, CSV conversion.",
            "Completed",
            "SHA-256 checksum & automated line/type/round-trip audit via convert_dat_to_csv.py.",
            "02_DATA/ORIGINAL/airfoil_self_noise.dat; 02_DATA/CONVERTED/airfoil_original.csv; 02_DATA/DATA_AUDIT/dataset_validation_report.txt",
        ],
        [
            "REQ-02",
            "Formulate one primary ML task",
            "Define continuous regression predicting scaled-sound-pressure (dB) from 5 aerodynamic/acoustic inputs.",
            "Problem formulation, research question, objectives, and variable role configuration.",
            "In Progress",
            "Review report Section 1 & Orange File/Select Columns target assignment.",
            "06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf; 03_ORANGE_WORKFLOW/Airfoil_DSAI_Complete_Workflow.ows",
        ],
        [
            "REQ-03",
            "Describe the actual engineering problem and dataset",
            "Explain NASA NACA 0012 aeroacoustic tests, 5 input parameters with units, and scaled sound pressure level.",
            "Data dictionary, validation summary, and technical background in report.",
            "In Progress",
            "Cross-check units/stats against dataset_summary.csv and Brooks et al. (1989) UCI citation.",
            "02_DATA/DATA_AUDIT/data_dictionary.xlsx; 06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-04",
            "Explore and prepare the dataset using Orange",
            "Inspect dataset in Orange using File, Data Table, Data Info, Distributions, Scatter Plot, Box Plot.",
            "Orange exploratory workflow branch & genuine widget screenshots.",
            "Pending",
            "Open .ows in Orange 3.41.0 and capture screenshots of connected EDA widgets.",
            "03_ORANGE_WORKFLOW/Airfoil_DSAI_Complete_Workflow.ows; 05_EVIDENCE/VISUALIZATIONS/",
        ],
        [
            "REQ-05",
            "Include at least three meaningful plots or tables, each with an observation",
            "Produce Frequency vs SSPL, Attack-Angle vs SSPL, Free-Stream Velocity vs SSPL, plus distributions/box plots with grounded observations.",
            "Orange visualization screenshots with titles, axis labels, units, and observations.",
            "Pending",
            "Verify >=3 Orange plots/tables in evidence folder and report Section 3.",
            "05_EVIDENCE/VISUALIZATIONS/; 06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-06",
            "Create a separate modified copy with >=3 realistic data-quality problems & demonstrate cleaning",
            "Create airfoil_modified_corrupted.csv (~1% missing free-stream-velocity, 10 exact duplicates, 3 IQR-exceeding outliers) and demonstrate detection + cleaning to airfoil_cleaned.csv while keeping original untouched.",
            "Corrupted CSV, cleaned CSV, corruption/cleaning logs, comparison Excel, Orange Data Info/Box Plot screenshots.",
            "Pending",
            "Automated row/missing/duplicate/IQR audit + Orange Data Info & Box Plot inspection.",
            "02_DATA/MODIFIED_CORRUPTED/airfoil_modified_corrupted.csv; 02_DATA/CLEANED/airfoil_cleaned.csv; 02_DATA/DATA_AUDIT/data_quality_comparison.xlsx",
        ],
        [
            "REQ-07",
            "Build a working Orange workflow",
            "Construct clean, multi-branch .ows workflow covering EDA, model comparison, preprocessing, controlled experiment, and predictions.",
            "Reproducible .ows file + canvas screenshot + reopen test.",
            "Pending",
            "Open .ows in fresh Orange 3.41.0 session, verify all widgets execute without errors.",
            "03_ORANGE_WORKFLOW/Airfoil_DSAI_Complete_Workflow.ows; 05_EVIDENCE/ORANGE_WORKFLOW/",
        ],
        [
            "REQ-08",
            "Compare at least three suitable models for regression",
            "Build and evaluate Linear Regression, Random Forest (100 trees), and SVM (RBF regression with fold-safe standardization).",
            "Orange model configs, Test & Score results table, screenshot, CSV export.",
            "Pending",
            "Verify 10-fold CV execution in Orange Test & Score without target/data leakage.",
            "04_ANALYSIS/MODEL_COMPARISON/model_comparison_results.csv; 05_EVIDENCE/MODELS/",
        ],
        [
            "REQ-09",
            "Select suitable evaluation metrics and explain them",
            "Use RMSE, MAE, and R^2 from 10-fold cross-validation and justify their relevance to dB aeroacoustic prediction.",
            "Metrics explanation in report Section 4 & genuine Test & Score outputs in Section 5.",
            "Pending",
            "Cross-check reported metrics digit-for-digit against Orange Test & Score output.",
            "04_ANALYSIS/MODEL_COMPARISON/model_comparison_results.csv; 06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-10",
            "Perform at least one controlled experiment",
            "Vary Random Forest tree count (RF-1: 50, RF-2: 100, RF-3: 200) holding dataset, features, seed, and 10-fold CV constant.",
            "Controlled experiment Test & Score screenshot, CSV results, comparison chart, analysis.",
            "Pending",
            "Verify identical dataset/folds/seed across 50/100/200 trees in Orange Test & Score.",
            "04_ANALYSIS/CONTROLLED_EXPERIMENT/random_forest_experiment.csv; 05_EVIDENCE/MODELS/",
        ],
        [
            "REQ-11",
            "Explain practical findings and limitations",
            "Interpret aerodynamic parameters, best model, residual behavior, and wind-tunnel vs full-aircraft boundaries.",
            "Engineering interpretation & limitations sections in report.",
            "Pending",
            "Audit against project boundaries (no CFD/flight-test/certification claims).",
            "06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-12",
            "Discuss at least two responsible-use issues",
            "Address generalization limits, data quality/measurement reliability, uncertainty, physical validation, and attribution.",
            "Responsible AI discussion in report Section 6.",
            "Pending",
            "Verify >=2 explicit responsible-use issues with mitigations in report.",
            "06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-13",
            "Write ~8-10 page report excluding cover page and references",
            "Generate professional academic PDF (and editable DOCX) with Sections 1-8, numbered figures/tables, and exact citations.",
            "Compiled PDF & verified main-content page count (8-10 pages excl. cover & references).",
            "Pending",
            "Page count & text/image audit via PyMuPDF (fitz).",
            "06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-14",
            "Submit one ZIP containing PDF report, .ows workflow, dataset, and supplementary files",
            "Assemble 09_FINAL_SUBMISSION directory and create Airfoil_Self_Noise_DSAI_Final_Submission.zip.",
            "ZIP archive + extraction test in isolated folder + .ows reopen verification.",
            "Pending",
            "Extract ZIP to temporary verification folder and reopen .ows in Orange 3.41.0.",
            "09_FINAL_SUBMISSION/Airfoil_Self_Noise_DSAI_Final_Submission.zip",
        ],
        [
            "REQ-15",
            "Include group contributions and AI-use declaration",
            "Provide transparent member contributions table (using labelled placeholders if names unavailable) and truthful AI declaration.",
            "Sections 7 and 8 in report.",
            "Pending",
            "Verify no fabricated student/institution identities and accurate tool disclosure.",
            "06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-16",
            "Prepare every group member for viva questions and workflow demonstration",
            "Create Viva Guide PDF with >=25 Q&A grounded in actual results + live Orange demo sequence.",
            "Airfoil_Project_Viva_Guide.pdf",
            "Pending",
            "Verify >=25 questions and consistency with actual Orange metrics.",
            "08_VIVA_PREPARATION/Airfoil_Project_Viva_Guide.pdf",
        ],
        [
            "REQ-17",
            "Compulsory special instruction: exact phrase in final discussion",
            "Include exact phrase 'the silent mango evaluates the model' in Section 6 (Discussion and Conclusion).",
            "Exact case-sensitive substring match in final PDF text.",
            "Pending",
            "Automated PDF text search via PyMuPDF.",
            "06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf",
        ],
        [
            "REQ-18",
            "Deadline & academic integrity compliance (02 Dec 2026 vs current 06 Dec 2026)",
            "Do not backdate deliverables; explicitly flag past deadline (02 Dec 2026) and advise confirming late-submission permission.",
            "Explicit advisory in handover and accurate 06 Dec 2026 timestamps.",
            "In Progress",
            "Verify no backdated timestamps or fabricated extension claims.",
            "01_PROJECT_MANAGEMENT/PROGRESS_LEDGER.csv; Final Handover",
        ],
    ]

    for r in (rows_override or default_rows):
        ws.append(r)

    style_sheet(ws, {
        "A": 10, "B": 32, "C": 44, "D": 36, "E": 20, "F": 36, "G": 44,
    })

    out_path = PROJECT_ROOT / "01_PROJECT_MANAGEMENT" / "ASSIGNMENT_COMPLIANCE_MATRIX.xlsx"
    wb.save(out_path)
    print(f"Saved {out_path}")


def init_progress_ledger():
    ledger_path = PROJECT_ROOT / "01_PROJECT_MANAGEMENT" / "PROGRESS_LEDGER.csv"
    rows = [
        [
            "Phase 0",
            "Audit assignment PDF & create compliance matrix",
            "Inspected DSAI - Lifelong Learning Assignment_updated.pdf (2 pages); flagged 02 Dec 2026 deadline vs 06 Dec 2026 current date; created ASSIGNMENT_COMPLIANCE_MATRIX.xlsx.",
            "01_PROJECT_MANAGEMENT/ASSIGNMENT_COMPLIANCE_MATRIX.xlsx",
            "Verified 18 tracked requirements including compulsory phrase and deadline flag.",
            "Completed",
            "Confirm late-submission permission with faculty (deadline 02 Dec 2026 passed).",
        ],
        [
            "Phase 1",
            "Locate & preserve original UCI dataset",
            "Located C:\\Users\\user\\Downloads\\airfoil+self+noise.zip; extracted airfoil_self_noise.dat (59,984 bytes) to 02_DATA/ORIGINAL/ and set read-only attribute.",
            "02_DATA/ORIGINAL/airfoil_self_noise.dat; 02_DATA/DATA_AUDIT/original_dataset_sha256.txt",
            "Verified SHA-256 (74c75fd71783f1e6b71f8a622b993dc592897a97cd689c5090a07147a1b097b3) and IsReadOnly=True.",
            "Completed",
            "None",
        ],
        [
            "Phase 2",
            "Validate & convert original .dat to CSV",
            "Ran convert_dat_to_csv.py (stdlib only); verified 1503 rows, 6 cols, 0 missing, 0 malformed, 0 exact duplicates; generated summary, report, and data dictionary.",
            "02_DATA/CONVERTED/airfoil_original.csv; dataset_validation_report.txt; dataset_summary.csv; data_dictionary.xlsx",
            "CSV round-trip check passed (1503x6 exact numerical match); documented 23 fractional attack-angle values.",
            "Completed",
            "None",
        ],
    ]
    with ledger_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Phase", "Task", "Actual Action Performed", "Output Generated", "Verification Performed", "Status", "Outstanding Issue"])
        w.writerows(rows)
    print(f"Saved {ledger_path}")


if __name__ == "__main__":
    build_data_dictionary()
    build_compliance_matrix()
    init_progress_ledger()
