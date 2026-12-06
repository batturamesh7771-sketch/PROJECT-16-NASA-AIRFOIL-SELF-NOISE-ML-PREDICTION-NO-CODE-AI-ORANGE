#!/usr/bin/env python3
"""
1. Generate the Controlled Experiment comparison chart and Model Comparison chart
   from the verified Orange Test & Score CSV outputs.
2. Reopen Airfoil_DSAI_Complete_Workflow.ows in a fresh Orange Canvas session,
   verify all 26 widgets execute with 0 errors, refine annotation/node spacing so
   all 4 branches fit cleanly without overlap, capture full-canvas screenshot,
   re-save 03_ORANGE_WORKFLOW/Airfoil_DSAI_Complete_Workflow.ows, and save
   portable 09_FINAL_SUBMISSION/Airfoil_DSAI_Complete_Workflow.ows using
   basedir-relative path Dataset/airfoil_original.csv.
"""

import csv
import os
import shutil
import sys
import time
import traceback
from contextlib import ExitStack
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from AnyQt.QtCore import QTimer, Qt
from AnyQt.QtWidgets import QApplication, QGraphicsView
from orangecanvas.registry import set_global_registry
from orangewidget.utils.filedialogs import RecentPath
from Orange.canvas.__main__ import OMain

PROJECT_ROOT = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"
MC_CSV = PROJECT_ROOT / "04_ANALYSIS" / "MODEL_COMPARISON" / "model_comparison_results.csv"
CE_CSV = PROJECT_ROOT / "04_ANALYSIS" / "CONTROLLED_EXPERIMENT" / "random_forest_experiment.csv"
OWS_MAIN = PROJECT_ROOT / "03_ORANGE_WORKFLOW" / "Airfoil_DSAI_Complete_Workflow.ows"
FINAL_DIR = PROJECT_ROOT / "09_FINAL_SUBMISSION"
FINAL_DS_DIR = FINAL_DIR / "Dataset"
OWS_FINAL = FINAL_DIR / "Airfoil_DSAI_Complete_Workflow.ows"
EV_WF = PROJECT_ROOT / "05_EVIDENCE" / "ORANGE_WORKFLOW"
EV_MODELS = PROJECT_ROOT / "05_EVIDENCE" / "MODELS"


def make_charts():
    # 1. Model Comparison Chart
    with MC_CSV.open("r", encoding="utf-8") as f:
        mc_rows = list(csv.DictReader(f))
    models = [r["Model"].replace(" (OLS)", "\n(OLS)").replace(" (100 Trees)", "\n(100 Trees)").replace(" (RBF, C=100, g=0.5)", "\n(RBF, C=100, g=0.5)") for r in mc_rows]
    rmses = [float(r["RMSE"]) for r in mc_rows]
    maes = [float(r["MAE"]) for r in mc_rows]
    r2s = [float(r["R2"]) for r in mc_rows]

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=220)
    x = range(len(models))
    w = 0.35
    b1 = axes[0].bar([i - w / 2 for i in x], rmses, width=w, label="RMSE (dB)", color="#1f4e78")
    b2 = axes[0].bar([i + w / 2 for i in x], maes, width=w, label="MAE (dB)", color="#4f81bd")
    axes[0].set_xticks(list(x))
    axes[0].set_xticklabels(models, fontsize=9)
    axes[0].set_ylabel("Prediction Error (dB)")
    axes[0].set_title("10-Fold CV Error Comparison (Lower is Better)")
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)
    axes[0].legend()
    axes[0].set_ylim(0, max(rmses) * 1.18)
    for bar in list(b1) + list(b2):
        h = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2, h + 0.08, f"{h:.3f}", ha="center", va="bottom", fontsize=8)

    b3 = axes[1].bar(list(x), r2s, width=0.45, color=["#8c96a0", "#1f7a4c", "#2b6cb0"])
    axes[1].set_xticks(list(x))
    axes[1].set_xticklabels(models, fontsize=9)
    axes[1].set_ylabel("Coefficient of Determination (R²)")
    axes[1].set_title("10-Fold CV Explanatory Power (Higher is Better)")
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)
    axes[1].set_ylim(0, 1.08)
    for bar in b3:
        h = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width() / 2, h + 0.015, f"{h:.3f}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

    fig.suptitle("Model Comparison Summary from Orange Test & Score (n = 1,503, 10-Fold CV)", fontsize=11, fontweight="bold")
    fig.tight_layout()
    mc_chart = MC_CSV.parent / "model_comparison_chart.png"
    fig.savefig(mc_chart, dpi=220)
    shutil.copy2(mc_chart, EV_MODELS / "model_comparison_chart.png")
    plt.close(fig)
    print("Saved:", mc_chart)

    # 2. Controlled Experiment Comparison Chart
    with CE_CSV.open("r", encoding="utf-8") as f:
        ce_rows = list(csv.DictReader(f))
    trees = [int(r["Number_of_Trees"]) for r in ce_rows]
    ce_rmse = [float(r["RMSE"]) for r in ce_rows]
    ce_mae = [float(r["MAE"]) for r in ce_rows]
    ce_r2 = [float(r["R2"]) for r in ce_rows]
    ce_time = [float(r["Train_Time_s"]) for r in ce_rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=220)
    ax1.plot(trees, ce_rmse, marker="o", linewidth=2.2, markersize=8, color="#1f4e78", label="RMSE (dB)")
    ax1.plot(trees, ce_mae, marker="s", linewidth=2.2, markersize=8, color="#d97706", label="MAE (dB)")
    for t, r, m in zip(trees, ce_rmse, ce_mae):
        ax1.annotate(f"{r:.3f}", (t, r), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, color="#1f4e78")
        ax1.annotate(f"{m:.3f}", (t, m), textcoords="offset points", xytext=(0, -14), ha="center", fontsize=8.5, color="#b45309")
    ax1.set_xticks(trees)
    ax1.set_xlabel("Number of Trees (n_estimators)")
    ax1.set_ylabel("Error (dB)")
    ax1.set_title("Controlled Experiment: Error vs. Tree Count")
    ax1.set_ylim(1.2, 2.15)
    ax1.grid(True, linestyle="--", alpha=0.4)
    ax1.legend()

    bars = ax2.bar([str(t) for t in trees], ce_time, width=0.45, color="#2b6cb0")
    ax2.set_xlabel("Number of Trees (n_estimators)")
    ax2.set_ylabel("10-Fold CV Total Training Time (s)")
    ax2.set_title("Computational Cost vs. Tree Count")
    ax2.set_ylim(0, max(ce_time) * 1.2)
    ax2.grid(axis="y", linestyle="--", alpha=0.4)
    for bar, r2v in zip(bars, ce_r2):
        h = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.25, f"{h:.2f} s\n(R²={r2v:.3f})", ha="center", va="bottom", fontsize=8)

    fig.suptitle("Controlled Experiment: Effect of Random Forest Tree Count (50 vs 100 vs 200)", fontsize=11, fontweight="bold")
    fig.tight_layout()
    ce_chart = CE_CSV.parent / "rf_tree_count_comparison_chart.png"
    fig.savefig(ce_chart, dpi=220)
    shutil.copy2(ce_chart, EV_MODELS / "rf_tree_count_comparison_chart.png")
    plt.close(fig)
    print("Saved:", ce_chart)


class ReopenAndPackageRunner(OMain):
    def run_verify(self):
        app = self.application
        mw = self.window
        try:
            self._inner()
        except Exception:
            traceback.print_exc()
            sys.stdout.flush()
            sys.stderr.flush()
            os._exit(1)
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0)

    def _inner(self):
        app = self.application
        mw = self.window
        mw.resize(1680, 960)
        mw.show()

        t0 = time.monotonic()
        while time.monotonic() - t0 < 0.6:
            app.processEvents()
            time.sleep(0.02)

        mw.open_scheme_file(str(OWS_MAIN))
        doc = mw.current_document()
        scheme = doc.scheme()

        # Wait for all Test & Score widgets in reopened scheme to finish
        for node in scheme.nodes:
            w = scheme.widget_for_node(node)
            if w.__class__.__name__ == "OWTestAndScore":
                t_start = time.monotonic()
                while time.monotonic() - t_start < 60.0:
                    app.processEvents()
                    st = getattr(w, "_OWTestAndScore__state", None)
                    if st is not None and st.value == "Done" and all(s.results is not None for s in w.learners.values()):
                        break
                    time.sleep(0.05)

        t0 = time.monotonic()
        while time.monotonic() - t0 < 0.8:
            app.processEvents()
            time.sleep(0.02)

        # Tidy node & annotation positions so everything fits cleanly with zero overlap
        pos_map = {
            "File (Original NASA Data)": (80, 320),
            "Select Columns (Target=SSPL)": (245, 320),
            "Data Table (Original)": (450, 95),
            "Data Info (Original)": (450, 175),
            "Distributions (EDA)": (450, 255),
            "Box Plot (Original)": (630, 95),
            "Scatter: Freq vs SSPL": (630, 175),
            "Scatter: Attack Angle vs SSPL": (810, 115),
            "Scatter: Velocity vs SSPL": (810, 215),
            "Preprocess (Standardize X)": (450, 390),
            "Linear Regression (OLS)": (450, 475),
            "Random Forest (100 Trees)": (450, 560),
            "SVM (RBF, C=100, g=0.5)": (630, 565),
            "Data Table (LR Coefs)": (630, 370),
            "Test & Score (10-Fold CV)": (810, 460),
            "RF-1 (50 Trees)": (450, 690),
            "RF-2 (100 Trees)": (450, 770),
            "RF-3 (200 Trees)": (450, 850),
            "Test & Score (RF Experiment)": (810, 770),
            "Data Table (CV Predictions)": (1040, 385),
            "Scatter: Actual vs CV Pred": (1040, 480),
            "Formula (Residual = Y - Yhat)": (1040, 580),
            "Predictions (Full-Fit Check)": (1040, 710),
            "Data Table (Residuals)": (1245, 480),
            "Scatter: Residuals vs Actual": (1245, 580),
            "Distributions (Residuals)": (1245, 680),
        }
        for node in scheme.nodes:
            if node.title in pos_map:
                node.position = pos_map[node.title]

        annot_rects = {
            "NASA Airfoil Self-Noise (UCI ID 291) — Complete Orange ML Workflow": (40, 15, 640, 30),
            "Data Input & Target Variable Setup": (40, 240, 300, 26),
            "Branch A: Exploratory Data Analysis (EDA)": (430, 42, 420, 26),
            "Branch B: Model Comparison (10-Fold CV + Fold-Safe Scaling)": (430, 330, 520, 26),
            "Branch C: Controlled Experiment (RF Trees: 50 / 100 / 200)": (430, 635, 520, 26),
            "Branch D: Out-of-Fold CV Predictions & Residual Analysis": (1010, 330, 520, 26),
        }
        for ann in scheme.annotations:
            if ann.text in annot_rects:
                ann.rect = annot_rects[ann.text]

        # Check all widgets have 0 active errors
        err_count = 0
        for node in scheme.nodes:
            w = scheme.widget_for_node(node)
            errs = [m.text for m in w.Error.active] if hasattr(w, "Error") else []
            if errs:
                err_count += len(errs)
                print(f"ERROR in {node.title}: {errs}")
        print(f"Reopened {OWS_MAIN.name}: {len(scheme.nodes)} nodes, {len(scheme.links)} links, {err_count} errors")

        # Save tidied main workflow
        mw.save_scheme_to(scheme, str(OWS_MAIN))

        # Fit entire workflow cleanly inside canvas view for crisp full-workflow screenshot
        gv = doc.findChild(QGraphicsView)
        if gv is not None:
            rect = doc.scene().itemsBoundingRect().adjusted(-40, -40, 40, 40)
            gv.fitInView(rect, Qt.KeepAspectRatio)
        t0 = time.monotonic()
        while time.monotonic() - t0 < 0.4:
            app.processEvents()
            time.sleep(0.02)
        mw.grab().save(str(EV_WF / "orange_complete_workflow_canvas.png"), "PNG")
        print("Saved full-view canvas screenshot:", EV_WF / "orange_complete_workflow_canvas.png")

        # Prepare portable submission Dataset copy and save portable .ows using basedir-relative Dataset/airfoil_original.csv
        FINAL_DS_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PROJECT_ROOT / "02_DATA" / "ORIGINAL" / "airfoil_self_noise.dat", FINAL_DS_DIR / "airfoil_self_noise.dat")
        shutil.copy2(PROJECT_ROOT / "02_DATA" / "CONVERTED" / "airfoil_original.csv", FINAL_DS_DIR / "airfoil_original.csv")
        shutil.copy2(PROJECT_ROOT / "02_DATA" / "MODIFIED_CORRUPTED" / "airfoil_modified_corrupted.csv", FINAL_DS_DIR / "airfoil_modified_corrupted.csv")
        shutil.copy2(PROJECT_ROOT / "02_DATA" / "CLEANED" / "airfoil_cleaned.csv", FINAL_DS_DIR / "airfoil_cleaned.csv")

        file_node = next(n for n in scheme.nodes if n.title.startswith("File"))
        w_file = scheme.widget_for_node(file_node)
        scheme.set_runtime_env("basedir", str(FINAL_DIR))
        portable_csv = str(FINAL_DS_DIR / "airfoil_original.csv")
        rp = RecentPath(portable_csv, "basedir", "Dataset/airfoil_original.csv", file_format="Orange.data.io.CSVReader")
        w_file.recent_paths = [rp]
        w_file.active_path = rp
        w_file.source = w_file.LOCAL_FILE
        w_file.load_data()
        t0 = time.monotonic()
        while time.monotonic() - t0 < 0.6:
            app.processEvents()
            time.sleep(0.02)

        mw.save_scheme_to(scheme, str(OWS_FINAL))
        print("Saved portable submission workflow:", OWS_FINAL)

    def run(self, argv):
        self.parse_arguments(argv)
        self.activate_default_config()
        with ExitStack() as stack:
            self.stack = stack
            self.setup_application()
            stack.callback(self.tear_down_application)
            self.setup_sys_redirections()
            stack.callback(self.tear_down_sys_redirections)
            self.setup_logging()
            stack.callback(self.tear_down_logging)
            registry = self.run_discovery()
            set_global_registry(registry)
            self.setup_main_window()
            QTimer.singleShot(250, self.run_verify)
            return self.application.exec()


if __name__ == "__main__":
    make_charts()
    sys.exit(ReopenAndPackageRunner().run(["orange-canvas", "--no-splash", "--no-welcome"]))
