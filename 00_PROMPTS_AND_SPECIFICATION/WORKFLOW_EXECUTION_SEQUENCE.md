# Project 16 — Workflow Execution Sequence & Automation Map

This guide maps every engineering phase from raw UCI dataset ingestion through Orange Data Mining execution, report generation, and ZIP portability verification.

| Phase | Activity | Script / Workflow File | Verified Output / Evidence |
|---|---|---|---|
| **Phase 0** | Assignment audit & compliance setup | `00_PROMPTS_AND_SPECIFICATION/DSAI_Lifelong_Learning_Assignment_updated.pdf` | `01_PROJECT_MANAGEMENT/ASSIGNMENT_COMPLIANCE_MATRIX.xlsx` |
| **Phase 1** | Preserve raw UCI archive & dataset | `02_DATA/ORIGINAL/airfoil+self+noise.zip`, `airfoil_self_noise.dat` | Read-only preservation & `original_dataset_sha256.txt` |
| **Phase 2** | Deterministic `.dat` -> CSV conversion & audit | `07_SCRIPTS_AND_UTILITIES/convert_dat_to_csv.py`, `build_tracking_and_dict.py` | `airfoil_original.csv` (`1,503 x 6`), `data_dictionary.xlsx`, `uci_dataset_291_metadata.json` |
| **Phase 3–5** | Orange 3.41.0 EDA canvas & visualizations | `07_SCRIPTS_AND_UTILITIES/run_orange_eda.py` -> `Airfoil_EDA_Checkpoint.ows` | `05_EVIDENCE/DATASET/` + `plot1`–`plot9` in `05_EVIDENCE/VISUALIZATIONS/` |
| **Phase 6** | Seed-42 fault injection, cleaning & Orange QC | `prepare_data_quality_demo.py`, `run_orange_quality_demo.py` -> `Airfoil_Data_Quality_Audit.ows` | `airfoil_modified_corrupted.csv` (`1,513` rows), `airfoil_cleaned.csv` (`1,503` rows), `data_quality_comparison.xlsx` |
| **Phase 7–10** | Full 26-widget Orange ML workflow, CV, experiment & residuals | `run_orange_complete_workflow.py`, `polish_canvas_and_charts.py` -> `Airfoil_DSAI_Complete_Workflow.ows` | `model_comparison_results.csv`, `linear_regression_coefficients.csv`, `random_forest_experiment.csv`, `cv_predictions_and_residuals.csv` |
| **Phase 11–13** | Publication-grade PDF, editable Word DOCX & Viva Guide | `07_SCRIPTS_AND_UTILITIES/generate_reports.py` | `Airfoil_Self_Noise_DSAI_Project_Report.pdf` (`12` pages), `Airfoil_Self_Noise_DSAI_Project_Report_Final.docx`, `Airfoil_Project_Viva_Guide.pdf` |
| **Phase 14–15** | Packaging, isolated ZIP extract & `.ows` reopen verification | `07_SCRIPTS_AND_UTILITIES/package_and_qa.py` | `Airfoil_Self_Noise_DSAI_Final_Submission.zip` (`26` nodes, `33` links, `0` errors), `FINAL_QA_REPORT.xlsx` |
| **GitHub Bundle** | Master unified archive with prompts, report previews & MIT license | Root archive | `PROJECT_16_Airfoil_Self_Noise_Complete_ML_Archive.zip` |
