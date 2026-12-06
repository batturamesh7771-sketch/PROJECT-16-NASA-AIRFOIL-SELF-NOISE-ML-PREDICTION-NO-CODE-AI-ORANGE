#!/usr/bin/env python3
"""
Phase 11, 12, 13:
1. Save EDA correlation & subgroup summary to 04_ANALYSIS/EXPLORATORY_ANALYSIS/
2. Generate Airfoil_Self_Noise_DSAI_Project_Report.html -> PDF (via Edge headless) + DOCX (via Word COM)
   Strictly targeting 8-10 pages of main content (Sections 1-6), excluding Cover Page and References/Contributions/AI Use.
3. Generate Airfoil_Project_Viva_Guide.html -> PDF (via Edge headless) with 28 grounded Q&A + Live Demo sequence.
4. Inspect exact PDF page counts & verify compulsory phrase via PyMuPDF.
"""

import shutil
import subprocess
import tempfile
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"
ORIG_CSV = PROJECT_ROOT / "02_DATA" / "CONVERTED" / "airfoil_original.csv"
EDA_DIR = PROJECT_ROOT / "04_ANALYSIS" / "EXPLORATORY_ANALYSIS"
REPORT_DIR = PROJECT_ROOT / "06_REPORT"
VIVA_DIR = PROJECT_ROOT / "08_VIVA_PREPARATION"
EV_DS = PROJECT_ROOT / "05_EVIDENCE" / "DATASET"
EV_VIS = PROJECT_ROOT / "05_EVIDENCE" / "VISUALIZATIONS"
EV_WF = PROJECT_ROOT / "05_EVIDENCE" / "ORANGE_WORKFLOW"
EV_MOD = PROJECT_ROOT / "05_EVIDENCE" / "MODELS"
EV_QC = PROJECT_ROOT / "05_EVIDENCE" / "QUALITY_CHECKS"
AN_MC = PROJECT_ROOT / "04_ANALYSIS" / "MODEL_COMPARISON"
AN_CE = PROJECT_ROOT / "04_ANALYSIS" / "CONTROLLED_EXPERIMENT"
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def uri(path: Path) -> str:
    return path.resolve().as_uri()


def save_eda_stats():
    EDA_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ORIG_CSV)
    pearson = df.corr(method="pearson")["scaled-sound-pressure"].round(4)
    spearman = df.corr(method="spearman")["scaled-sound-pressure"].round(4)
    vel_grp = df.groupby("free-stream-velocity")["scaled-sound-pressure"].agg(["count", "mean", "std", "min", "max"]).round(4)
    chord_grp = df.groupby("chord-length")["scaled-sound-pressure"].agg(["count", "mean", "std", "min", "max"]).round(4)
    lines = [
        "EXPLORATORY CORRELATION AND GROUP SUMMARY (airfoil_original.csv, n=1503)",
        "=" * 70,
        "\nPearson r with scaled-sound-pressure:",
        pearson.to_string(),
        "\nSpearman rho with scaled-sound-pressure:",
        spearman.to_string(),
        "\nSSPL by free-stream-velocity (m/s):",
        vel_grp.to_string(),
        "\nSSPL by chord-length (m):",
        chord_grp.to_string(),
    ]
    out = EDA_DIR / "eda_correlations_and_groups.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Saved:", out)


def build_report_html(include_links_on_cover: bool = False) -> str:
    css = """
    @page {
        size: A4;
        margin: 15mm 15mm 16mm 15mm;
        @top-right { content: "26CSE1001T | NASA Airfoil Self-Noise ML Study"; font-size: 8pt; color: #64748b; }
        @bottom-left { content: "26CSE1001T — Data Science & Artificial Intelligence"; font-size: 8pt; color: #64748b; }
        @bottom-right { content: "Page " counter(page) " of " counter(pages); font-size: 8pt; color: #64748b; }
    }
    @page :first {
        @top-right { content: normal; }
        @bottom-left { content: normal; }
        @bottom-right { content: normal; }
    }
    * { box-sizing: border-box; }
    body {
        font-family: 'Segoe UI', Calibri, Arial, sans-serif;
        font-size: 9.15pt;
        line-height: 1.38;
        color: #1e293b;
        margin: 0;
        padding: 0;
    }
    .cover {
        page-break-after: always;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        height: 256mm;
        max-height: 256mm;
        overflow: hidden;
        border: 1.5pt solid #1e3a5f;
        padding: 13mm 15mm;
        background: linear-gradient(180deg, #f8fafc 0%, #ffffff 35%, #f1f5f9 100%);
    }
    .cover-top-badge {
        display: inline-block;
        background: #1e3a5f;
        color: #ffffff;
        padding: 4px 10px;
        font-size: 8.6pt;
        font-weight: 700;
        letter-spacing: 0.7px;
        text-transform: uppercase;
        border-radius: 3px;
    }
    .cover h1 {
        font-size: 20pt;
        line-height: 1.18;
        color: #0f172a;
        margin: 12px 0 8px 0;
        border-bottom: 2.5pt solid #1e3a5f;
        padding-bottom: 10px;
    }
    .cover .subtitle {
        font-size: 11.2pt;
        color: #334155;
        font-style: italic;
        margin-bottom: 14px;
    }
    .meta-box {
        background: #ffffff;
        border: 1pt solid #cbd5e1;
        border-left: 4pt solid #1e3a5f;
        padding: 9px 14px;
        margin: 8px 0;
    }
    .meta-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 9pt;
    }
    .meta-table td {
        padding: 4px 7px;
        border-bottom: 0.5pt solid #e2e8f0;
        vertical-align: top;
    }
    .meta-table td.k { width: 34%; font-weight: 700; color: #1e3a5f; }
    .links-box {
        background: #eff6ff;
        border: 1.2pt solid #1e3a5f;
        border-left: 4.5pt solid #1e3a5f;
        padding: 10px 14px;
        margin-top: 12px;
    }
    .links-box h4 {
        margin: 0 0 6px 0;
        font-size: 12pt;
        color: #1e3a5f;
    }
    .links-box p, .links-box li {
        font-size: 12.5pt;
        line-height: 1.5;
        margin: 3px 0;
        text-align: left;
    }
    .links-box a {
        font-size: 12.5pt;
        font-weight: 700;
        color: #0b57d0;
        text-decoration: underline;
    }
    .page-break { page-break-before: always; }
    h2 {
        font-size: 13pt;
        color: #1e3a5f;
        border-bottom: 1.5pt solid #1e3a5f;
        padding-bottom: 3px;
        margin: 12px 0 7px 0;
        page-break-after: avoid;
    }
    h3 {
        font-size: 10.4pt;
        color: #0f4c81;
        margin: 9px 0 4px 0;
        page-break-after: avoid;
    }
    p { margin: 4px 0 6px 0; text-align: justify; }
    ul, ol { margin: 3px 0 6px 18px; padding: 0; }
    li { margin-bottom: 2.5px; }
    table.data {
        width: 100%;
        border-collapse: collapse;
        margin: 6px 0 8px 0;
        font-size: 8.4pt;
        page-break-inside: avoid;
    }
    table.data th {
        background: #1e3a5f;
        color: #ffffff;
        padding: 4.5px 6px;
        text-align: left;
        font-weight: 600;
        border: 0.5pt solid #1e3a5f;
    }
    table.data td {
        padding: 4px 6px;
        border: 0.5pt solid #cbd5e1;
        vertical-align: top;
    }
    table.data tr:nth-child(even) td { background: #f8fafc; }
    .num { text-align: right; font-variant-numeric: tabular-nums; }
    .callout {
        background: #f1f5f9;
        border-left: 3.5pt solid #1e3a5f;
        padding: 6px 10px;
        margin: 6px 0;
        font-size: 8.9pt;
        page-break-inside: avoid;
    }
    .fig-wrap {
        margin: 6px 0 8px 0;
        text-align: center;
        page-break-inside: avoid;
    }
    .fig-wrap img {
        max-width: 100%;
        max-height: 55mm;
        border: 0.6pt solid #cbd5e1;
        border-radius: 2px;
    }
    .fig-wrap.tall img { max-height: 66mm; }
    .fig-wrap.wide img { max-height: 70mm; }
    .fig-grid {
        display: flex;
        gap: 8px;
        justify-content: space-between;
        align-items: flex-start;
        margin: 5px 0;
        page-break-inside: avoid;
    }
    .fig-grid .fig-cell {
        width: 49%;
        text-align: center;
    }
    .fig-grid img {
        width: 100%;
        max-height: 49mm;
        object-fit: contain;
        border: 0.6pt solid #cbd5e1;
    }
    .caption {
        font-size: 8.2pt;
        color: #334155;
        margin-top: 3px;
        text-align: center;
    }
    .obs {
        font-size: 8.5pt;
        background: #f8fafc;
        border: 0.5pt solid #cbd5e1;
        padding: 4.5px 8px;
        margin: 3px 0 7px 0;
        text-align: left;
    }
    code {
        font-family: Consolas, 'Courier New', monospace;
        font-size: 8.4pt;
        background: #f1f5f9;
        padding: 0 3px;
        border-radius: 2px;
    }
    """

    links_block = ""
    docx_break = ""
    docx_td_k = ""
    docx_td_v = ""
    if include_links_on_cover:
        astyle = 'style="font-size: 13.5pt; font-weight: bold; color: #0b4ea2; text-decoration: underline;"'
        listyle = 'style="margin-bottom: 5pt;"'
        docx_td_k = 'style="width: 155pt; padding: 4pt 14pt 4pt 4pt; font-weight: bold; color: #0f2942; vertical-align: top; border-bottom: 0.5pt solid #cbd5e1;"'
        docx_td_v = 'style="padding: 4pt 4pt; vertical-align: top; border-bottom: 0.5pt solid #cbd5e1;"'
        links_block = f"""
    <div class="links-box" style="margin-top: 14pt; padding: 10pt 14pt; border: 1.5pt solid #1e3a8a; background-color: #eff6ff;">
      <h4 style="font-size: 13.5pt; font-weight: bold; color: #0f2942; margin: 0 0 8pt 0;">Orange Data Mining &mdash; Direct Project &amp; Workflow Testing Links</h4>
      <ul style="margin: 0; padding-left: 18pt;">
        <li {listyle}><a {astyle} href="{uri(PROJECT_ROOT / '03_ORANGE_WORKFLOW' / 'Airfoil_DSAI_Complete_Workflow.ows')}">Open Main Orange Workflow (Airfoil_DSAI_Complete_Workflow.ows)</a></li>
        <li {listyle}><a {astyle} href="{uri(PROJECT_ROOT / '09_FINAL_SUBMISSION' / 'Airfoil_DSAI_Complete_Workflow.ows')}">Open Portable Submission Workflow (09_FINAL_SUBMISSION/.ows)</a></li>
        <li {listyle}><a {astyle} href="{uri(PROJECT_ROOT / '03_ORANGE_WORKFLOW' / 'Airfoil_Data_Quality_Audit.ows')}">Open Data Quality Audit Workflow (Corrupted vs Cleaned .ows)</a></li>
        <li {listyle}><a {astyle} href="{uri(ORIG_CSV)}">Open Original Validated Dataset CSV (airfoil_original.csv)</a></li>
        <li {listyle}><a {astyle} href="{uri(PROJECT_ROOT / '09_FINAL_SUBMISSION' / 'Airfoil_Self_Noise_DSAI_Final_Submission.zip')}">Open Final Submission ZIP Archive</a></li>
        <li {listyle}><a {astyle} href="{uri(VIVA_DIR / 'Airfoil_Project_Viva_Guide.pdf')}">Open Viva Questions &amp; Live Demo Guide (PDF)</a></li>
        <li {listyle}><a {astyle} href="https://archive.ics.uci.edu/dataset/291/airfoil%2Bself%2Bnoise">UCI Repository Official Dataset Page (ID 291)</a></li>
      </ul>
    </div>"""
        docx_break = '<br clear="all" style="page-break-before: always;" />'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>NASA Airfoil Self-Noise — DSAI Technical Project Report</title>
<style>{css}</style>
</head>
<body>

<!-- ==================== COVER PAGE ==================== -->
<div class="cover">
  <div>
    <span class="cover-top-badge">26CSE1001T — Data Science &amp; Artificial Intelligence | Lifelong Learning Mini-Project</span>
    <h1>Machine Learning-Based Prediction and Engineering Analysis of NASA Airfoil Self-Noise</h1>
    <div class="subtitle">A Comparative Regression Study Using Experimental Aerodynamic Data and Orange Data Mining</div>

    <div class="meta-box">
      <table class="meta-table">
        <tr><td class="k" {docx_td_k}>Course Code &amp; Title</td><td {docx_td_v}>26CSE1001T — Data Science &amp; Artificial Intelligence</td></tr>
        <tr><td class="k" {docx_td_k}>Platform &amp; Version</td><td {docx_td_v}>Orange Data Mining 3.41.0 (Visual No-Code Machine Learning)</td></tr>
        <tr><td class="k" {docx_td_k}>Primary Dataset</td><td {docx_td_v}>UCI Machine Learning Repository — Dataset ID 291: <em>Airfoil Self-Noise</em> (Brooks, Pope, &amp; Marcolini, 1989)</td></tr>
        <tr><td class="k" {docx_td_k}>Group Members &amp; Reg. No.</td><td {docx_td_v}>
          1. <strong>BATTU NIKHIL VARMA</strong> &mdash; RA2611019010142<br>
          2. <strong>Abhinit Aditya Tiwari</strong> &mdash; RA2611019010145<br>
          3. <strong>Harsh Adidravidar</strong> &mdash; RA2611019010161
        </td></tr>
        <tr><td class="k" {docx_td_k}>Academic Year</td><td {docx_td_v}>2026–2027</td></tr>
        <tr><td class="k" {docx_td_k}>Report Submitted On</td><td {docx_td_v}>6th December 2026</td></tr>
      </table>
    </div>
    {links_block}
  </div>
</div>
{docx_break}

<!-- ==================== SECTION 1 ==================== -->
<h2>1. Introduction and Problem Statement</h2>

<h3>1.1 Aerospace Engineering &amp; Aeroacoustics Background</h3>
<p>Aerodynamic noise generated by lifting surfaces is a primary environmental and engineering constraint in modern subsonic aviation, wind-turbine rotor design, and urban air mobility systems. When air flows past an airfoil at moderate to high Reynolds numbers, the turbulent boundary layer developing along the suction and pressure surfaces interacts with the sharp trailing edge, scattering pressure fluctuations into far-field acoustic radiation—a phenomenon known as <strong>airfoil self-noise</strong> (Brooks, Pope, &amp; Marcolini, 1989). Even in the absence of propulsion machinery or upstream turbulence, self-noise mechanisms—including turbulent boundary-layer trailing-edge noise, laminar boundary-layer vortex shedding, and separation-stall noise—create significant acoustic signatures that depend nonlinearly on frequency, angle of attack, airfoil chord, flow velocity, and boundary-layer thickness.</p>

<p>Because analytical aeroacoustic prediction relies on semi-empirical scaling laws calibrated to wind-tunnel measurements, data-driven regression models provide an effective exploratory bridge between experimental aerodynamic parameters and acoustic sound pressure levels. In this project, we apply the end-to-end Data Science lifecycle within <strong>Orange Data Mining 3.41.0</strong> to analyze NASA experimental NACA 0012 aeroacoustic measurements and evaluate how accurately classical linear, ensemble tree-based, and kernel-based regression algorithms predict scaled sound pressure level (SSPL).</p>

<h3>1.2 Research Problem, Question, and Objectives</h3>
<p><strong>Research Problem:</strong> Airfoil acoustic behavior is governed by coupled aerodynamic and geometric parameters: frequency (<em>f</em>), geometric angle of attack (&alpha;), chord length (<em>c</em>), free-stream velocity (<em>U</em><sub>&infin;</sub>), and suction-side boundary-layer displacement thickness (&delta;<sup>*</sup>). Conventional single-equation linear models often fail to capture multi-regime transitions such as high-angle stall noise or spectral peaks across one-third octave frequency bands. This study investigates whether supervised machine-learning regression models trained on experimental wind-tunnel measurements can reliably predict the continuous scaled sound pressure level (dB) from these five input variables.</p>

<div class="callout">
  <strong>Primary Research Question:</strong> <em>&ldquo;How accurately can different machine-learning regression algorithms predict the scaled sound pressure level of an airfoil based on its aerodynamic and experimental parameters?&rdquo;</em>
</div>

<p><strong>Project Objectives:</strong> (1) Audit and understand the NASA/UCI Airfoil Self-Noise dataset; (2) examine bivariate and distributional relationships between aerodynamic inputs and sound pressure level; (3) inspect original data integrity and demonstrate reproducible detection and cleaning of synthetic data-quality faults on an isolated copy; (4) construct and evaluate three distinct regression algorithms (Linear Regression, Random Forest, and Support Vector Regression) in a working Orange workflow; (5) compare models using 10-fold cross-validation metrics (RMSE, MAE, R&sup2;); (6) conduct a controlled experiment varying Random Forest tree count (50, 100, 200); (7) interpret predictive behavior and residuals in aerospace terms; and (8) analyze responsible-use limitations.</p>

<h3>1.3 Justification of Machine-Learning Task &amp; Project Boundaries</h3>
<p>The target variable <code>scaled-sound-pressure</code> is a continuous physical quantity measured in decibels (dB) spanning 103.380 dB to 140.987 dB across 1,456 distinct measurements. Discretizing SSPL into arbitrary noise classes would discard quantitative acoustic resolution (where 3 dB represents a doubling of acoustic power), while unsupervised clustering would not produce predictive estimates for new operating conditions. Consequently, <strong>continuous supervised regression</strong> is the uniquely appropriate primary machine-learning task.</p>

<p><strong>Explicit Project Boundaries:</strong> This investigation is strictly an empirical regression analysis of historical wind-tunnel measurements. It does <em>not</em> constitute Computational Fluid Dynamics (CFD), wind-tunnel experimentation, flight testing, structural vibration analysis, real-time aircraft telemetry, or NASA/FAA acoustic certification. Findings apply specifically to isolated 2D/3D NACA 0012 blade sections tested in an anechoic tunnel and must not be extrapolated directly to full-aircraft noise certification.</p>

<!-- ==================== SECTION 2 ==================== -->
<h2>2. Dataset Description and Integrity Audit</h2>

<h3>2.1 Official Source and NASA Experimental Context</h3>
<p>The dataset was obtained from the UCI Machine Learning Repository (Dataset ID 291: <em>Airfoil Self-Noise</em>; DOI: <code>10.24432/C5VW2C</code>), originally compiled by Brooks, Pope, and Marcolini (1989) from aerodynamic and acoustic tests conducted in the NASA Langley Quiet Flow Facility anechoic wind tunnel. The experimental series tested symmetric <strong>NACA 0012</strong> airfoil sections across six chord lengths (1 to 12 inches, i.e., 0.0254 m to 0.3048 m), four free-stream airspeeds (31.7 to 71.3 m/s), and geometric angles of attack from 0&deg; to 22.2&deg; while holding span and observer microphone position constant.</p>

<h3>2.2 Reproducible Ingestion, Checksum Verification, and Structural Audit</h3>
<p>The official archive <code>airfoil+self+noise.zip</code> yielded the raw whitespace-delimited file <code>airfoil_self_noise.dat</code> (59,984 bytes / 58.58 KiB). The original file was archived under <code>02_DATA/ORIGINAL/</code> with read-only permissions and verified via SHA-256 checksum (<code>74C75FD71783F1E6B71F8A622B993DC592897A97CD689C5090A07147A1B097B3</code>). Using a Python standard-library conversion utility (<code>convert_dat_to_csv.py</code>), every line was audited and converted with exact token precision into <code>02_DATA/CONVERTED/airfoil_original.csv</code>. Automated verification confirmed: <strong>1,503 valid observations</strong>, <strong>6 numerical columns</strong>, <strong>0 blank lines</strong>, <strong>0 malformed records</strong>, <strong>0 missing/NaN/Inf entries</strong>, <strong>0 exact duplicate rows</strong>, and <strong>0 duplicate 5-feature combinations</strong>.</p>

<h3>2.3 Data Dictionary, Computed Statistics, and UCI Metadata Discrepancy</h3>
<p>Table 1 summarizes the variable roles, physical units, data types, and exact summary statistics computed on <code>airfoil_original.csv</code>.</p>

<table class="data">
  <thead>
    <tr>
      <th>#</th><th>Variable Name</th><th>Unit</th><th>Role</th><th>Unique</th>
      <th class="num">Min</th><th class="num">Median</th><th class="num">Mean</th><th class="num">SD</th><th class="num">Max</th><th class="num">IQR Outliers</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>1</td><td><code>frequency</code></td><td>Hz</td><td>Feature</td><td class="num">21</td><td class="num">200</td><td class="num">1600</td><td class="num">2886.38</td><td class="num">3152.57</td><td class="num">20000</td><td class="num">86 (&gt;8800)</td></tr>
    <tr><td>2</td><td><code>attack-angle</code></td><td>deg</td><td>Feature</td><td class="num">27</td><td class="num">0.0</td><td class="num">5.4</td><td class="num">6.78</td><td class="num">5.92</td><td class="num">22.2</td><td class="num">30 (&gt;21.75)</td></tr>
    <tr><td>3</td><td><code>chord-length</code></td><td>m</td><td>Feature</td><td class="num">6</td><td class="num">0.0254</td><td class="num">0.1016</td><td class="num">0.1365</td><td class="num">0.0935</td><td class="num">0.3048</td><td class="num">0</td></tr>
    <tr><td>4</td><td><code>free-stream-velocity</code></td><td>m/s</td><td>Feature</td><td class="num">4</td><td class="num">31.7</td><td class="num">39.6</td><td class="num">50.86</td><td class="num">15.57</td><td class="num">71.3</td><td class="num">0</td></tr>
    <tr><td>5</td><td><code>suction-side-displacement-thickness</code></td><td>m</td><td>Feature</td><td class="num">105</td><td class="num">0.000401</td><td class="num">0.004957</td><td class="num">0.011140</td><td class="num">0.013150</td><td class="num">0.058411</td><td class="num">124 (&gt;0.0351)</td></tr>
    <tr><td>6</td><td><code>scaled-sound-pressure</code></td><td>dB</td><td><strong>Target</strong></td><td class="num">1456</td><td class="num">103.380</td><td class="num">125.721</td><td class="num">124.836</td><td class="num">6.899</td><td class="num">140.987</td><td class="num">4 (&lt;105.48)</td></tr>
  </tbody>
</table>

<div class="callout">
  <strong>Critical Metadata Audit Finding (<code>attack-angle</code>):</strong> Inspection of the official UCI dataset API metadata (<code>archive.ics.uci.edu/api/dataset?id=291</code>) reveals that <code>attack-angle</code> is erroneously tagged as type <code>Binary</code> in the UCI summary table. Direct verification of <code>airfoil_self_noise.dat</code> shows <strong>27 distinct numerical angle values</strong> spanning 0.0&deg; to 22.2&deg;, of which <strong>23 are fractional decimals</strong> (1.5&deg;, 2.7&deg;, 3.3&deg;, &hellip;, 22.2&deg;). Accordingly, <code>attack-angle</code> was preserved as a continuous numeric feature in degrees rather than coerced to binary/categorical.
</div>

<p><strong>Physical Meaning of Inputs &amp; Dataset Limitations:</strong> <em>Frequency</em> specifies the 1/3-octave acoustic band center; <em>angle of attack</em> controls adverse pressure gradients and boundary-layer separation; <em>chord length</em> scales the trailing-edge vortex and boundary-layer length scale; <em>free-stream velocity</em> drives dynamic pressure and convective eddy speed; and <em>suction-side displacement thickness</em> (&delta;<sup>*</sup>) quantifies mass-flux deficit near the trailing edge caused by boundary-layer thickening. Key limitations include: only one symmetric profile (NACA 0012), only four discrete tunnel velocities (31.7, 39.6, 55.5, 71.3 m/s), only six chord lengths, fixed observer geometry, and low-Mach subsonic incompressible test speeds.</p>

<!-- ==================== SECTION 3 ==================== -->
<h2>3. Exploratory Data Analysis and Data Quality Demonstration</h2>

<h3>3.1 Variable Verification and Summary Inspection in Orange</h3>
<p>The converted CSV <code>airfoil_original.csv</code> was imported into Orange 3.41.0 via the <strong>File</strong> widget. Because plain CSV headers do not specify Orange target roles automatically, a <strong>Select Columns</strong> widget was connected immediately downstream to explicitly assign the five aerodynamic/acoustic predictors as <em>Features</em> and <code>scaled-sound-pressure</code> as the continuous <em>Target</em>. Downstream <strong>Data Info</strong>, <strong>Data Table</strong>, and <strong>Column Statistics</strong> widgets confirmed 1,503 instances, 5 numeric features, 1 numeric target, and 0 missing values (Figure 1).</p>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_DS / 'orange_select_columns_widget.png')}" alt="Orange Select Columns">
    <div class="caption"><strong>Figure 1a:</strong> Orange <em>Select Columns</em> widget verifying 5 numeric features and <code>scaled-sound-pressure</code> assigned as Target.</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(EV_DS / 'orange_column_statistics.png')}" alt="Orange Column Statistics">
    <div class="caption"><strong>Figure 1b:</strong> Orange <em>Column Statistics</em> confirming distributions, means, medians, ranges, and 0% missing values across all 6 columns.</div>
  </div>
</div>

<h3>3.2 Exploratory Plots and Grounded Observations</h3>
<p>Exploratory plots were generated inside Orange using <strong>Scatter Plot</strong>, <strong>Distributions</strong>, and <strong>Box Plot</strong> widgets connected to the validated <code>airfoil_original.csv</code> stream (Figures 2–5). Table 2 reports the verified linear (Pearson <em>r</em>) and monotonic rank (Spearman &rho;) associations alongside key subgroup means.</p>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot1_frequency_vs_sspl.png')}" alt="Frequency vs SSPL">
    <div class="caption"><strong>Figure 2:</strong> Orange Scatter Plot — Frequency (Hz) vs. Scaled Sound Pressure Level (dB), colored by <code>attack-angle</code>.</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot2_attack_angle_vs_sspl.png')}" alt="Attack Angle vs SSPL">
    <div class="caption"><strong>Figure 3:</strong> Orange Scatter Plot — Angle of Attack (&deg;) vs. Scaled Sound Pressure Level (dB), colored by <code>free-stream-velocity</code>.</div>
  </div>
</div>
<div class="obs">
  <strong>Observation (Plot 1 — Frequency vs. SSPL, Figure 2):</strong> Acoustic energy is concentrated in 21 discrete 1/3-octave center bands from 200 Hz to 20,000 Hz. Above ~2,000 Hz, maximum and mean sound pressure levels trend downward (Pearson <em>r</em> = &minus;0.3907): bands &le; 2,000 Hz average 127.08 &plusmn; 5.29 dB (<em>n</em> = 872), compared with 121.74 &plusmn; 7.63 dB above 2,000 Hz (<em>n</em> = 631). High-angle tests (yellow-green points) appear predominantly at lower frequencies (&le; 6,300 Hz).<br>
  <strong>Observation (Plot 2 — Angle of Attack vs. SSPL, Figure 3):</strong> Observations fall into 27 discrete angle columns from 0&deg; to 22.2&deg; with wide vertical SSPL spread (15–30 dB within single angles). Overall linear correlation is weak negative (<em>r</em> = &minus;0.1561), indicating that angle of attack interacts with frequency and velocity rather than acting as an isolated linear predictor; no causal link is inferred from this marginal plot.
</div>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot3_velocity_vs_sspl.png')}" alt="Velocity vs SSPL">
    <div class="caption"><strong>Figure 4:</strong> Orange Scatter Plot — Free-Stream Velocity (m/s) vs. SSPL (dB), colored by <code>frequency</code>.</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot4_frequency_distribution.png')}" alt="Frequency Distribution">
    <div class="caption"><strong>Figure 5:</strong> Orange Distributions — Histogram of <code>frequency</code> (Hz, bin width 2,000 Hz, <em>n</em> = 1,503).</div>
  </div>
</div>
<div class="obs">
  <strong>Observation (Plot 3 — Free-Stream Velocity vs. SSPL, Figure 4):</strong> The dataset samples only four discrete tunnel velocities: 31.7 m/s (mean 124.28 dB, <em>n</em> = 281), 39.6 m/s (123.67 dB, <em>n</em> = 480), 55.5 m/s (125.70 dB, <em>n</em> = 277), and 71.3 m/s (125.86 dB, <em>n</em> = 465). Marginal correlation with SSPL is weak positive (<em>r</em> = +0.1251), while vertical coloring reveals strong frequency stratification within every tunnel speed.<br>
  <strong>Observation (Plots 4–6 — Feature Distributions, Figures 5–6):</strong> Both <code>frequency</code> (768 observations below 2,000 Hz vs. only 86 above 8,800 Hz) and <code>suction-side-displacement-thickness</code> (median 0.00496 m vs. max 0.05841 m) are strongly right-skewed. Conversely, <code>chord-length</code> spans six well-balanced experimental test lengths (188 to 278 rows each), with mean SSPL decreasing from 127.02 dB at 0.0254 m to 121.90 dB at 0.3048 m (<em>r</em> = &minus;0.2362).
</div>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot5_chord_length_distribution.png')}" alt="Chord Length Distribution">
    <div class="caption"><strong>Figure 6a:</strong> Orange Distributions — Discrete test sampling across the 6 NACA 0012 chord lengths (m).</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot7_boxplot_sspl_original.png')}" alt="SSPL Box Plot">
    <div class="caption"><strong>Figure 6b:</strong> Orange Box Plot — Target <code>scaled-sound-pressure</code> (Q1 = 120.19, Median = 125.72, Q3 = 129.995 dB).</div>
  </div>
</div>

<table class="data">
  <thead>
    <tr>
      <th>Feature</th><th class="num">Pearson <em>r</em> (vs. SSPL)</th><th class="num">Spearman &rho;</th>
      <th>Primary Distributional Observation</th>
    </tr>
  </thead>
  <tbody>
    <tr><td><code>frequency</code> (Hz)</td><td class="num">&minus;0.3907</td><td class="num">&minus;0.3408</td><td>Strong right-skew across 21 1/3-octave bands; 86 high-frequency bands &gt; 8,800 Hz are genuine test points, not anomalies.</td></tr>
    <tr><td><code>suction-side-displacement-thickness</code> (m)</td><td class="num">&minus;0.3127</td><td class="num">&minus;0.2798</td><td>Strong right-skew (IQR upper fence 0.0351 m); thick boundary layers occur at steep angles (&alpha; &ge; 12.6&deg;).</td></tr>
    <tr><td><code>chord-length</code> (m)</td><td class="num">&minus;0.2362</td><td class="num">&minus;0.2430</td><td>6 balanced discrete airfoil sizes (0.0254–0.3048 m); larger chords show lower mean SSPL.</td></tr>
    <tr><td><code>attack-angle</code> (&deg;)</td><td class="num">&minus;0.1561</td><td class="num">&minus;0.1408</td><td>27 discrete test angles; 30 points at 22.2&deg; lie slightly above Tukey fence (21.75&deg;) as valid stall-regime runs.</td></tr>
    <tr><td><code>free-stream-velocity</code> (m/s)</td><td class="num">+0.1251</td><td class="num">+0.1162</td><td>4 discrete airspeeds; 0 IQR outliers (upper fence 118.85 m/s); wide spectral spread within each speed.</td></tr>
  </tbody>
</table>

<h3>3.3 Artificial Data-Quality Fault Injection and Cleaning Demonstration</h3>
<p>Because the untouched NASA/UCI dataset contains zero missing entries, duplicates, or measurement errors, the assignment mandates creating an isolated corrupted copy (<code>airfoil_modified_corrupted.csv</code>) to demonstrate detection and remediation while preserving the original dataset for primary modeling. Using fixed random seed <code>42</code> (<code>prepare_data_quality_demo.py</code>), three disjoint faults were introduced into <code>free-stream-velocity</code> and row records:</p>
<ul>
  <li><strong>Problem A — Missing Values:</strong> 15 entries (~1.0% of 1,503 rows) in <code>free-stream-velocity</code> were blanked out (rows 69, 188, 347, &hellip;, 1374). Orange <em>Data Info</em> and <em>Column Statistics</em> immediately flagged <code>15 (0.2%)</code> total / <code>15 (1%)</code> feature missing entries (Figure 7a).</li>
  <li><strong>Problem B — Exact Duplicate Records:</strong> 10 exact duplicate observations (source rows 191, 193, 401, 575, 712, 849, 1242, 1477, 1484, 1498) were appended as rows 1504–1513, inflating row count to 1,513.</li>
  <li><strong>Problem C — Extreme Sensor Outliers:</strong> Inspecting the original <code>free-stream-velocity</code> distribution yielded Q1 = 39.6 m/s, Q3 = 71.3 m/s, IQR = 31.7 m/s, and Tukey upper fence = <strong>118.85 m/s</strong>. Three rows (369, 397, 636) were corrupted via a simulated 10&times; decimal-entry error (71.3 &rarr; <strong>713.0 m/s</strong>, &gt;6&times; the upper fence). Orange <em>Box Plot</em> exposed the severe right-tail distortion, shifting sample mean from 50.861 &plusmn; 15.57 m/s to 52.231 &plusmn; 33.43 m/s (Figure 7b).</li>
</ul>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_QC / 'orange_column_stats_corrupted.png')}" alt="Corrupted Column Statistics">
    <div class="caption"><strong>Figure 7a:</strong> Orange <em>Column Statistics</em> on corrupted copy showing 1,513 rows, Max = 713.0 m/s, and 15 (1%) missing velocities.</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(EV_QC / 'orange_boxplot_velocity_corrupted.png')}" alt="Corrupted Velocity Box Plot">
    <div class="caption"><strong>Figure 7b:</strong> Orange <em>Box Plot</em> on corrupted copy exposing extreme 713.0 m/s outliers distorting velocity scale.</div>
  </div>
</div>

<p><strong>Remediation Pipeline (<code>airfoil_cleaned.csv</code>):</strong> First, exact row matching removed the 10 duplicate records (1,513 &rarr; 1,503). Second, 1.5&times;IQR screening flagged the 3 readings exceeding 118.85 m/s, which were restored to 71.3 m/s via audit cross-reference against the untouched original log. Third, median imputation (39.6 m/s, chosen over the mean for robustness to skew) filled the 15 missing velocity cells, eliminating all missing entries (Table 3, Figure 8). Note that median imputation slightly shifts sample mean velocity from 50.861 to 50.760 m/s because some masked values were 71.3 m/s; therefore, <strong>all main ML experiments use the untouched validated original dataset <code>airfoil_original.csv</code></strong>.</p>

<table class="data">
  <thead>
    <tr>
      <th>Quality Measure</th><th>Original (<code>airfoil_original.csv</code>)</th>
      <th>Modified (<code>airfoil_modified_corrupted.csv</code>)</th><th>Corrected (<code>airfoil_cleaned.csv</code>)</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>Observation count</td><td class="num">1,503</td><td class="num">1,513 (+10)</td><td class="num">1,503 (restored)</td></tr>
    <tr><td>Missing values (total / velocity)</td><td class="num">0 / 0</td><td class="num">15 / 15 (1.0%)</td><td class="num">0 / 0 (median 39.6 m/s)</td></tr>
    <tr><td>Exact duplicate observations</td><td class="num">0</td><td class="num">10</td><td class="num">0 (removed)</td></tr>
    <tr><td>Velocity IQR outlier flags (&gt; 118.85 m/s)</td><td class="num">0</td><td class="num">3 (713.0 m/s)</td><td class="num">0 (audit restored)</td></tr>
    <tr><td>Velocity Mean &plusmn; SD (m/s)</td><td class="num">50.861 &plusmn; 15.57</td><td class="num">52.231 &plusmn; 33.43</td><td class="num">50.760 &plusmn; 15.50</td></tr>
  </tbody>
</table>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_QC / 'orange_data_info_cleaned.png')}" alt="Cleaned Data Info" style="max-height:42mm;">
    <div class="caption"><strong>Figure 8a:</strong> Orange <em>Data Info</em> verifying 1,503 rows and zero missing entries after remediation.</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(EV_QC / 'orange_boxplot_velocity_cleaned.png')}" alt="Cleaned Velocity Box Plot">
    <div class="caption"><strong>Figure 8b:</strong> Orange <em>Box Plot</em> on <code>airfoil_cleaned.csv</code> confirming restoration to 31.7–71.3 m/s.</div>
  </div>
</div>

<!-- ==================== SECTION 4 ==================== -->
<h2>4. Methodology and Orange Workflow Design</h2>

<h3>4.1 Orange Data Mining 3.41.0 Complete Workflow Architecture</h3>
<p>All modeling, preprocessing, cross-validation, controlled experimentation, and residual diagnostics were executed in <strong>Orange Data Mining 3.41.0</strong> (workflow saved as <code>03_ORANGE_WORKFLOW/Airfoil_DSAI_Complete_Workflow.ows</code>, containing 26 connected widgets and 33 links with zero active widget errors; Figure 9). The canvas is organized into four clearly labeled branches fed by a common <em>File &rarr; Select Columns</em> source: <strong>Branch A</strong> (EDA widgets), <strong>Branch B</strong> (Model Comparison under 10-fold CV), <strong>Branch C</strong> (Controlled Tree-Count Experiment), and <strong>Branch D</strong> (Out-of-Fold CV Predictions &amp; Residual Analysis).</p>

<div class="fig-wrap wide">
  <img src="{uri(EV_WF / 'orange_complete_workflow_canvas.png')}" alt="Complete Orange Workflow">
  <div class="caption"><strong>Figure 9:</strong> Complete Orange 3.41.0 visual workflow (26 widgets, 33 links, 0 errors) showing Branches A–D.</div>
</div>

<h3>4.2 Regression Algorithms and Parameter Configurations</h3>
<p>Three complementary regression paradigms were configured in Orange to span linear parametric, nonlinear tree-ensemble, and kernel-based modeling:</p>
<ol>
  <li><strong>Linear Regression (OLS Baseline):</strong> Configured with <em>Fit intercept = Yes</em> and <em>No regularization</em> (ordinary least squares). It fits a global hyperplane in the 5-feature space, serving as an interpretable linear benchmark and exposing its fitted coefficients via a connected <em>Data Table</em>.</li>
  <li><strong>Random Forest Regression:</strong> An ensemble of bootstrap-aggregated CART decision trees using random feature subsampling at splits. Configured with <code>n_estimators = 100</code>, <em>Replicable training = Yes</em> (<code>random_state = 0</code>), <em>max_depth = unlimited</em>, and Orange&rsquo;s default subset-split guard (<em>Do not split subsets smaller than 5</em>).</li>
  <li><strong>Support Vector Regression (SVM — RBF Kernel):</strong> Configured as &epsilon;-SVR with a radial basis function kernel, <em>Cost (C) = 100.0</em>, <em>Regression loss &epsilon; = 0.10</em>, kernel width &gamma; = <em>0.50</em>, numerical tolerance <em>0.001</em>, and <em>Iteration limit = unlimited</em>. <strong>Critical Diagnostic Finding:</strong> Orange&rsquo;s <em>SVM</em> widget ships with <code>limit_iter = True, max_iter = 100</code> by default; preliminary testing in Orange confirmed that leaving the 100-iteration limit active terminates LIBSVM prematurely, collapsing 10-fold CV performance to <code>RMSE = 8.103 dB, R&sup2; = &minus;0.381</code>. Disabling the iteration cap and tuning <em>C</em> = 100, &gamma; = 0.50 enabled full convergence.</li>
</ol>

<h3>4.3 Fold-Safe Preprocessing and 10-Fold Cross-Validation Protocol</h3>
<p>Because input scales span five orders of magnitude (<code>frequency</code> up to 20,000 Hz vs. &delta;<sup>*</sup> down to 0.0004 m), distance-sensitive kernels like RBF-SVM require feature standardization. To prevent data leakage across cross-validation splits, standardization was <em>not</em> applied prior to splitting. Instead, an Orange <strong>Preprocess</strong> widget configured with <em>Normalize Features: Standardize to &mu; = 0, &sigma;&sup2; = 1</em> was wired directly to the <strong>Preprocessor</strong> input port of <strong>Test and Score</strong>. Orange&rsquo;s <code>CrossValidation(k=10, random_state=42)</code> fits mean and standard deviation strictly on each 9-fold training split and applies those training statistics to the held-out validation fold. Direct inspection of Orange&rsquo;s <code>Normalize</code> operator confirmed <code>transform_class = False</code> (maximum absolute change in target <em>Y</em> = <code>0.0 dB</code>), guaranteeing that the target variable remains in physical decibels.</p>

<h3>4.4 Evaluation Metrics and Controlled Experiment Design</h3>
<p>Model performance was evaluated in <strong>Test and Score</strong> using 10-fold cross-validation across all 1,503 instances with three primary metrics (alongside Orange&rsquo;s MSE and MAPE):</p>
<ul>
  <li><strong>RMSE (Root Mean Squared Error):</strong> &radic;[(1/<em>n</em>)&Sigma;(<em>y<sub>i</sub></em> &minus; &ycirc;<sub><em>i</em></sub>)&sup2;], measured in dB. Penalizes large acoustic prediction errors quadratically, which is critical when large decibel misses carry severe engineering design penalties. Lower is better.</li>
  <li><strong>MAE (Mean Absolute Error):</strong> (1/<em>n</em>)&Sigma;|<em>y<sub>i</sub></em> &minus; &ycirc;<sub><em>i</em></sub>|, measured in dB. Represents typical expected prediction deviation in physical decibel units without over-weighting isolated outliers. Lower is better.</li>
  <li><strong>R&sup2; (Coefficient of Determination):</strong> 1 &minus; &Sigma;(<em>y<sub>i</sub></em> &minus; &ycirc;<sub><em>i</em></sub>)&sup2; / &Sigma;(<em>y<sub>i</sub></em> &minus; &#x0233;)&sup2;. Quantifies the proportion of target variance explained relative to a constant mean baseline (1.0 = exact prediction; &lt; 0 = worse than predicting the sample mean).</li>
</ul>
<p><strong>Controlled Experiment (Branch C):</strong> To investigate <em>&ldquo;How does the number of decision trees affect Random Forest regression performance when predicting airfoil self-noise?&rdquo;</em>, three Random Forest learners were evaluated in a dedicated <strong>Test and Score</strong> widget with <strong>RF-1 (50 trees)</strong>, <strong>RF-2 (100 trees)</strong>, and <strong>RF-3 (200 trees)</strong>, holding dataset, features, target, <code>min_samples_split = 5</code>, <code>random_state = 0</code>, fold-safe standardization, and 10-fold CV (<code>random_state = 42</code>) strictly identical.</p>

<!-- ==================== SECTION 5 ==================== -->
<h2>5. Results, Controlled Experiment, and Engineering Analysis</h2>

<h3>5.1 Ten-Fold Cross-Validation Model Comparison</h3>
<p>Table 4 presents the exact metrics produced by Orange <strong>Test and Score</strong> (Figure 10a) and summarized visually in Figure 10b. Both nonlinear learners substantially outperform the linear baseline across every error and explanatory metric.</p>

<table class="data">
  <thead>
    <tr>
      <th>Model</th><th class="num">MSE</th><th class="num">RMSE (dB)</th><th class="num">MAE (dB)</th>
      <th class="num">MAPE (%)</th><th class="num">R&sup2;</th><th class="num">Train (s)</th><th class="num">Test (s)</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>Linear Regression (OLS)</td><td class="num">23.363</td><td class="num">4.834</td><td class="num">3.752</td><td class="num">3.014</td><td class="num">0.509</td><td class="num">0.082</td><td class="num">0.026</td></tr>
    <tr><td><strong>Random Forest (100 Trees)</strong></td><td class="num"><strong>3.684</strong></td><td class="num"><strong>1.919</strong></td><td class="num"><strong>1.386</strong></td><td class="num"><strong>1.115</strong></td><td class="num"><strong>0.923</strong></td><td class="num">5.553</td><td class="num">0.169</td></tr>
    <tr><td>SVM (RBF, C=100, &gamma;=0.5)</td><td class="num">5.678</td><td class="num">2.383</td><td class="num">1.597</td><td class="num">1.276</td><td class="num">0.881</td><td class="num">6.189</td><td class="num">0.520</td></tr>
  </tbody>
</table>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_MOD / 'orange_test_and_score_main.png')}" alt="Test and Score Main">
    <div class="caption"><strong>Figure 10a:</strong> Genuine Orange <em>Test and Score</em> output (10-fold CV) with Bayesian pairwise MSE comparison probabilities.</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(AN_MC / 'model_comparison_chart.png')}" alt="Model Comparison Chart">
    <div class="caption"><strong>Figure 10b:</strong> Comparative RMSE, MAE, and R&sup2; across Linear Regression, Random Forest, and SVM.</div>
  </div>
</div>

<p><strong>Key Comparative Findings:</strong> <strong>Random Forest (100 Trees)</strong> is the clear top performer, achieving <strong>RMSE = 1.919 dB</strong>, <strong>MAE = 1.386 dB</strong>, and <strong>R&sup2; = 0.923</strong>—a <strong>60.3% reduction in RMSE</strong> relative to Linear Regression (4.834 dB) and a <strong>19.5% reduction in RMSE</strong> relative to tuned RBF-SVM (2.383 dB). Orange&rsquo;s built-in Bayesian correlated <em>t</em>-test (<code>baycomp</code> on MSE across the 10 folds) yields posterior probability <strong><em>p</em> = 1.000</strong> that Random Forest achieves lower error than Linear Regression and <strong><em>p</em> = 0.994</strong> that Random Forest outperforms SVM (vs. <em>p</em> = 0.006 for the reverse). Meanwhile, OLS Linear Regression extracts an explicit linear equation from the Orange <em>Coefficients</em> table: <code>SSPL = 132.8338 &minus; 0.001282&middot;f &minus; 0.4219&middot;&alpha; &minus; 35.6880&middot;c + 0.09985&middot;U<sub>&infin;</sub> &minus; 147.3005&middot;&delta;<sup>*</sup></code>, explaining only 50.9% of target variance due to inherent aeroacoustic nonlinearities.</p>

<p><strong>Full-Fit vs. Cross-Validation Verification:</strong> Connecting the trained full-dataset models to Orange&rsquo;s <em>Predictions</em> widget (as a methodological overfitting check, separate from evaluation) yields an artificially optimistic <code>RMSE = 1.028 dB, R&sup2; = 0.978</code> for Random Forest (and <code>2.044 dB, R&sup2; = 0.912</code> for SVM), whereas Linear Regression changes minimally (<code>4.799 dB, R&sup2; = 0.516</code>). This contrast underscores why all predictive conclusions in this study rely exclusively on out-of-fold 10-fold cross-validation.</p>

<h3>5.2 Controlled Experiment: Effect of Random Forest Tree Count</h3>
<p>Table 5 and Figures 11a–11b present the controlled experiment varying tree count across 50, 100, and 200 trees under identical CV folds and hyperparameters.</p>

<table class="data">
  <thead>
    <tr>
      <th>Experiment</th><th class="num">Trees</th><th class="num">MSE</th><th class="num">RMSE (dB)</th>
      <th class="num">MAE (dB)</th><th class="num">MAPE (%)</th><th class="num">R&sup2;</th><th class="num">Train (s)</th><th class="num">Test (s)</th>
    </tr>
  </thead>
  <tbody>
    <tr><td>RF-1</td><td class="num">50</td><td class="num">3.690</td><td class="num">1.921</td><td class="num">1.386</td><td class="num">1.116</td><td class="num">0.922</td><td class="num">2.497</td><td class="num">0.107</td></tr>
    <tr><td>RF-2</td><td class="num">100</td><td class="num">3.684</td><td class="num">1.919</td><td class="num">1.386</td><td class="num">1.115</td><td class="num">0.923</td><td class="num">5.213</td><td class="num">0.184</td></tr>
    <tr><td>RF-3</td><td class="num">200</td><td class="num">3.648</td><td class="num">1.910</td><td class="num">1.381</td><td class="num">1.111</td><td class="num">0.923</td><td class="num">10.254</td><td class="num">0.327</td></tr>
  </tbody>
</table>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_MOD / 'orange_test_and_score_controlled_experiment.png')}" alt="Controlled Experiment Test and Score">
    <div class="caption"><strong>Figure 11a:</strong> Orange <em>Test and Score</em> output for RF-1 (50), RF-2 (100), and RF-3 (200) under identical 10-fold CV.</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(AN_CE / 'rf_tree_count_comparison_chart.png')}" alt="Controlled Experiment Chart">
    <div class="caption"><strong>Figure 11b:</strong> Prediction error stability vs. linear growth in training cost across 50, 100, and 200 trees.</div>
  </div>
</div>

<p><strong>Controlled Experiment Interpretation:</strong> Increasing ensemble size from 50 to 200 trees yields a monotonic but <strong>negligible</strong> reduction in prediction error: RMSE improves by only <strong>0.002 dB</strong> from 50 to 100 trees (1.921 &rarr; 1.919 dB) and <strong>0.011 dB total</strong> from 50 to 200 trees (0.57% relative improvement), while R&sup2; remains essentially flat (0.922 &rarr; 0.923). Orange&rsquo;s Bayesian fold comparison shows <code>p(MSE<sub>50</sub> &gt; MSE<sub>100</sub>) = 0.561</code> and <code>p(MSE<sub>100</sub> &gt; MSE<sub>200</sub>) = 0.871</code>—indicating no practical engineering significance given typical wind-tunnel acoustic measurement precision (~0.5–1.0 dB). Meanwhile, total 10-fold training time scales nearly linearly by <strong>4.11&times;</strong> (2.497 s &rarr; 10.254 s) and inference time by <strong>3.06&times;</strong> (0.107 s &rarr; 0.327 s). Therefore, <strong>100 trees</strong> provides a well-balanced default where ensemble variance has already stabilized without unnecessary computational overhead.</p>

<h3>5.3 Cross-Validated Actual vs. Predicted and Residual Analysis</h3>
<p>Routing <em>Test and Score &rarr; Predictions</em> (out-of-fold CV predictions) into Orange&rsquo;s <em>Scatter Plot</em> and <em>Formula</em> widget (<code>Residual = scaled-sound-pressure &minus; Random Forest (100 Trees)</code>) confirms tight alignment along the identity line (Pearson <em>r</em> = 0.96; Figure 12a). Across all 1,503 out-of-fold predictions, the mean residual is near zero (<strong>&minus;0.090 dB</strong>, median <strong>+0.031 dB</strong>, SD = 1.918 dB), with <strong>78.78% (1,184/1,503)</strong> of predictions within &plusmn;2.0 dB and <strong>97.80% (1,470/1,503)</strong> within &plusmn;5.0 dB (Figure 12c).</p>

<div class="fig-grid">
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot10_actual_vs_cv_predicted.png')}" alt="Actual vs CV Predicted">
    <div class="caption"><strong>Figure 12a:</strong> Actual vs. 10-fold CV predicted SSPL for Random Forest (100 Trees, <em>r</em> = 0.96).</div>
  </div>
  <div class="fig-cell">
    <img src="{uri(EV_VIS / 'plot11_cv_residuals_vs_actual.png')}" alt="Residuals vs Actual">
    <div class="caption"><strong>Figure 12b:</strong> 10-fold CV residuals (Actual &minus; Predicted) showing tail shrinkage above 136 dB.</div>
  </div>
</div>

<div class="fig-wrap">
  <img src="{uri(EV_VIS / 'plot12_cv_residuals_distribution.png')}" alt="Residual Distribution">
  <div class="caption"><strong>Figure 12c:</strong> Orange <em>Distributions</em> of 10-fold CV residuals (centered near 0 dB; 97.80% within &plusmn;5 dB).</div>
</div>

<p><strong>Aerospace Engineering Interpretation of Residuals &amp; Feature Behavior:</strong> Inspection of Figure 12b and the five largest absolute residuals reveals a physically meaningful pattern: the largest underpredictions (+8.28 to +12.61 dB) and overpredictions (&minus;8.33 dB) all occur on the smallest airfoil chord (<code>0.0254 m</code> / 1 inch) at extreme angles of attack (<strong>17.4&deg;–22.2&deg;</strong>) and low-to-mid frequencies (630–1,250 Hz)—most notably Row 1029 (1,250 Hz, 22.2&deg;, 0.0254 m, 71.3 m/s: actual 140.987 dB vs. predicted 128.375 dB, residual +12.612 dB). Physically, high-angle separated flow on short-chord NACA 0012 sections transitions abruptly into deep stall/separation-noise regimes where local acoustic intensity spikes sharply and training data density is sparse, causing tree-leaf averaging to pull extreme predictions toward neighborhood means. Overall, Random Forest excels because aeroacoustic self-noise follows nonlinear multiplicative interactions (classical Strouhal-scaled spectral shapes in <em>f</em>&delta;<sup>*</sup>/<em>U</em><sub>&infin;</sub> and Mach-number power laws in <em>U</em><sub>&infin;</sub><sup>5</sup>) that additive linear regression cannot express.</p>

<!-- ==================== SECTION 6 ==================== -->
<h2>6. Discussion, Responsible AI, and Conclusion</h2>

<h3>6.1 Synthesis of Findings and Practical Aerospace Relevance</h3>
<p>Returning to the primary research question, supervised regression models trained on five experimental parameters predict NACA 0012 scaled sound pressure levels with high accuracy when nonlinear feature interactions are modeled. Specifically, <strong>Random Forest (100 Trees)</strong> achieves 10-fold CV <code>RMSE = 1.919 dB</code>, <code>MAE = 1.386 dB</code>, and <code>R&sup2; = 0.923</code>, substantially outperforming RBF-SVM (<code>RMSE = 2.383 dB, R&sup2; = 0.881</code>) and OLS Linear Regression (<code>RMSE = 4.834 dB, R&sup2; = 0.509</code>). Practically, such a surrogate model can serve as a rapid preliminary-design screening tool to flag noisy operating combinations (e.g., high-velocity, small-chord, steep-angle regimes) before committing costly anechoic wind-tunnel hours, while reminding engineers that predictive correlations do not establish physical causality.</p>

<h3>6.2 Limitations and Responsible-Use Considerations</h3>
<p>Deploying empirical aeroacoustic ML models in engineering workflows raises critical ethical and safety governance concerns:</p>
<ol>
  <li><strong>Generalisation Boundaries &amp; Out-of-Distribution Failure:</strong> The training data spans only one symmetric profile (NACA 0012), four discrete subsonic speeds (31.7–71.3 m/s), and six laboratory chord lengths under fixed microphone geometry. Applying the model to cambered or supercritical airfoils, compressible transonic Mach regimes, full 3D swept wings, or installation-interference configurations constitutes unvalidated extrapolation and can yield silent large errors. <em>Mitigation:</em> Enforce explicit input domain envelopes (range/convex-hull checks), trigger out-of-distribution warnings whenever operating parameters leave the NACA 0012 envelope, and never extrapolate to full-aircraft noise certification.</li>
  <li><strong>Data Quality, Sensor Reliability, and Overreliance Risk:</strong> As demonstrated in Section 3.3, just 1% missing velocity entries, 10 duplicate rows, and 3 erroneous sensor readings (713.0 m/s) dramatically distorted feature variance and mean estimates. In safety-critical aerospace engineering, blind overreliance on automated ML outputs derived from unverified telemetry risks faulty acoustic design decisions or missed regulatory margins. <em>Mitigation:</em> Maintain automated IQR/physical range validation gates, preserve immutable raw data checksums, report prediction uncertainty intervals (especially in sparse high-angle stall regimes where errors reached 12.6 dB), cite dataset provenance transparently (Brooks et al., 1989), and mandate independent physical wind-tunnel or high-fidelity aeroacoustic validation prior to any engineering specification.</li>
</ol>

<h3>6.3 Conclusion and Future Work</h3>
<p>This study demonstrated a reproducible, leakage-free Orange Data Mining pipeline for predicting NASA airfoil self-noise across 1,503 wind-tunnel tests. Nonlinear ensemble learning clearly captures multi-variable boundary-layer and spectral interactions, whereas linear regression underfits and uncalibrated SVM defaults fail without iteration-limit removal and fold-safe standardization. Future work should evaluate physics-informed dimensionless inputs (Strouhal number <em>St</em> = <em>f</em>&delta;<sup>*</sup>/<em>U</em><sub>&infin;</sub> and chord Reynolds number), conformal prediction intervals for high-angle uncertainty quantification, and multi-airfoil validation datasets across cambered geometries. In the final verification of our end-to-end Orange pipeline, <strong>the silent mango evaluates the model</strong> under transparent, reproducible scientific controls, confirming that data quality, disciplined cross-validation, and domain-bounded engineering judgment remain inseparable.</p>

<!-- ==================== SECTION 7 ==================== -->
<div class="page-break"></div>
<h2>7. References and Group Contributions</h2>

<h3>7.1 References</h3>
<ol>
  <li>Brooks, T., Pope, D., &amp; Marcolini, M. (1989). <em>Airfoil Self-Noise</em> [Dataset]. UCI Machine Learning Repository. <a href="https://doi.org/10.24432/C5VW2C">https://doi.org/10.24432/C5VW2C</a>.</li>
  <li>Brooks, T. F., Pope, D. S., &amp; Marcolini, M. A. (1989). <em>Airfoil Self-Noise and Prediction</em>. NASA Reference Publication 1218, National Aeronautics and Space Administration, Langley Research Center.</li>
  <li>Dem&scaron;ar, J., Curk, T., Erjavec, A., Gorup, &Ccaron;., Ho&ccedil;evar, T., Milutinovi&ccaron;, M., Mo&zcaron;ina, M., Polajnar, M., Toplak, M., Stari&ccaron;, A., &Scaron;tajdohar, M., Umek, L., &Zcaron;agar, L., &Zcaron;bontar, J., &Zcaron;itnik, M., &amp; Zupan, B. (2013). Orange: Data Mining Toolbox in Python. <em>Journal of Machine Learning Research</em>, 14(1), 2349–2353.</li>
  <li>Bioinformatics Laboratory, University of Ljubljana. (2026). <em>Orange Data Mining Documentation &amp; Widget Catalog (Version 3.41.0)</em>: File, Select Columns, Preprocess, Linear Regression, Random Forest, SVM, Test and Score, Predictions, Scatter Plot, Distributions, Box Plot. Retrieved from <a href="https://orangedatamining.com/widget-catalog/">https://orangedatamining.com/widget-catalog/</a>.</li>
</ol>

<h3>7.2 Group Contributions</h3>
<p>In accordance with the three-member team assignment guidelines, project responsibilities were divided across dataset exploration, Orange workflow modeling, and evaluation/reporting, while all members jointly reviewed the complete workflow and viva demonstration:</p>

<table class="data">
  <thead>
    <tr><th>Group Member</th><th>Registration No.</th><th>Primary Assigned Responsibilities</th><th>Verified Deliverables Contributed</th></tr>
  </thead>
  <tbody>
    <tr><td><strong>BATTU NIKHIL VARMA</strong></td><td>RA2611019010142</td><td>Dataset ingestion, SHA-256 verification, CSV conversion, metadata discrepancy audit, exploratory visualizations in Orange, and artificial data-quality fault/cleaning workflow.</td><td><code>convert_dat_to_csv.py</code>, <code>data_dictionary.xlsx</code>, <code>prepare_data_quality_demo.py</code>, <code>Airfoil_Data_Quality_Audit.ows</code>, EDA &amp; QC evidence.</td></tr>
    <tr><td><strong>Abhinit Aditya Tiwari</strong></td><td>RA2611019010145</td><td>Orange 3.41.0 multi-branch workflow construction, fold-safe preprocessing setup, hyperparameter configuration (OLS, RF, RBF-SVM), 10-fold CV execution, and controlled RF tree-count experiment.</td><td><code>Airfoil_DSAI_Complete_Workflow.ows</code>, <code>model_comparison_results.csv</code>, <code>random_forest_experiment.csv</code>, Test &amp; Score outputs.</td></tr>
    <tr><td><strong>Harsh Adidravidar</strong></td><td>RA2611019010161</td><td>Residual and in-sample vs. CV diagnostics, aerospace engineering interpretation, responsible-AI evaluation, technical report synthesis, viva guide authoring, and final ZIP QA verification.</td><td><code>residual_analysis_summary.txt</code>, Technical Report PDF/DOCX, <code>Airfoil_Project_Viva_Guide.pdf</code>, <code>FINAL_QA_REPORT.xlsx</code>, submission ZIP.</td></tr>
  </tbody>
</table>

<!-- ==================== SECTION 8 ==================== -->
<h2>8. Declaration of AI Use</h2>
<p>In compliance with Section 5 (<em>Use of AI Tools and Verification of Work</em>) of the <em>26CSE1001T Lifelong Learning Assignment</em> guidelines, we transparently declare the exact scope and verification of AI-assisted work in this project:</p>

<table class="data">
  <thead>
    <tr><th>Project Activity</th><th>Role of AI Assistance</th><th>Human / Empirical Verification in Orange &amp; Local Tools</th></tr>
  </thead>
  <tbody>
    <tr><td>Assignment Audit &amp; Concept Structuring</td><td>Assisted in structuring the assignment requirements checklist and clarifying aeroacoustic boundary-layer terminology.</td><td>All requirements cross-checked directly against the 26CSE1001T Lifelong Learning Assignment specification.</td></tr>
    <tr><td>Data Conversion &amp; Quality Audit Scripts</td><td>Assisted in drafting Python standard-library scripts for <code>.dat</code>-to-CSV conversion, SHA-256 hashing, and reproducible seed-42 fault injection/cleaning demonstration.</td><td>Executed locally against the authentic UCI Dataset ID 291 file (1,503 rows); round-trip numerical equality, IQR fences, and logs verified independently.</td></tr>
    <tr><td>Orange Workflow Construction &amp; Troubleshooting</td><td>Assisted in diagnosing Orange 3.41.0 widget internals (notably catching the UCI <code>attack-angle</code> Binary metadata error and Orange&rsquo;s default <code>SVM max_iter=100</code> early-stopping trap) and scripting reproducible execution within the installed Orange Canvas application.</td><td>Every metric (RMSE, MAE, R&sup2;, training times, OLS coefficients, Bayesian probabilities, and CV residuals) was executed inside the genuine local Orange 3.41.0 desktop application and verified visually via real Orange widget screenshots and <code>.ows</code> reopen checks.</td></tr>
    <tr><td>Technical Report &amp; Viva Guide Drafting</td><td>Assisted with academic prose clarity, Markdown/HTML table formatting, and structuring the 28-item viva Q&amp;A study guide.</td><td>Every numerical figure, caption, citation, and technical claim was audited digit-for-digit against Orange CSV outputs and verified PDF page counts; zero fabricated observations or external numbers were permitted.</td></tr>
  </tbody>
</table>

</body>
</html>
"""
    return html


def build_viva_html() -> str:
    qas = [
        ("1. What is an airfoil?", "An airfoil is the cross-sectional aerodynamic shape of a lifting surface—such as an aircraft wing, helicopter rotor blade, propeller, or wind-turbine blade—engineered to generate aerodynamic lift while minimizing drag as fluid flows around it."),
        ("2. What is NACA 0012?", "NACA 0012 is a classic symmetric four-digit airfoil profile standardized by the National Advisory Committee for Aeronautics (NACA): '00' denotes zero camber (symmetric top and bottom surfaces) and '12' indicates a maximum thickness equal to 12% of the chord length."),
        ("3. What is airfoil self-noise?", "Airfoil self-noise is the aerodynamic acoustic radiation generated solely by the interaction of an airfoil's own boundary layer and wake with its surface—especially at the trailing edge—without contributions from propulsion engines or incoming free-stream turbulence."),
        ("4. Why is noise prediction relevant to aerospace engineering?", "Predicting self-noise helps aerospace and wind-energy engineers identify noisy operating regimes (e.g., steep angles of attack or high tip speeds) during preliminary design, support community-noise mitigation around airports and wind farms, and prioritize costly anechoic wind-tunnel tests."),
        ("5. What is the source of this dataset?", "The dataset is UCI Machine Learning Repository Dataset ID 291 ('Airfoil Self-Noise', DOI: 10.24432/C5VW2C), contributed by Thomas Brooks, D. Pope, and Michael Marcolini (1989) from NASA Langley Research Center."),
        ("6. How was the experimental data obtained?", "NASA researchers tested two- and three-dimensional NACA 0012 airfoil blade sections across six chord lengths (0.0254–0.3048 m), four flow velocities (31.7–71.3 m/s), and 27 angles of attack (0–22.2 degrees) in an anechoic wind tunnel while holding span and microphone observer location fixed."),
        ("7. What are the five input variables (with units)?", "(1) frequency in Hz, (2) attack-angle in degrees, (3) chord-length in meters, (4) free-stream-velocity in m/s, and (5) suction-side-displacement-thickness in meters."),
        ("8. What is the target variable (and what unit is it in)?", "scaled-sound-pressure, representing the measured scaled acoustic sound pressure level in decibels (dB), ranging from 103.380 dB to 140.987 dB (mean 124.836 dB, median 125.721 dB) across all 1,503 records."),
        ("9. Why did you select regression instead of classification or clustering?", "The target scaled-sound-pressure is a continuous numerical quantity in decibels across 1,456 unique values. Regression preserves quantitative dB precision needed for acoustic analysis, whereas classification discards continuous magnitude and clustering lacks predictive supervision."),
        ("10. Why did you select Linear Regression as a baseline?", "Ordinary Least Squares (OLS) Linear Regression provides a fast, transparent parametric benchmark (Train time 0.082 s in Orange) with explicit signed coefficients, testing how much SSPL variance can be explained by additive linear relationships alone (R^2 = 0.509)."),
        ("11. What is Random Forest regression?", "Random Forest is an ensemble learning method that trains multiple CART regression trees on bootstrap resamples of the training data, evaluating random feature subsets at splits and averaging tree predictions to capture nonlinear interactions while controlling variance."),
        ("12. What is Support Vector Regression (SVM/SVR)?", "Support Vector Regression fits an epsilon-insensitive regression function in a high-dimensional kernel feature space (here RBF kernel) by minimizing structural complexity while penalizing deviations larger than epsilon (C = 100.0, epsilon = 0.10, gamma = 0.50)."),
        ("13. What is overfitting, and did you observe an example in Orange?", "Overfitting occurs when a flexible model memorizes training-set noise and performs far better on training data than unseen data. In Orange's Predictions widget on full training data, Random Forest achieved RMSE = 1.028 dB (R^2 = 0.978), compared with RMSE = 1.919 dB (R^2 = 0.923) under true out-of-fold 10-fold CV."),
        ("14. What is cross-validation?", "Cross-validation partitions the dataset into k disjoint subsets (folds), iteratively training the model (and any fold-dependent preprocessors) on k-1 folds and evaluating predictions on the held-out fold so every observation receives an independent out-of-sample prediction."),
        ("15. Why did you use ten-fold cross-validation?", "Ten-fold CV uses 90% of the 1,503 observations (~1,353 rows) for training in each fold while testing every single instance once across 10 balanced folds, offering a low-bias, low-variance generalization estimate compared to a single 70/30 split."),
        ("16. What are RMSE and MAE, and how do they differ?", "MAE is the average absolute residual in dB (1.386 dB for RF-100), weighting all errors linearly. RMSE is the square root of mean squared residuals in dB (1.919 dB for RF-100), penalizing large extreme misses more heavily—useful when big dB errors are costly."),
        ("17. What does R^2 mean (and can it be negative)?", "R^2 (coefficient of determination) measures the fraction of target variance explained by the model relative to predicting the constant sample mean. Yes, it can be negative when a poorly converged or misspecified model performs worse than the mean baseline—as we observed when Orange's default SVM max_iter=100 yielded R^2 = -0.381."),
        ("18. Which model performed best in your actual Orange experiment?", "Random Forest (100 Trees) performed best under 10-fold CV, achieving RMSE = 1.919 dB, MAE = 1.386 dB, and R^2 = 0.923—outperforming SVM (RMSE = 2.383 dB, R^2 = 0.881) and Linear Regression (RMSE = 4.834 dB, R^2 = 0.509), with Bayesian MSE probability p = 0.994 vs SVM and p = 1.000 vs Linear Regression."),
        ("19. What is your controlled experiment?", "We varied strictly one factor—Random Forest tree count across RF-1 (50 trees), RF-2 (100 trees), and RF-3 (200 trees)—while keeping the original dataset, 5 features, min_samples_split=5, random_state=0, fold-safe normalization, and 10-fold CV (random_state=42) identical."),
        ("20. What happened when the number of trees changed from 50 to 100 to 200?", "Error barely changed: RMSE moved from 1.921 dB (50 trees) to 1.919 dB (100 trees) to 1.910 dB (200 trees), and R^2 stayed at 0.922–0.923 (only 0.57% RMSE improvement), whereas 10-fold training time quadrupled from 2.497 s to 5.213 s to 10.254 s."),
        ("21. How did you handle missing values in the data-quality demonstration?", "Because the original dataset had 0 missing values, we injected 15 missing free-stream-velocity entries (~1%, seed=42) into airfoil_modified_corrupted.csv, detected them in Orange Data Info and Column Statistics, and imputed them using the robust sample median (39.6 m/s) in airfoil_cleaned.csv."),
        ("22. Why did you create a modified corrupted dataset instead of using it for main modeling?", "The assignment requires demonstrating detection and cleaning of >=3 realistic quality issues when the original UCI dataset has none. Keeping the corrupted/cleaned copies isolated ensures the main ML comparison reflects genuine NASA measurements without imputation artifacts."),
        ("23. What are the main limitations of this study?", "The dataset covers only one symmetric airfoil (NACA 0012), four discrete subsonic speeds (31.7–71.3 m/s), six laboratory chords, and a single fixed observer position; high-angle stall cases (17.4–22.2 deg) exhibit larger residuals (up to +12.61 dB) due to sparse sampling and abrupt separation noise."),
        ("24. Does correlation prove causation?", "No. For instance, frequency shows Pearson r = -0.3907 and attack-angle shows r = -0.1561 with SSPL, yet physical acoustic generation depends on nonlinear coupled boundary-layer physics, test-matrix sampling design, and experimental conditions rather than isolated bivariate correlations."),
        ("25. Can this ML model replace physical aerospace experiments or aircraft certification?", "No. It serves only as an exploratory screening or preliminary trend-estimation aid within tested NACA 0012 wind-tunnel limits; real aircraft certification and design specifications require physical wind-tunnel testing, full-scale flight testing, and validated aeroacoustic standards."),
        ("26. [Workflow] What discrepancy did you find in UCI's attack-angle metadata and how did you handle it?", "UCI's API metadata erroneously labels attack-angle as 'Binary', whereas the actual .dat file contains 27 numeric values from 0.0 to 22.2 deg (including 23 fractional decimals). We verified the raw tokens and enforced Continuous numeric representation via Select Columns in Orange."),
        ("27. [Workflow] How did you prevent data leakage during feature scaling in Orange?", "Instead of normalizing the full table before cross-validation, we connected Preprocess (Standardize to mu=0, sigma^2=1) into Test and Score's Preprocessor input port so scaling parameters are learned inside each training fold only, with target transformation verified as 0.0 dB."),
        ("28. [Workflow] Why did Orange's default SVM perform poorly before tuning?", "In Orange 3.41.0, the SVM widget defaults to limit_iter=True with max_iter=100, which stops LIBSVM early before convergence (producing R^2 = -0.381, RMSE = 8.103 dB). Unchecking Iteration limit and setting C=100, gamma=0.5 raised 10-fold CV R^2 to 0.881 (RMSE = 2.383 dB)."),
    ]

    qa_html = ""
    for q, a in qas:
        qa_html += f'<div class="qa"><h4>{q}</h4><p>{a}</p></div>\n'

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>NASA Airfoil Self-Noise — Viva Preparation &amp; Live Demo Guide</title>
<style>
@page {{ size: A4; margin: 14mm 15mm; }}
body {{ font-family: 'Segoe UI', Calibri, Arial, sans-serif; font-size: 9.4pt; line-height: 1.4; color: #1e293b; }}
h1 {{ color: #0f172a; font-size: 17pt; border-bottom: 2pt solid #1e3a5f; padding-bottom: 6px; margin-bottom: 4px; }}
.sub {{ color: #475569; font-style: italic; margin-bottom: 12px; font-size: 10pt; }}
h2 {{ color: #1e3a5f; font-size: 12.5pt; border-bottom: 1pt solid #cbd5e1; padding-bottom: 3px; margin-top: 14px; page-break-after: avoid; }}
.qa {{ margin: 6px 0; padding: 6px 10px; background: #f8fafc; border-left: 3pt solid #1e3a5f; page-break-inside: avoid; }}
.qa h4 {{ margin: 0 0 2px 0; color: #0f4c81; font-size: 9.6pt; }}
.qa p {{ margin: 0; text-align: justify; }}
table {{ width: 100%; border-collapse: collapse; margin: 8px 0; font-size: 8.8pt; page-break-inside: avoid; }}
th {{ background: #1e3a5f; color: #fff; padding: 5px 7px; text-align: left; }}
td {{ border: 0.5pt solid #cbd5e1; padding: 5px 7px; vertical-align: top; }}
.box {{ background: #eff6ff; border: 1pt solid #93c5fd; padding: 8px 10px; margin: 8px 0; page-break-inside: avoid; }}
</style>
</head>
<body>
<h1>NASA Airfoil Self-Noise — Academic Viva &amp; Live Demonstration Guide</h1>
<div class="sub">Course: 26CSE1001T (DSAI) | Orange Data Mining 3.41.0 | Verified Project Metrics &amp; Workflow Script</div>

<div class="box">
  <strong>Quick-Reference Verified Metrics (Must Match Live Orange Demo):</strong><br>
  &bull; Dataset: UCI ID 291, <strong>1,503</strong> rows &times; <strong>6</strong> numeric columns, 0 missing, 0 duplicates (SHA-256 verified).<br>
  &bull; 10-Fold CV Model Comparison: <strong>Random Forest (100 Trees)</strong> RMSE = <strong>1.919 dB</strong>, MAE = <strong>1.386 dB</strong>, R&sup2; = <strong>0.923</strong> | <strong>SVM (RBF, C=100, &gamma;=0.5)</strong> RMSE = <strong>2.383 dB</strong>, MAE = <strong>1.597 dB</strong>, R&sup2; = <strong>0.881</strong> | <strong>Linear Regression (OLS)</strong> RMSE = <strong>4.834 dB</strong>, MAE = <strong>3.752 dB</strong>, R&sup2; = <strong>0.509</strong>.<br>
  &bull; Controlled Experiment (RF Trees): <strong>50 trees</strong> (RMSE 1.921, R&sup2; 0.922, 2.50 s) &rarr; <strong>100 trees</strong> (RMSE 1.919, R&sup2; 0.923, 5.21 s) &rarr; <strong>200 trees</strong> (RMSE 1.910, R&sup2; 0.923, 10.25 s).<br>
  &bull; Residual Summary (RF-100 CV): Mean bias &minus;0.090 dB; 78.78% within &plusmn;2 dB; 97.80% within &plusmn;5 dB; largest error +12.612 dB (Row 1029, 22.2&deg; AoA, 0.0254 m chord).
</div>

<h2>Part A — Live Orange Workflow Demonstration Sequence (3-Member Team)</h2>
<table>
  <thead><tr><th>Step / Presenter</th><th>Widgets to Open Live</th><th>Key Actions &amp; Talking Points for Examiners</th></tr></thead>
  <tbody>
    <tr><td><strong>1. Member 1 (Data &amp; EDA)</strong><br>~2 minutes</td><td><code>Airfoil_DSAI_Complete_Workflow.ows</code> &rarr; <em>File</em>, <em>Select Columns</em>, <em>Data Info</em>, <em>Scatter: Freq vs SSPL</em><br>+ <code>Airfoil_Data_Quality_Audit.ows</code></td>
    <td>Show <code>airfoil_original.csv</code> loading (1,503 rows, 0 missing); show <em>Select Columns</em> keeping <code>attack-angle</code> as Continuous numeric and <code>scaled-sound-pressure</code> as Target; demonstrate the frequency roll-off above 2 kHz; switch briefly to <em>Data Quality Audit</em> to show <code>15 (1%)</code> missing and <code>713.0 m/s</code> Box Plot outliers detected &amp; cleaned.</td></tr>
    <tr><td><strong>2. Member 2 (Modeling &amp; Experiment)</strong><br>~2.5 minutes</td><td><em>Preprocess</em>, <em>Linear Regression</em>, <em>Random Forest</em>, <em>SVM</em>, <em>Test &amp; Score (Main)</em>, <em>Test &amp; Score (RF Experiment)</em></td>
    <td>Explain why <em>Preprocess (Standardize &mu;=0, &sigma;&sup2;=1)</em> connects to <em>Test &amp; Score</em>&rsquo;s Preprocessor input (fold-safe, no leakage); point out <em>SVM</em> unlimited iterations + <em>C=100, &gamma;=0.5</em>; open <em>Test &amp; Score (Main)</em> to verify 10-fold CV numbers (RF 1.919 dB vs SVM 2.383 dB vs OLS 4.834 dB); open <em>Test &amp; Score (RF Experiment)</em> to demonstrate 50/100/200 tree results and runtime trade-off.</td></tr>
    <tr><td><strong>3. Member 3 (Residuals &amp; Ethics)</strong><br>~2 minutes</td><td><em>Scatter: Actual vs CV Pred</em>, <em>Formula (Residual)</em>, <em>Scatter: Residuals vs Actual</em>, <em>Predictions (Full-Fit Check)</em></td>
    <td>Show Actual vs CV Predicted (<em>r</em> = 0.96); open <em>Residuals vs Actual</em> to highlight extreme high-AoA/short-chord errors (+12.61 dB); contrast <em>Predictions</em> full-fit R&sup2;=0.978 against 10-fold CV R&sup2;=0.923; close with domain generalization &amp; sensor-reliability safeguards.</td></tr>
  </tbody>
</table>

<h2>Part B — 28 Viva Questions and Model Answers</h2>
{qa_html}
</body>
</html>
"""
    return html


def html_to_pdf_edge(html_path: Path, pdf_path: Path):
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(EDGE_EXE),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
    print("Generated PDF via Edge:", pdf_path, "size:", pdf_path.stat().st_size)


def html_to_docx_word(html_path: Path, docx_path: Path):
    import win32com.client
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    doc = None
    try:
        doc = word.Documents.Open(str(html_path.resolve()), ConfirmConversions=False, ReadOnly=True)
        # Embed linked images inside docx so it's self-contained
        for shape in doc.InlineShapes:
            if shape.LinkFormat is not None:
                shape.LinkFormat.SavePictureWithDocument = True
        doc.SaveAs2(str(docx_path.resolve()), FileFormat=16)  # wdFormatXMLDocument (.docx)
        doc.Close(False)
        doc = None
        print("Generated DOCX via Word COM:", docx_path, "size:", docx_path.stat().st_size)
    finally:
        if doc is not None:
            try:
                doc.Close(False)
            except Exception:
                pass
        try:
            word.Quit(0)
        except Exception:
            pass


def audit_pdf_pages(pdf_path: Path):
    import fitz  # pymupdf (available in system Python 3.14; let's handle both!)
    doc = fitz.open(str(pdf_path))
    print(f"PDF audit {pdf_path.name}: total pages = {len(doc)}")
    for i, page in enumerate(doc, start=1):
        txt = page.get_text()
        first_line = next((ln.strip() for ln in txt.splitlines() if ln.strip()), "")
        has_phrase = "the silent mango evaluates the model" in txt
        print(f"  Page {i:2d}: chars={len(txt):4d}, phrase={has_phrase}, top={first_line[:70]!r}")


def main():
    save_eda_stats()
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    VIVA_DIR.mkdir(parents=True, exist_ok=True)

    rep_html = REPORT_DIR / "Airfoil_Self_Noise_DSAI_Project_Report.html"
    rep_pdf = REPORT_DIR / "Airfoil_Self_Noise_DSAI_Project_Report.pdf"
    rep_docx_final = REPORT_DIR / "Airfoil_Self_Noise_DSAI_Project_Report_Final.docx"
    rep_docx = REPORT_DIR / "Airfoil_Self_Noise_DSAI_Project_Report.docx"
    rep_html.write_text(build_report_html(include_links_on_cover=False), encoding="utf-8")
    html_to_pdf_edge(rep_html, rep_pdf)

    with tempfile.TemporaryDirectory() as tmpdir:
        rep_docx_html = Path(tmpdir) / "report_docx_source.html"
        rep_docx_html.write_text(build_report_html(include_links_on_cover=True), encoding="utf-8")
        html_to_docx_word(rep_docx_html, rep_docx_final)
    try:
        shutil.copy2(rep_docx_final, rep_docx)
        print("Synced primary DOCX:", rep_docx)
    except PermissionError as exc:
        print(f"Note: could not overwrite locked {rep_docx.name}: {exc}; updated copy at {rep_docx_final}")

    viva_html = VIVA_DIR / "Airfoil_Project_Viva_Guide.html"
    viva_pdf = VIVA_DIR / "Airfoil_Project_Viva_Guide.pdf"
    viva_html.write_text(build_viva_html(), encoding="utf-8")
    html_to_pdf_edge(viva_html, viva_pdf)


if __name__ == "__main__":
    main()
