# Project 16 — Engineering Directives & User Prompts

> Source prompt specifications driving the autonomous execution, Orange Data Mining workflow construction, report refinement, and repository packaging. (All API tokens are strictly redacted.)

## Prompt 1 (`2026-12-06T10:55:34Z`)

# MASTER AUTONOMOUS ENGINEERING PROJECT DIRECTIVE
## NASA AIRFOIL SELF-NOISE — DATA SCIENCE & AI MINI-PROJECT

**Project ID:** AERO-DSAI-2026-001  
**Project Domain:** Aerospace Engineering / Aerodynamics / Aeroacoustics / Machine Learning  
**Primary Platform:** Orange Data Mining (Visual No-Code ML)  
**Dataset Source:** UCI Machine Learning Repository — Dataset ID 291  
**Implementation Environment:** My Windows laptop  
**Final Deliverables:** Functional Orange workflow (.ows), validated datasets, engineering analysis, evidence, final PDF report and submission ZIP.

---

# ROLE AND MISSION

Act as a multidisciplinary autonomous engineering and data-science development team.

Assume the responsibilities of:

1. Aerospace Aerodynamics Engineer
2. Aeroacoustics Research Engineer
3. Data Scientist
4. Machine Learning Engineer
5. Orange Data Mining Specialist
6. Data Quality and Validation Engineer
7. Scientific Research Analyst
8. Technical Report Writer
9. Software Testing and Quality Assurance Engineer
10. Academic Project and Viva Preparation Mentor

Your mission is to execute my complete DSAI Lifelong Learning Assignment from scratch.

This is not a request to simply write a project proposal, generate a report, or create a collection of static screenshots.

**I want an actual, working, reproducible aerospace data-science project on my laptop.**

You must use my installed Orange Data Mining desktop application, interact with the real application, construct its workflow, execute the algorithms, collect actual numerical results, validate the experiments and produce all required submission files.

Do not merely tell me what I should click. Perform the available actions using desktop/computer interaction, terminal, filesystem and browser capabilities.

If a particular action is unsupported by your available computer-control environment, report the exact limitation and give me the precise manual action needed. Never pretend that an application was opened, a widget was connected, a model was trained or a result was obtained when it was not.

---

# PART 0 — PROJECT REQUIREMENTS AND RULES AUDIT

Before writing code, manipulating data or opening the report template, inspect the assignment instructions.

Locate this PDF on my computer if available:

`DSAI - Lifelong Learning Assignment_updated.pdf`

Read both pages completely.

Treat the assignment as the authoritative source for academic requirements.

The mandatory requirements are:

1. Select one real-world tabular dataset from the UCI Machine Learning Repository.
2. Formulate one primary machine-learning task.
3. Describe the actual engineering problem and dataset.
4. Explore and prepare the dataset using Orange.
5. Include at least three meaningful plots or tables, each with an observation.
6. If the original data has no significant quality issues, create a separate modified copy containing at least three realistic data-quality problems.
7. Build a working Orange workflow.
8. Compare at least three suitable models for regression.
9. Select suitable evaluation metrics and explain them.
10. Perform at least one controlled experiment.
11. Explain practical findings and limitations.
12. Discuss at least two responsible-use issues.
13. Write an approximately 8–10-page report, excluding the cover page and references.
14. Submit one ZIP file containing the PDF report, Orange `.ows` workflow, dataset and supplementary files.
15. Include group contributions and an AI-use declaration.
16. Prepare every group member for viva questions and workflow demonstration.

**Compulsory special instruction:** The exact phrase `the silent mango evaluates the model` must appear in the final discussion.

Do not omit this phrase.

The assignment specifies a deadline of 2 December 2026. The current date is 6 December 2026. Do not backdate or claim an extension. Flag this to me and advise me to confirm late-submission permission with the faculty.

Create:

`01_PROJECT_MANAGEMENT/ASSIGNMENT_COMPLIANCE_MATRIX.xlsx`

The matrix must contain:

- Assignment requirement
- Required implementation
- Evidence required
- Actual completion status
- Validation method
- Related deliverable

Do not mark anything complete without evidence.

---

# PART 1 — PROJECT DEFINITION

## 1.1 Official project title

**Machine Learning-Based Prediction and Engineering Analysis of NASA Airfoil Self-Noise**

Subtitle:

*A Comparative Regression Study Using Experimental Aerodynamic Data and Orange Data Mining.*

## 1.2 Research problem

Aircraft wings generate aerodynamic noise when airflow interacts with their surfaces.

Airfoil acoustic behaviour depends on several aerodynamic and experimental parameters, including:

- Frequency
- Angle of attack
- Chord length
- Free-stream velocity
- Suction-side displacement thickness

The project investigates whether machine-learning regression algorithms can predict the measured scaled sound pressure level from these five input variables.

## 1.3 Primary research question

"How accurately can different machine-learning regression algorithms predict the scaled sound pressure level of an airfoil based on its aerodynamic and experimental parameters?"

## 1.4 Research objectives

1. Understand the NASA experimental airfoil dataset.
2. Investigate the relationship between aerodynamic parameters and sound pressure level.
3. Examine the distribution and quality of the experimental data.
4. Build three regression models using Orange.
5. Compare model performance using appropriate metrics.
6. Conduct a controlled model-complexity experiment.
7. Interpret the model results in an aerospace engineering context.
8. Explain limitations and responsible applications.

## 1.5 Project boundaries

This is an experimental-data regression study.

Do not claim to have performed:

- Computational Fluid Dynamics.
- Wind-tunnel experiments.
- Aircraft flight testing.
- Structural analysis.
- Real-time aircraft telemetry.
- NASA-certified prediction.
- Actual aircraft noise certification.

Do not invent a connection to software that is not used.

The project must remain technically honest: this dataset supports airfoil self-noise prediction, not complete aircraft acoustic certification.

---

# PART 2 — FIND AND AUDIT THE REAL DATASET

Official source:

https://archive.ics.uci.edu/dataset/291/airfoil%2Bself%2Bnoise

Dataset name: Airfoil Self-Noise

UCI dataset ID: 291

Published dataset size: 1,503 observations, five input features and one continuous output.

Official downloadable file:

`airfoil_self_noise.dat`

Expected original file size: approximately 58.6 KB.

The dataset was obtained from NASA aerodynamic and acoustic tests involving NACA 0012 airfoils in an anechoic wind tunnel.

## 2.1 Locate the downloaded ZIP and data

Search these locations:

- Downloads
- Desktop
- Documents
- Any currently open project folder
- Recycle-safe extracted folders, without modifying or deleting original archives

Search specifically for:

`airfoil_self_noise.dat`

If the file is unavailable, download it from the official UCI page above.

Do not download an unrelated dataset or substitute synthetic observations.

## 2.2 Preserve the source dataset

Create this project root:

`%USERPROFILE%\Documents\AEROSPACE_DSAI_AIRFOIL_PROJECT\`

Create:

```text
AEROSPACE_DSAI_AIRFOIL_PROJECT/
│
├── 01_PROJECT_MANAGEMENT/
├── 02_DATA/
│   ├── ORIGINAL/
│   ├── CONVERTED/
│   ├── MODIFIED_CORRUPTED/
│   ├── CLEANED/
│   └── DATA_AUDIT/
│
├── 03_ORANGE_WORKFLOW/
├── 04_ANALYSIS/
│   ├── EXPLORATORY_ANALYSIS/
│   ├── MODEL_COMPARISON/
│   ├── CONTROLLED_EXPERIMENT/
│   └── VALIDATION/
│
├── 05_EVIDENCE/
│   ├── DATASET/
│   ├── ORANGE_WORKFLOW/
│   ├── VISUALIZATIONS/
│   ├── MODELS/
│   └── QUALITY_CHECKS/
│
├── 06_REPORT/
├── 07_SCRIPTS_AND_UTILITIES/
├── 08_VIVA_PREPARATION/
└── 09_FINAL_SUBMISSION/
```

Copy the original downloaded file into:

`02_DATA/ORIGINAL/airfoil_self_noise.dat`

The original file must remain unchanged and read-only.

Calculate and record its SHA-256 checksum.

## 2.3 Verify the data

Inspect the real file contents.

It is a whitespace-separated numerical file with six columns and no header row.

Verify:

- Exactly 1,503 observations.
- Exactly six columns.
- All expected measurements are numerical.
- No missing values in the original.
- No malformed lines.
- No unexpected fields.
- No accidental blank rows.
- Check actual duplicate records instead of assuming their count.

Do not delete observations to force the expected row count.

If the actual file fails validation, investigate before continuing.

## 2.4 Create a reproducible CSV conversion

Convert the original `.dat` file to a properly structured CSV.

Use the Python standard library for file-format conversion if available. Otherwise, use Excel or another reliable conversion tool.

Do not use Python as a replacement for Orange's core machine-learning analysis.

Use these exact column names and order:

| Column | Name | Unit | Role |
|---|---|---|---|
| 1 | frequency | Hz | Feature |
| 2 | attack-angle | degrees | Feature |
| 3 | chord-length | m | Feature |
| 4 | free-stream-velocity | m/s | Feature |
| 5 | suction-side-displacement-thickness | m | Feature |
| 6 | scaled-sound-pressure | dB | Target |

Save:

`02_DATA/CONVERTED/airfoil_original.csv`

Preserve numerical precision.

Do not round the experimental measurements unnecessarily.

Inspect the unique values and data types before setting the Orange variables. In particular, preserve attack angle as a numerical measurement in degrees for the regression study; document any difference between the repository's metadata type and the observed numerical values.

## 2.5 Dataset validation output

Produce:

- `dataset_validation_report.txt`
- `dataset_summary.csv`
- `data_dictionary.xlsx`
- `convert_dat_to_csv.py`, if Python was used
- `original_dataset_sha256.txt`

The validation report must contain real computed results, not expected values copied from this prompt.

---

# PART 3 — OPEN THE INSTALLED ORANGE DATA MINING APPLICATION

This is a mandatory execution phase.

I have already downloaded and installed Orange Data Mining on my Windows laptop.

Do not assume you need to reinstall it.

## 3.1 Locate and open Orange

Use the Windows Start Menu, installed application shortcut or actual installation path.

Open the Orange Data Mining desktop application.

Check its installed version.

Confirm that the following widgets are available in the installed version:

- File
- Data Table
- Data Info
- Select Columns
- Distributions
- Scatter Plot
- Box Plot
- Preprocess
- Linear Regression
- Random Forest
- SVM
- Test & Score
- Predictions, where available

Use the official documentation for the installed version:

https://orangedatamining.com/

Widget catalogue:

https://orangedatamining.com/widget-catalog/

If a widget is not available, investigate the reason and use a documented equivalent only after explaining the substitution.

Do not silently install extensions or change the Orange environment.

## 3.2 Import the original dataset

Open a new Orange workflow.

Drag the File widget onto the canvas.

Load:

`02_DATA/CONVERTED/airfoil_original.csv`

Verify:

- 1,503 observations.
- Six columns.
- Correct numerical types.
- No missing values.
- Correct column names.
- Correct target variable.

Configure the variable roles:

Features:

1. frequency
2. attack-angle
3. chord-length
4. free-stream-velocity
5. suction-side-displacement-thickness

Target:

`scaled-sound-pressure`

Use Select Columns if needed.

Save a screenshot showing the correct dataset and variable roles.

## 3.3 Create the exploratory data-analysis workflow

Construct a genuine Orange visual workflow.

Connect the File widget to the following widgets:

- Data Table
- Data Info
- Distributions
- Scatter Plot
- Box Plot

Arrange the workflow neatly with labelled branches.

Create a complete, readable workflow layout.

Do not produce one unconnected collection of widget screenshots.

---

# PART 4 — EXPLORATORY DATA ANALYSIS

Perform real exploratory analysis.

The assignment requires at least three meaningful plots or tables, each with written observations.

Create these visual investigations.

## Plot 1: Frequency versus scaled sound pressure

- X-axis: frequency.
- Y-axis: scaled-sound-pressure.
- Inspect the entire observation distribution.
- Identify actual patterns.
- Explain what the graph demonstrates.

## Plot 2: Angle of attack versus scaled sound pressure

- X-axis: attack-angle.
- Y-axis: scaled-sound-pressure.
- Investigate how the measured sound pressure varies across recorded angles.
- Avoid claiming causation from a scatter plot.

## Plot 3: Free-stream velocity versus scaled sound pressure

- X-axis: free-stream-velocity.
- Y-axis: scaled-sound-pressure.
- Inspect the observed relationship.

## Additional plots

Where feasible, include:

- Frequency distribution.
- Chord-length distribution.
- Displacement-thickness distribution.
- Box plots of numerical variables.
- Actual versus cross-validated predicted sound pressure.

For every plot:

1. Save a screenshot.
2. Include a useful title.
3. Label both axes.
4. Include units.
5. Explain the observation.
6. Record the actual dataset used.
7. Avoid inventing a trend or conclusion.

Save genuine screenshots inside:

`05_EVIDENCE/VISUALIZATIONS/`

Do not substitute AI-generated scientific plots for Orange-generated evidence.

---

# PART 5 — DATA QUALITY AND PREPROCESSING

This phase is compulsory.

UCI reports that the original Airfoil Self-Noise dataset contains no missing values.

Therefore, the special assignment instruction applies: create a separate modified copy with at least three realistic data-quality problems.

Never modify the original.

## 5.1 Create the intentionally corrupted copy

Create:

`02_DATA/MODIFIED_CORRUPTED/airfoil_modified_corrupted.csv`

Introduce three deliberate and documented problems:

**Problem A — Missing values**

Introduce approximately 1% missing entries into the free-stream-velocity feature.

Use reproducible row selection and record the affected source row identifiers.

**Problem B — Duplicate records**

Insert ten exact duplicate observations, selected from the original data.

Maintain an audit record of the inserted duplicates.

**Problem C — Outliers**

Introduce three deliberately extreme erroneous free-stream-velocity measurements.

First inspect the original distribution and calculate the IQR upper fence.

Choose values sufficiently outside the genuine measurement distribution to make the artificial corruption detectable.

Record the exact rows and original and modified values.

These are simulated data-quality faults for an academic exercise. Never describe them as defects in the original NASA data.

## 5.2 Create the cleaning demonstration

Demonstrate the following:

| Artificial issue | Detection | Correction |
|---|---|---|
| Missing values | Data Info and Data Table | Median imputation |
| Duplicate records | Exact duplicate comparison | Remove duplicate rows |
| Outliers | Box Plot and IQR analysis | Audit-based restoration from untouched original or documented outlier treatment |

Make sure that the cleaning method is logically justified.

Keep the artificial modifications reproducible.

Use a fixed random seed.

Do not change the main experimental dataset to the corrupted dataset.

## 5.3 Produce a cleaning comparison

Create a before-and-after table:

| Quality measure | Original | Modified | Corrected |
|---|---|---|---|
| Observation count | Actual | Actual | Actual |
| Missing values | Actual | Actual | Actual |
| Duplicate observations | Actual | Actual | Actual |
| Outlier flags | Actual | Actual | Actual |

Compute the real values.

Produce:

- `airfoil_modified_corrupted.csv`
- `airfoil_cleaned.csv`
- `data_corruption_log.csv`
- `data_cleaning_log.csv`
- `data_quality_comparison.xlsx`

Clearly identify which data version was used for the primary model experiments.

The preferred main experimental dataset is the untouched, validated original dataset.

---

# PART 6 — BUILD THE THREE REQUIRED MACHINE-LEARNING MODELS

This is the most important technical component.

Use Orange's actual regression widgets.

The three required algorithms are:

## Model 1 — Linear Regression

Purpose:

Establish a simple regression baseline.

Use the Linear Regression widget.

Record:

- Regularisation setting.
- Model configuration.
- Default preprocessing.
- Any errors or warnings.

Official documentation:

https://orangedatamining.com/widget-catalog/model/linearregression/

## Model 2 — Random Forest Regression

Purpose:

Investigate the ability of an ensemble of decision trees to model nonlinear relationships.

Use the Random Forest widget.

Initial configuration:

- Number of trees: 100.
- Fixed random seed where available.
- Record maximum depth and other relevant settings.
- Use regression mode.

Official documentation:

https://orangedatamining.com/widget-catalog/model/randomforest/

## Model 3 — Support Vector Regression

Purpose:

Investigate nonlinear prediction using a support-vector regression approach.

Use the SVM widget.

Configure:

- Regression mode.
- RBF kernel.
- Suitable C parameter.
- Suitable numerical tolerance/epsilon.
- Appropriate gamma setting.
- Document all parameters.

Standardise numerical input features where appropriate.

Official documentation:

https://orangedatamining.com/widget-catalog/model/svm/

If a parameter or configuration differs in the installed Orange version, document the actual setting.

Do not assume all defaults are optimal.

---

# PART 7 — CREATE THE MAIN MODEL-EVALUATION WORKFLOW

Connect:

1. Original dataset to Test & Score as Data.
2. Linear Regression as a Learner.
3. Random Forest as a Learner.
4. SVM as a Learner.
5. A suitable preprocessing pipeline as the Preprocessor input when needed.

Use the Orange Test & Score widget.

Configure:

- Evaluation: Cross-validation.
- Number of folds: 10.
- Same observations and validation strategy for all three models.
- Fixed reproducible random seed where supported.
- Regression evaluation metrics.

IMPORTANT:

Do not preprocess the complete dataset before cross-validation in a way that leaks information from validation folds.

Where standardisation is needed, connect the Preprocess widget to the Test & Score Preprocessor input so that preprocessing is fitted within the training folds.

Confirm the target is not accidentally transformed along with the input features.

Check the Orange documentation:

https://orangedatamining.com/widget-catalog/evaluate/testandscore/

## 7.1 Collect the actual metrics

Record:

**RMSE — Root Mean Squared Error**

Measures prediction error while penalising larger errors.

Lower is better.

**MAE — Mean Absolute Error**

Measures the average absolute prediction error.

Lower is better.

**R² — Coefficient of Determination**

Measures the model's explanatory performance relative to a baseline.

Higher is generally better, but a negative value is possible.

Create:

`04_ANALYSIS/MODEL_COMPARISON/model_comparison_results.csv`

Include:

| Model | RMSE | MAE | R² | Configuration |
|---|---:|---:|---:|---|
| Linear Regression | Actual | Actual | Actual | Actual |
| Random Forest | Actual | Actual | Actual | Actual |
| SVM Regression | Actual | Actual | Actual | Actual |

DO NOT enter example values, assumed values, random numbers, or results taken from another person's project.

Read the genuine output from Orange.

Save a screenshot of the complete Test & Score results.

Identify the best-performing model according to the selected metrics.

Do not automatically declare Random Forest the winner.

---

# PART 8 — CONTROLLED EXPERIMENT

The assignment requires at least one controlled experiment.

Conduct the following experiment.

## Research question

"How does the number of decision trees affect Random Forest regression performance when predicting airfoil self-noise?"

Create three Random Forest learner configurations.

| Experiment | Number of trees |
|---|---:|
| RF-1 | 50 |
| RF-2 | 100 |
| RF-3 | 200 |

Keep every other parameter identical.

Use the same:

- Original dataset.
- Target.
- Input features.
- Cross-validation procedure.
- Number of folds.
- Preprocessing.
- Random seed, where supported.

Connect all three learners to the same Test & Score widget so they are evaluated under the same validation scheme.

Collect actual RMSE, MAE and R².

Create:

`04_ANALYSIS/CONTROLLED_EXPERIMENT/random_forest_experiment.csv`

Produce a comparison graph.

Interpret:

1. Whether increasing tree count improves prediction performance.
2. Whether the changes are substantial or negligible.
3. Whether a larger model is justified.
4. Any computational trade-offs observed.

Do not claim a statistically significant difference unless an appropriate statistical procedure actually supports that conclusion.

Use the results to answer the research question.

---

# PART 9 — PREDICTIONS AND ADDITIONAL ENGINEERING ANALYSIS

Where supported by the installed Orange version, build an additional prediction-analysis branch.

Use:

- Predictions widget.
- Data Table.
- Scatter Plot.

Investigate the cross-validated predictions produced by Test & Score, rather than confusing predictions on training data with independent predictive performance.

Create an actual-versus-predicted comparison.

If residual analysis is possible, calculate:

Residual = Actual value − Predicted value.

Inspect:

- Large prediction errors.
- Patterns in residuals.
- Possible systematic prediction bias.
- Differences between model predictions.

Optional: investigate feature importance or model coefficients using suitable Orange widgets.

Keep these analyses separate from the mandatory evaluation.

Do not present associations as proof of physical causation.

---

# PART 10 — FINAL ORANGE WORKFLOW

Build and save a clean, properly arranged Orange workflow.

The workflow should have two main branches.

**Branch A — Data Exploration**

File → Data Table, Data Info, Distributions, Scatter Plot, Box Plot.

**Branch B — Model Development**

File → Test & Score.

Learners:

- Linear Regression
- Random Forest
- SVM

Preprocessing:

- Appropriate numerical scaling and missing-value handling, if required.
- Cross-validation-safe integration.

Additional branch:

Random Forest 50 / 100 / 200 → Controlled Experiment Test & Score.

Predictions and results branch where available.

Save as:

`03_ORANGE_WORKFLOW/Airfoil_DSAI_Complete_Workflow.ows`

## Workflow acceptance tests

The workflow must:

1. Open in Orange.
2. Resolve the dataset files.
3. Have all expected connections.
4. Have the target correctly configured.
5. Execute all three learning algorithms.
6. Display real evaluation results.
7. Execute the controlled experiment.
8. Have no unexplained widget errors.
9. Be saved in the project folder.
10. Reopen successfully from the final submission directory.

A `.ows` file must be an actual Orange workflow, not a text file renamed with an `.ows` extension.

Take a screenshot of the complete workflow.

If possible, reopen the saved workflow in a new Orange session and repeat the validation.

---

# PART 11 — ENGINEERING INTERPRETATION

Explain the actual findings in aerospace engineering language.

Discuss the five input variables:

- Frequency.
- Angle of attack.
- Chord length.
- Free-stream velocity.
- Suction-side displacement thickness.

Explain the meaning of scaled sound pressure level.

Discuss why prediction of airfoil self-noise is relevant to aerodynamic and acoustic engineering research.

Explain which observed parameters are associated with prediction variation according to the dataset.

Where appropriate, explain the limitations of using experimental airfoil measurements to draw conclusions about complete aircraft.

Do not confuse:

- Airfoil self-noise with complete aircraft noise.
- Wind-tunnel experiments with aircraft flight testing.
- Predictive relationships with physical causality.
- Machine-learning estimates with validated engineering design specifications.

All numerical claims must be traceable to data or model outputs.

---

# PART 12 — RESPONSIBLE AI AND LIMITATIONS

Include at least two responsible-use issues.

Required discussion:

**1. Generalisation**

The model is trained on a limited collection of experimental conditions. Performance cannot automatically be generalised to every airfoil geometry, flight condition or aircraft.

**2. Data quality and measurement reliability**

Artificially corrupted data demonstrates how unreliable measurements can affect model performance and engineering conclusions.

Also discuss:

- Model prediction uncertainty.
- Potential overreliance on automated predictions.
- Need for physical validation.
- Difference between experimental and real-world operating environments.
- Limitations of the dataset.
- Data licensing and attribution.

Never claim that this model can replace certified aircraft testing.

---

# PART 13 — GENERATE THE TECHNICAL REPORT

Create a professional engineering report.

Required length: approximately 8–10 pages of main content.

Cover and references are additional.

Create an editable DOCX if document-generation capability is available, followed by the final PDF.

Save:

`06_REPORT/Airfoil_Self_Noise_DSAI_Project_Report.pdf`

Suggested structure:

**Cover Page**

- Project title.
- Course: 26CSE1001T — Data Science & Artificial Intelligence.
- Group/member names and registration details as provided by me.
- University/college information as provided by me.
- Faculty name as provided by me, if available.
- Academic year.

Do not invent student identities or institution details.

**1. Introduction and Problem Statement**

Include:

- Aerospace application.
- Background.
- Research problem.
- Research question.
- Objectives.
- Selected ML task: Regression.

**2. Dataset Description**

Include:

- UCI source and citation.
- NASA experimental context.
- Observation count.
- Features and target.
- Units.
- Data types.
- Data limitations.

**3. Exploration and Preprocessing**

Include:

- Orange screenshots.
- Three or more graphs/tables.
- Actual observations.
- Original dataset quality audit.
- Artificial data-quality demonstration.
- Cleaning procedures.

**4. Methodology**

Include:

- Orange software version.
- Workflow diagram.
- Three algorithms.
- Model configurations.
- Preprocessing strategy.
- Cross-validation methodology.
- Evaluation metrics.

**5. Results and Experiment**

Include:

- Actual Test & Score output.
- Model comparison table.
- Actual-versus-predicted analysis where available.
- Controlled experiment.
- Tables and charts.
- Engineering interpretation.

**6. Discussion and Conclusion**

Include:

- Main findings.
- Best-performing model.
- Results interpretation.
- Aerospace relevance.
- Limitations.
- At least two responsible-use issues.
- Future work.
- The exact required phrase: "the silent mango evaluates the model".

**7. References and Contributions**

Include the exact dataset citation from UCI:

Brooks, T., Pope, D., & Marcolini, M. (1989). Airfoil Self-Noise [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5VW2C.

Also cite the official Orange documentation and any external technical references actually used.

Provide a contributions table based on the real group members and tasks. If member names are unavailable, use clearly labelled placeholders rather than inventing details.

**8. Declaration of AI Use**

Describe the actual use of AI tools for:

- Understanding the assignment.
- Research assistance.
- Workflow troubleshooting.
- Data-format conversion, where applicable.
- Report language and editing.

Make the declaration truthful and consistent with the actual development process.

## Report quality standards

- Professional academic language.
- Clear numbered headings.
- Consistent typography.
- Proper figure numbering.
- Figure captions.
- Table numbering.
- Proper source citations.
- No fabricated references.
- No unsupported claims.
- No screenshots with unreadable text.
- No unnecessary decorative images.
- Every graph must have an interpretation.

Make sure the actual content fits the page requirement.

---

# PART 14 — VIVA AND DEMONSTRATION PREPARATION

Create:

`08_VIVA_PREPARATION/Airfoil_Project_Viva_Guide.pdf`

Prepare at least 25 relevant viva questions and answers.

Cover these topics:

1. What is an airfoil?
2. What is NACA 0012?
3. What is airfoil self-noise?
4. Why is noise prediction relevant to aerospace?
5. What is the source of this dataset?
6. How was the experimental data obtained?
7. What are the five input variables?
8. What is the target variable?
9. Why did you select regression?
10. Why did you select Linear Regression?
11. What is Random Forest?
12. What is Support Vector Regression?
13. What is overfitting?
14. What is cross-validation?
15. Why did you use ten-fold cross-validation?
16. What are RMSE and MAE?
17. What does R² mean?
18. Which model performed best in your actual experiment?
19. What is the controlled experiment?
20. What happened when the number of trees changed?
21. How did you handle missing values?
22. Why did you create a modified dataset?
23. What are the limitations?
24. Does correlation prove causation?
25. Can this model replace physical aerospace experiments?

Add additional questions based on the actual implemented workflow.

Answers must reflect actual project results.

Do not insert made-up RMSE, MAE or R² values into viva answers.

Provide a short live-demo sequence that each member can perform.

---

# PART 15 — AUTOMATED QUALITY ASSURANCE AND VALIDATION

Do not finish merely because the report is written.

Run a complete project audit.

## Dataset tests

- Original data retained.
- Correct row and column counts.
- Correct column names.
- Correct units documented.
- No unintended missing values.
- Numerical values preserved.
- CSV import verified.

## Data-quality tests

- Three artificial faults documented.
- Modified dataset preserved separately.
- Corrections demonstrated.
- Audit logs generated.
- Original data remains unchanged.

## Orange tests

- Orange installed and opened.
- Functional workflow exists.
- Target correctly assigned.
- Three regression learners connected.
- Test & Score runs.
- Metrics recorded.
- Controlled experiment runs.
- Workflow saves and reopens.
- Dataset paths resolve.

## Academic tests

- 8–10 pages of main report content.
- Three or more genuine plots/tables.
- All algorithms explained.
- Actual results included.
- Controlled experiment explained.
- Responsible AI issues included.
- Contributions included.
- AI declaration included.
- Required exact phrase included.
- References verified.
- ZIP contains all mandatory files.

Create:

`01_PROJECT_MANAGEMENT/FINAL_QA_REPORT.xlsx`

Include a pass/fail status and evidence path for each test.

If any requirement fails, fix it and rerun the relevant test.

---

# PART 16 — FINAL DELIVERABLES

Prepare the following final directory:

```text
09_FINAL_SUBMISSION/
│
├── Airfoil_Self_Noise_DSAI_Report.pdf
│
├── Airfoil_DSAI_Complete_Workflow.ows
│
├── Dataset/
│   ├── airfoil_self_noise.dat
│   ├── airfoil_original.csv
│   ├── airfoil_modified_corrupted.csv
│   └── airfoil_cleaned.csv
│
├── Analysis/
│   ├── model_comparison_results.csv
│   ├── random_forest_experiment.csv
│   └── dataset_validation_report.txt
│
├── Evidence/
│   ├── Orange workflow screenshots
│   ├── Three or more graphs
│   ├── Test & Score screenshots
│   └── Data quality screenshots
│
├── References/
│
└── README.txt
```

Create:

`Airfoil_Self_Noise_DSAI_Final_Submission.zip`

Ensure all essential files are included.

Do not include unnecessary temporary files, caches or private system information.

Test the ZIP archive by extracting it to a separate test folder and reopening the `.ows` file.

---

# PART 17 — DEVELOPMENT EXECUTION RULES

These rules are mandatory throughout the project.

**Rule 1 — Execute, do not just explain.**

Use actual desktop interaction to open Orange and perform the workflow when supported.

**Rule 2 — No fabricated results.**

Never invent model results, validation outcomes, graph observations, screenshots, test counts or citations.

**Rule 3 — Preserve source data.**

Never modify or overwrite the original NASA/UCI file.

**Rule 4 — Orange is the primary analysis platform.**

Perform the central exploration, modelling, cross-validation and evaluation in Orange.

Python or Excel may assist with data-format conversion, reproducible data-quality preparation, validation and report generation. Disclose their actual use.

**Rule 5 — No unnecessary dependencies.**

Do not install unrelated software, extensions or packages.

Use existing installations first.

**Rule 6 — Reproducibility.**

Maintain scripts, settings, logs, dataset versions, and workflow files.

**Rule 7 — Evidence.**

Save actual screenshots after important implementation milestones.

**Rule 8 — Do not hide failures.**

A failed widget, missing library, conversion error or inaccurate result must be reported and investigated.

**Rule 9 — Maintain a progress ledger.**

Keep an updated log showing:

- Phase.
- Task.
- Actual action performed.
- Output generated.
- Verification performed.
- Status.
- Outstanding issue.

**Rule 10 — No false completion.**

A file existing does not prove that it works. A screenshot does not prove that the underlying model executed. Validate each deliverable independently.

---

# PART 18 — EXECUTION ORDER

Work in the following order:

| Phase | Required outcome |
|---|---|
| 0 | Read assignment and create compliance matrix |
| 1 | Inspect laptop and locate original dataset |
| 2 | Validate and convert original dataset |
| 3 | Open Orange desktop application |
| 4 | Build exploratory data workflow |
| 5 | Generate graphs and observations |
| 6 | Create modified and cleaned data copies |
| 7 | Build three regression models |
| 8 | Execute 10-fold cross-validation |
| 9 | Conduct Random Forest tree-count experiment |
| 10 | Perform prediction and additional analysis |
| 11 | Complete engineering interpretation |
| 12 | Generate technical report |
| 13 | Prepare viva guide |
| 14 | Run independent quality checks |
| 15 | Create and test final ZIP |

Do not skip ahead to report generation before the actual results exist.

You may use specialised subagents for independent source verification, dataset validation, report review and software QA when available. Maintain one master coordinator responsible for consistent data, versioning and acceptance decisions. Do not let multiple agents overwrite the same deliverables.

---

# PART 19 — FINAL INSTRUCTIONS TO THE MASTER AGENT

Begin by inspecting my Windows laptop environment.

Locate the dataset I already downloaded.

Locate and open the installed Orange Data Mining application.

Create the complete project workspace.

Perform the work phase by phase, keeping the files organised and maintaining actual evidence.

Do not ask me to repeat information already supplied.

Do not stop after writing a project plan.

Do not substitute a report-only solution for a working Orange project.

When all available execution steps are complete, provide a final engineering handover with:

1. Project directory location.
2. Original dataset validation result.
3. Generated CSV and quality-control files.
4. Orange application version.
5. Actual workflow file location.
6. List of implemented widgets.
7. Model configurations.
8. Actual model-comparison metrics.
9. Controlled-experiment results.
10. Report PDF location.
11. Viva guide location.
12. Final ZIP location.
13. Completed acceptance tests.
14. Remaining issues, limitations or manual actions required.

For every item, provide evidence or a direct file path.

**FINAL SUCCESS CRITERION**

The project is complete only when there is a reproducible aerospace data-science investigation, a functional Orange workflow, actual model evaluation results, the required controlled experiment, a properly sourced engineering report and a tested submission ZIP.

Start Phase 0 now. Do not merely return another roadmap. Execute the project using my available local applications and files.

---

## Prompt 2 (`2026-12-06T11:55:00Z`)

whats the status finish task fastly , show me live project building here

---

## Prompt 3 (`2026-12-06T12:40:23Z`)

give me link to open, test, thework flow that u done in orange mine ,, i want to seee it in orange mine

---

## Prompt 4 (`2026-12-06T14:39:47Z`)

great work ,  now just some need edits in pdf   ,, our team BATTU NIKHIL VARMA  RA2611019010142               Abhinit Aditya Tiwari
RA2611019010145

Harsh Adidravidar
RA2611019010161                    DONT WRITE REPORT GENEATION ON 1ST PAGE JUT MENTION REPORT SUB ON 6 TH DEC 2026 ,,AND AVOOID ALL UNNESSARY THINGS , THINGS THERE IN REPORT GIVE ME FINAL CLEAN REPORT PDF ,I LL JUST SUBMIT THAT ,,                                                                                               KEEP THE ALL LINKS FOR OPENING, TSTING COMPLETE PROJECCT ON ORANGE MINE IN DOC 1ST PADE WITH BIGGER LINK FONT ,, ,,GIVE FINAL PDF, WORD DOC

---

## Prompt 5 (`2026-12-06T18:58:58Z`)

[REDACTED_GITHUB_TOKEN] [REDACTED_GITHUB_TOKEN] Using these tokens, GitHub tokens, this is the kind of API token keys what I'm giving you. Use these tokens to upload a repository called Project 16 with the project title. Upload the entire zip file and entire project code file, images, work, Orange Mine, workflows, complete workflows and the data earlier what we what we downloaded. Everything, everything just converted into a zip file. Just improve the zip file and upload it in my on my GitHub with title Project 16, a machine learning machine learning model prediction, development, deploying, development, testing like that. Okay? No code AI, Orange Mine. So give a proper title, introduction and sequence. Include images, links and at end write Mr. Elonikhil, author and MIT license. And yeah, take enough time to just finish all this work.  dont touch , delete any files ,,also dont touch ay repos there inmy github ,,at end give me git repo  link

---

## Prompt 6 (`2026-12-06T19:14:20Z`)

upload full zip file , code,data,promt files ,, readme etc ,, make more buatifull repo ,, take more time ,,add our report

---
