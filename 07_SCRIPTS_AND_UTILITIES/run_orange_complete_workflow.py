#!/usr/bin/env python3
"""
Phases 7, 8, 9, 10: Build, execute, screenshot, and save the COMPLETE
Orange Data Mining 3.41.0 workflow:
  - Branch A: EDA (File, Select Columns, Data Table, Data Info, Distributions, Scatter Plots, Box Plot)
  - Branch B: Model Comparison (Preprocess Normalize -> Test & Score 10-fold CV; LR, RF-100, SVM-RBF)
  - Branch C: Controlled Experiment (RF-1: 50, RF-2: 100, RF-3: 200 trees -> Test & Score 10-fold CV)
  - Branch D: Predictions & Residual Analysis (CV Predictions -> Scatter Plot, Formula Residual, Data Table, Distributions; Holdout/Full-fit Predictions check)

Saves:
  - 03_ORANGE_WORKFLOW/Airfoil_DSAI_Complete_Workflow.ows
  - 04_ANALYSIS/MODEL_COMPARISON/model_comparison_results.csv (+ lr_coefficients.csv, timing/details)
  - 04_ANALYSIS/CONTROLLED_EXPERIMENT/random_forest_experiment.csv (+ comparison chart)
  - 04_ANALYSIS/VALIDATION/cv_predictions_and_residuals.csv (+ residual summary)
  - Genuine Orange screenshots in 05_EVIDENCE/ORANGE_WORKFLOW/, MODELS/, VISUALIZATIONS/
"""

import csv
import os
import sys
import time
import traceback
from contextlib import ExitStack
from pathlib import Path

import numpy as np
from AnyQt.QtCore import QTimer, Qt
from AnyQt.QtWidgets import QApplication
from orangecanvas.registry import global_registry, set_global_registry
from orangecanvas.scheme import SchemeNode, SchemeLink, SchemeTextAnnotation
from orangewidget.utils.filedialogs import RecentPath
from Orange.canvas.__main__ import OMain
from Orange.widgets.data.owfeatureconstructor import ContinuousDescriptor, sanitized_name

PROJECT_ROOT = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"
CSV_ORIG = PROJECT_ROOT / "02_DATA" / "CONVERTED" / "airfoil_original.csv"
OWS_MAIN = PROJECT_ROOT / "03_ORANGE_WORKFLOW" / "Airfoil_DSAI_Complete_Workflow.ows"

ANALYSIS_MC = PROJECT_ROOT / "04_ANALYSIS" / "MODEL_COMPARISON"
ANALYSIS_CE = PROJECT_ROOT / "04_ANALYSIS" / "CONTROLLED_EXPERIMENT"
ANALYSIS_VAL = PROJECT_ROOT / "04_ANALYSIS" / "VALIDATION"

EV_WF = PROJECT_ROOT / "05_EVIDENCE" / "ORANGE_WORKFLOW"
EV_MODELS = PROJECT_ROOT / "05_EVIDENCE" / "MODELS"
EV_VIS = PROJECT_ROOT / "05_EVIDENCE" / "VISUALIZATIONS"


def pump(app, ms=250):
    deadline = time.monotonic() + ms / 1000.0
    while time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.015)


def wait_test_and_score(app, w_ts, timeout_s=90.0):
    t0 = time.monotonic()
    while time.monotonic() - t0 < timeout_s:
        app.processEvents()
        state = getattr(w_ts, "_OWTestAndScore__state", None)
        state_val = state.value if state is not None else ""
        all_done = bool(w_ts.learners) and all(
            slot.results is not None for slot in w_ts.learners.values()
        )
        if state_val == "Done" and all_done:
            pump(app, 300)
            return True
        time.sleep(0.05)
    raise TimeoutError("Timed out waiting for OWTestAndScore")


def grab_widget(w, out_path: Path, width=1080, height=720, app=None):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w.resize(width, height)
    w.show()
    w.raise_()
    w.activateWindow()
    if app is not None:
        pump(app, 450)
    pm = w.grab()
    pm.save(str(out_path), "PNG")
    w.hide()
    print(f"Captured: {out_path} ({pm.width()}x{pm.height()})")


def set_scatter_annotations(w, title_text, x_label, y_label):
    if hasattr(w, "graph") and hasattr(w.graph, "plot_widget"):
        pi = w.graph.plot_widget.plotItem
        pi.setTitle(title_text)
        pi.getAxis("bottom").setLabel(x_label)
        pi.getAxis("left").setLabel(y_label)


def set_dist_annotations(w, title_text, x_label, y_label):
    if hasattr(w, "plotview") and hasattr(w.plotview, "parameter_setter"):
        ps = w.plotview.parameter_setter
        w.set_visual_settings((ps.ANNOT_BOX, ps.TITLE_LABEL, ps.TITLE_LABEL), title_text)
        w.set_visual_settings((ps.ANNOT_BOX, ps.X_AXIS_LABEL, ps.TITLE_LABEL), x_label)
        w.set_visual_settings((ps.ANNOT_BOX, ps.Y_AXIS_LABEL, ps.TITLE_LABEL), y_label)


def find_desc(reg, qname):
    for w in reg.widgets():
        if w.qualified_name == qname:
            return w
    raise KeyError(qname)


def read_score_table(w_ts):
    model = w_ts.score_table.model
    headers = [model.headerData(c, Qt.Horizontal, Qt.DisplayRole) for c in range(model.columnCount())]
    rows = []
    for r in range(model.rowCount()):
        row_dict = {}
        for c, h in enumerate(headers):
            item = model.item(r, c)
            row_dict[h] = item.data(Qt.DisplayRole) if item is not None else ""
        rows.append(row_dict)
    return headers, rows


class CompleteWorkflowRunner(OMain):
    def run_all(self):
        app = self.application
        mw = self.window
        try:
            self._run_inner()
        except Exception:
            traceback.print_exc()
            sys.stdout.flush()
            sys.stderr.flush()
            os._exit(1)
        mw.setWindowModified(False)
        QApplication.closeAllWindows()
        app.processEvents()
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0)

    def _run_inner(self):
        app = self.application
        mw = self.window
        mw.resize(1680, 960)
        mw.show()
        pump(app, 500)

        doc = mw.current_document()
        scheme = doc.scheme()
        scheme.set_title("NASA Airfoil Self-Noise — Complete DSAI Regression Workflow")
        reg = global_registry()

        # Section labels
        for rect, text, sz in [
            ((40, 20, 620, 34), "NASA Airfoil Self-Noise (UCI ID 291) — Complete Orange ML Workflow", 13),
            ((40, 65, 360, 28), "Data Input & Target Variable Setup", 11),
            ((430, 55, 420, 28), "Branch A: Exploratory Data Analysis (EDA)", 11),
            ((430, 390, 520, 28), "Branch B: Model Comparison (10-Fold CV + Fold-Safe Scaling)", 11),
            ((430, 690, 520, 28), "Branch C: Controlled Experiment (RF Trees: 50 / 100 / 200)", 11),
            ((980, 390, 540, 28), "Branch D: Out-of-Fold CV Predictions & Residual Analysis", 11),
        ]:
            doc.addAnnotation(SchemeTextAnnotation(
                rect, text, content_type="text/plain",
                font={"family": "Segoe UI", "size": sz, "bold": True},
            ))

        # Registry descriptors
        d_file = find_desc(reg, "Orange.widgets.data.owfile.OWFile")
        d_sel = find_desc(reg, "Orange.widgets.data.owselectcolumns.OWSelectAttributes")
        d_table = find_desc(reg, "Orange.widgets.data.owtable.OWTable")
        d_info = find_desc(reg, "Orange.widgets.data.owdatainfo.OWDataInfo")
        d_dist = find_desc(reg, "Orange.widgets.visualize.owdistributions.OWDistributions")
        d_scat = find_desc(reg, "Orange.widgets.visualize.owscatterplot.OWScatterPlot")
        d_box = find_desc(reg, "Orange.widgets.visualize.owboxplot.OWBoxPlot")
        d_prep = find_desc(reg, "Orange.widgets.data.owpreprocess.OWPreprocess")
        d_lr = find_desc(reg, "Orange.widgets.model.owlinearregression.OWLinearRegression")
        d_rf = find_desc(reg, "Orange.widgets.model.owrandomforest.OWRandomForest")
        d_svm = find_desc(reg, "Orange.widgets.model.owsvm.OWSVM")
        d_ts = find_desc(reg, "Orange.widgets.evaluate.owtestandscore.OWTestAndScore")
        d_pred = find_desc(reg, "Orange.widgets.evaluate.owpredictions.OWPredictions")
        d_form = find_desc(reg, "Orange.widgets.data.owfeatureconstructor.OWFeatureConstructor")

        # Input Nodes
        n_file = SchemeNode(d_file, title="File (Original NASA Data)", position=(90, 290))
        n_sel = SchemeNode(d_sel, title="Select Columns (Target=SSPL)", position=(260, 290))

        # Branch A: EDA
        n_dt_orig = SchemeNode(d_table, title="Data Table (Original)", position=(470, 120))
        n_info = SchemeNode(d_info, title="Data Info (Original)", position=(470, 210))
        n_dist = SchemeNode(d_dist, title="Distributions (EDA)", position=(470, 300))
        n_box = SchemeNode(d_box, title="Box Plot (Original)", position=(650, 120))
        n_sc1 = SchemeNode(d_scat, title="Scatter: Freq vs SSPL", position=(650, 210))
        n_sc2 = SchemeNode(d_scat, title="Scatter: Attack Angle vs SSPL", position=(820, 140))
        n_sc3 = SchemeNode(d_scat, title="Scatter: Velocity vs SSPL", position=(820, 260))

        # Branch B: Main Models + 10-Fold CV
        n_prep = SchemeNode(d_prep, title="Preprocess (Standardize X)", position=(470, 440))
        n_lr = SchemeNode(d_lr, title="Linear Regression (OLS)", position=(470, 525))
        n_rf = SchemeNode(d_rf, title="Random Forest (100 Trees)", position=(470, 600))
        n_svm = SchemeNode(d_svm, title="SVM (RBF, C=100, g=0.5)", position=(650, 610))
        n_ts_main = SchemeNode(d_ts, title="Test & Score (10-Fold CV)", position=(800, 490))
        n_dt_coef = SchemeNode(d_table, title="Data Table (LR Coefs)", position=(650, 425))

        # Branch C: Controlled Experiment
        n_rf1 = SchemeNode(d_rf, title="RF-1 (50 Trees)", position=(470, 745))
        n_rf2 = SchemeNode(d_rf, title="RF-2 (100 Trees)", position=(470, 825))
        n_rf3 = SchemeNode(d_rf, title="RF-3 (200 Trees)", position=(470, 905))
        n_ts_ctrl = SchemeNode(d_ts, title="Test & Score (RF Experiment)", position=(800, 825))

        # Branch D: Predictions & Residual Analysis
        n_dt_cvpred = SchemeNode(d_table, title="Data Table (CV Predictions)", position=(1040, 440))
        n_sc_actpred = SchemeNode(d_scat, title="Scatter: Actual vs CV Pred", position=(1040, 540))
        n_formula = SchemeNode(d_form, title="Formula (Residual = Y - Yhat)", position=(1040, 640))
        n_dt_res = SchemeNode(d_table, title="Data Table (Residuals)", position=(1260, 560))
        n_sc_res = SchemeNode(d_scat, title="Scatter: Residuals vs Actual", position=(1260, 650))
        n_dist_res = SchemeNode(d_dist, title="Distributions (Residuals)", position=(1260, 740))
        n_preds_widget = SchemeNode(d_pred, title="Predictions (Full-Fit Check)", position=(1040, 770))

        all_nodes = [
            n_file, n_sel,
            n_dt_orig, n_info, n_dist, n_box, n_sc1, n_sc2, n_sc3,
            n_prep, n_lr, n_rf, n_svm, n_ts_main, n_dt_coef,
            n_rf1, n_rf2, n_rf3, n_ts_ctrl,
            n_dt_cvpred, n_sc_actpred, n_formula, n_dt_res, n_sc_res, n_dist_res, n_preds_widget,
        ]
        for n in all_nodes:
            doc.addNode(n)

        # Links: Data -> Select Columns -> EDA (connect EDA first)
        doc.addLink(SchemeLink(n_file, "Data", n_sel, "Data"))
        for t in [n_dt_orig, n_info, n_dist, n_box, n_sc1, n_sc2, n_sc3]:
            doc.addLink(SchemeLink(n_sel, "Data", t, "Data"))

        pump(app, 400)

        # Configure File
        w_file = scheme.widget_for_node(n_file)
        w_file.add_path(str(CSV_ORIG))
        w_file.source = w_file.LOCAL_FILE
        w_file.load_data()
        pump(app, 400)

        # Configure Select Columns
        w_sel = scheme.widget_for_node(n_sel)
        dom = w_file.data.domain
        w_sel.used_attrs[:] = [v for v in dom.attributes + dom.class_vars if v.name != "scaled-sound-pressure"]
        w_sel.class_attrs[:] = [dom["scaled-sound-pressure"]]
        w_sel.meta_attrs[:] = []
        w_sel.available_attrs[:] = []
        w_sel.update_domain_role_hints()
        w_sel.commit.now()
        w_sel.update_var_counts()

        w_sc1 = scheme.widget_for_node(n_sc1)
        w_sc2 = scheme.widget_for_node(n_sc2)
        w_sc3 = scheme.widget_for_node(n_sc3)
        w_dist = scheme.widget_for_node(n_dist)
        w_box = scheme.widget_for_node(n_box)

        # Wait until ALL EDA widgets receive Select Columns output
        t0 = time.monotonic()
        while (w_sc1.data is None or w_sc2.data is None or w_sc3.data is None
               or not len(w_sc1.xy_model) or not len(w_sc2.xy_model) or not len(w_sc3.xy_model)
               or w_dist.data is None or w_box.dataset is None):
            app.processEvents()
            if time.monotonic() - t0 > 15.0:
                raise TimeoutError("EDA widgets did not receive Select Columns output")
            time.sleep(0.02)
        pump(app, 250)
        od = w_sel.output_data.domain

        # Configure EDA Scatter Plots / Distributions / Box Plot cleanly inside the .ows
        w_sc1.attr_x, w_sc1.attr_y, w_sc1.attr_color = od["frequency"], od["scaled-sound-pressure"], od["attack-angle"]
        w_sc1.graph.show_grid = True
        w_sc1.attr_changed(); w_sc1.graph.update_colors(); w_sc1.graph.update_grid_visibility()

        w_sc2.attr_x, w_sc2.attr_y, w_sc2.attr_color = od["attack-angle"], od["scaled-sound-pressure"], od["free-stream-velocity"]
        w_sc2.graph.show_grid = True
        w_sc2.attr_changed(); w_sc2.graph.update_colors(); w_sc2.graph.update_grid_visibility()

        w_sc3.attr_x, w_sc3.attr_y, w_sc3.attr_color = od["free-stream-velocity"], od["scaled-sound-pressure"], od["frequency"]
        w_sc3.graph.show_grid = True
        w_sc3.attr_changed(); w_sc3.graph.update_colors(); w_sc3.graph.update_grid_visibility()

        w_dist.var = od["frequency"]
        w_dist._on_var_changed()
        w_dist.number_of_bins = min(range(len(w_dist.binnings)), key=lambda i: abs(len(w_dist.binnings[i].thresholds) - 10))
        w_dist._set_bin_width_slider_label(); w_dist.replot()

        w_box.attribute = od["scaled-sound-pressure"]
        w_box.group_var = None
        w_box._set_list_view_selections(); w_box.compute_box_data(); w_box.update_graph()

        # Configure Preprocess, Learners, and Test & Score BEFORE linking them (avoids running defaults first!)
        w_prep = scheme.widget_for_node(n_prep)
        prep_cfg = {"preprocessors": [("orange.preprocess.scale", {"method": 2})]}
        w_prep.storedsettings = prep_cfg
        w_prep.set_model(w_prep.load(prep_cfg))
        w_prep.apply()
        pump(app, 250)
        built_pp = w_prep.buildpreproc()
        print("Built Preprocessor:", built_pp)

        w_lr = scheme.widget_for_node(n_lr)
        w_lr.fit_intercept = True
        w_lr.reg_type = w_lr.OLS
        w_lr.apply()

        w_rf = scheme.widget_for_node(n_rf)
        w_rf.n_estimators = 100
        w_rf.use_random_state = True
        w_rf.use_max_features = False
        w_rf.use_max_depth = False
        w_rf.use_min_samples_split = True
        w_rf.min_samples_split = 5
        w_rf.settings_changed()

        w_svm = scheme.widget_for_node(n_svm)
        w_svm.svm_type = w_svm.SVM
        w_svm.kernel_type = w_svm.RBF
        w_svm.C = 100.0
        w_svm.epsilon = 0.1
        w_svm.gamma = 0.5
        w_svm.tol = 0.001
        w_svm.limit_iter = False
        w_svm._update_type()
        w_svm._on_kernel_changed()

        for n_node, trees in [(n_rf1, 50), (n_rf2, 100), (n_rf3, 200)]:
            wrf = scheme.widget_for_node(n_node)
            wrf.n_estimators = trees
            wrf.use_random_state = True
            wrf.use_max_features = False
            wrf.use_max_depth = False
            wrf.use_min_samples_split = True
            wrf.min_samples_split = 5
            wrf.settings_changed()

        w_ts_main = scheme.widget_for_node(n_ts_main)
        w_ts_main.resampling = w_ts_main.KFold
        w_ts_main.n_folds = 3  # 10 folds
        w_ts_main.cv_stratified = False

        w_ts_ctrl = scheme.widget_for_node(n_ts_ctrl)
        w_ts_ctrl.resampling = w_ts_ctrl.KFold
        w_ts_ctrl.n_folds = 3  # 10 folds
        w_ts_ctrl.cv_stratified = False

        # Now connect Branch B, C, and D links!
        doc.addLink(SchemeLink(n_sel, "Data", n_prep, "Data"))
        doc.addLink(SchemeLink(n_sel, "Data", n_ts_main, "Data"))
        doc.addLink(SchemeLink(n_prep, "Preprocessor", n_ts_main, "Preprocessor"))
        doc.addLink(SchemeLink(n_lr, "Learner", n_ts_main, "Learner"))
        doc.addLink(SchemeLink(n_rf, "Learner", n_ts_main, "Learner"))
        doc.addLink(SchemeLink(n_svm, "Learner", n_ts_main, "Learner"))

        doc.addLink(SchemeLink(n_sel, "Data", n_lr, "Data"))
        doc.addLink(SchemeLink(n_sel, "Data", n_rf, "Data"))
        doc.addLink(SchemeLink(n_sel, "Data", n_svm, "Data"))
        doc.addLink(SchemeLink(n_lr, "Coefficients", n_dt_coef, "Data"))

        doc.addLink(SchemeLink(n_sel, "Data", n_ts_ctrl, "Data"))
        doc.addLink(SchemeLink(n_prep, "Preprocessor", n_ts_ctrl, "Preprocessor"))
        doc.addLink(SchemeLink(n_rf1, "Learner", n_ts_ctrl, "Learner"))
        doc.addLink(SchemeLink(n_rf2, "Learner", n_ts_ctrl, "Learner"))
        doc.addLink(SchemeLink(n_rf3, "Learner", n_ts_ctrl, "Learner"))

        doc.addLink(SchemeLink(n_ts_main, "Predictions", n_dt_cvpred, "Data"))
        doc.addLink(SchemeLink(n_ts_main, "Predictions", n_sc_actpred, "Data"))
        doc.addLink(SchemeLink(n_ts_main, "Predictions", n_formula, "Data"))
        doc.addLink(SchemeLink(n_formula, "Data", n_dt_res, "Data"))
        doc.addLink(SchemeLink(n_formula, "Data", n_sc_res, "Data"))
        doc.addLink(SchemeLink(n_formula, "Data", n_dist_res, "Data"))

        doc.addLink(SchemeLink(n_sel, "Data", n_preds_widget, "Data"))
        doc.addLink(SchemeLink(n_lr, "Model", n_preds_widget, "Predictors"))
        doc.addLink(SchemeLink(n_rf, "Model", n_preds_widget, "Predictors"))
        doc.addLink(SchemeLink(n_svm, "Model", n_preds_widget, "Predictors"))

        pump(app, 400)
        wait_test_and_score(app, w_ts_main, timeout_s=90.0)
        wait_test_and_score(app, w_ts_ctrl, timeout_s=90.0)
        pump(app, 600)

        # Read and verify Test & Score Main results
        main_headers, main_rows = read_score_table(w_ts_main)
        print("Test & Score Main Headers:", main_headers)
        for row in main_rows:
            print("  MAIN ROW:", row)

        # Determine best model dynamically (lowest RMSE)
        best_row = min(main_rows, key=lambda r: float(r["RMSE"]))
        best_model_name = best_row["Model"]
        print("Best model (by RMSE):", best_model_name)

        # Save model comparison CSV
        ANALYSIS_MC.mkdir(parents=True, exist_ok=True)
        configs = {
            "Linear Regression": "OLS (No regularization, Fit intercept=Yes, Fold-safe Standardize X via Preprocess)",
            "Random Forest": "100 trees, Replicable training=Yes (random_state=0), min_samples_split=5, max_depth=unlimited, Fold-safe Standardize X",
            "SVM": "epsilon-SVR, RBF kernel, C=100.0, epsilon=0.10, gamma=0.50, tol=0.001, Iteration limit=unlimited, Fold-safe Standardize X",
        }
        with (ANALYSIS_MC / "model_comparison_results.csv").open("w", newline="", encoding="utf-8") as f:
            fieldnames = list(main_headers) + ["Train_Time_s", "Test_Time_s", "Configuration"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row, slot in zip(main_rows, w_ts_main.learners.values()):
                res_v = slot.results.value
                out_r = dict(row)
                out_r["Train_Time_s"] = f"{float(np.asarray(res_v.train_time).item()):.4f}"
                out_r["Test_Time_s"] = f"{float(np.asarray(res_v.test_time).item()):.4f}"
                # Match config by prefix
                cfg = next((v for k, v in configs.items() if row["Model"].startswith(k)), "")
                out_r["Configuration"] = cfg
                writer.writerow(out_r)

        # Save Linear Regression coefficients from Orange widget
        w_dt_coef = scheme.widget_for_node(n_dt_coef)
        if w_dt_coef.input is not None and w_dt_coef.input.table is not None:
            with (ANALYSIS_MC / "linear_regression_coefficients.csv").open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["term", "coefficient"])
                for inst in w_dt_coef.input.table:
                    w.writerow([str(inst["name"]), f"{float(inst['coef']):.8f}"])

        # Read Controlled Experiment results
        ctrl_headers, ctrl_rows = read_score_table(w_ts_ctrl)
        print("Test & Score Controlled Experiment Headers:", ctrl_headers)
        for row in ctrl_rows:
            print("  CTRL ROW:", row)

        ANALYSIS_CE.mkdir(parents=True, exist_ok=True)
        tree_counts = [50, 100, 200]
        exp_labels = ["RF-1", "RF-2", "RF-3"]
        with (ANALYSIS_CE / "random_forest_experiment.csv").open("w", newline="", encoding="utf-8") as f:
            fieldnames = ["Experiment", "Number_of_Trees"] + list(ctrl_headers) + ["Train_Time_s", "Test_Time_s"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for exp_id, n_trees, row, slot in zip(exp_labels, tree_counts, ctrl_rows, w_ts_ctrl.learners.values()):
                res_v = slot.results.value
                out_r = {"Experiment": exp_id, "Number_of_Trees": n_trees}
                out_r.update(row)
                out_r["Train_Time_s"] = f"{float(np.asarray(res_v.train_time).item()):.4f}"
                out_r["Test_Time_s"] = f"{float(np.asarray(res_v.test_time).item()):.4f}"
                writer.writerow(out_r)

        # Configure Branch D: Actual vs CV Predicted & Residual Formula
        w_dt_cvpred = scheme.widget_for_node(n_dt_cvpred)
        w_sc_actpred = scheme.widget_for_node(n_sc_actpred)
        t0 = time.monotonic()
        while (w_dt_cvpred.input is None or w_dt_cvpred.input.table is None
               or w_sc_actpred.data is None or not len(w_sc_actpred.xy_model)):
            app.processEvents()
            if time.monotonic() - t0 > 15.0:
                raise TimeoutError("CV Predictions did not arrive")
            time.sleep(0.02)
        pump(app, 200)
        cv_pred_table = w_dt_cvpred.input.table
        pred_dom = cv_pred_table.domain
        print("CV Predictions domain variables:", [v.name for v in pred_dom.variables + pred_dom.metas])

        # Find exact column name for best model predictions in CV predictions table
        best_pred_col = next(
            v.name for v in (pred_dom.variables + pred_dom.metas)
            if v.name == best_model_name or v.name.startswith(best_model_name)
        )
        print("Best model CV prediction column:", best_pred_col)

        w_sc_actpred.attr_x = pred_dom["scaled-sound-pressure"]
        w_sc_actpred.attr_y = pred_dom[best_pred_col]
        w_sc_actpred.attr_color = pred_dom["frequency"]
        w_sc_actpred.graph.show_grid = True
        w_sc_actpred.graph.show_reg_line = True
        w_sc_actpred.graph.alpha_value = 180
        w_sc_actpred.graph.point_width = 7
        w_sc_actpred.attr_changed()
        w_sc_actpred.graph.update_colors()
        w_sc_actpred.graph.update_grid_visibility()
        set_scatter_annotations(
            w_sc_actpred,
            f"Actual vs 10-Fold CV Predicted SSPL ({best_pred_col}, n = 1,503)",
            "Actual Scaled Sound Pressure Level (dB)",
            f"CV Predicted Scaled Sound Pressure Level — {best_pred_col} (dB)",
        )

        # Configure Formula widget for Residual = Actual - Predicted
        w_formula = scheme.widget_for_node(n_formula)
        expr = f"{sanitized_name('scaled-sound-pressure')} - {sanitized_name(best_pred_col)}"
        w_formula.setDescriptors([ContinuousDescriptor("Residual", expr, 4, False)])
        w_formula.apply()
        w_dt_res = scheme.widget_for_node(n_dt_res)
        w_sc_res = scheme.widget_for_node(n_sc_res)
        w_dist_res = scheme.widget_for_node(n_dist_res)
        t0 = time.monotonic()
        while (w_dt_res.input is None or w_dt_res.input.table is None
               or "Residual" not in w_dt_res.input.table.domain
               or w_sc_res.data is None or "Residual" not in w_sc_res.data.domain
               or not len(w_sc_res.xy_model)
               or w_dist_res.data is None or "Residual" not in w_dist_res.data.domain):
            app.processEvents()
            if time.monotonic() - t0 > 15.0:
                raise TimeoutError("Formula Residual output did not propagate")
            time.sleep(0.02)
        pump(app, 200)
        res_table = w_dt_res.input.table
        res_dom = res_table.domain
        w_sc_res.attr_x = res_dom["scaled-sound-pressure"]
        w_sc_res.attr_y = res_dom["Residual"]
        w_sc_res.attr_color = res_dom["frequency"]
        w_sc_res.graph.show_grid = True
        w_sc_res.graph.alpha_value = 180
        w_sc_res.graph.point_width = 7
        w_sc_res.attr_changed()
        w_sc_res.graph.update_colors()
        w_sc_res.graph.update_grid_visibility()
        set_scatter_annotations(
            w_sc_res,
            f"10-Fold CV Residuals (Actual - Predicted) vs Actual SSPL ({best_pred_col})",
            "Actual Scaled Sound Pressure Level (dB)",
            "Residual Error: Actual - Predicted (dB)",
        )

        w_dist_res = scheme.widget_for_node(n_dist_res)
        w_dist_res.var = res_dom["Residual"]
        w_dist_res._on_var_changed()
        w_dist_res.number_of_bins = min(
            range(len(w_dist_res.binnings)),
            key=lambda i: abs(len(w_dist_res.binnings[i].thresholds) - 14),
        )
        w_dist_res._set_bin_width_slider_label()
        w_dist_res.replot()
        set_dist_annotations(
            w_dist_res,
            f"Distribution of 10-Fold CV Prediction Residuals ({best_pred_col}, n = 1,503)",
            "Residual: Actual - Predicted (dB)",
            "Count (Observations)",
        )

        # Save CV Predictions & Residuals dataset + summary stats
        ANALYSIS_VAL.mkdir(parents=True, exist_ok=True)
        lr_col = next(v.name for v in (res_dom.variables + res_dom.metas) if v.name.startswith("Linear Regression"))
        rf_col = next(v.name for v in (res_dom.variables + res_dom.metas) if v.name.startswith("Random Forest"))
        svm_col = next(v.name for v in (res_dom.variables + res_dom.metas) if v.name.startswith("SVM"))
        actual_vals = res_table.get_column("scaled-sound-pressure")
        lr_vals = res_table.get_column(lr_col)
        rf_vals = res_table.get_column(rf_col)
        svm_vals = res_table.get_column(svm_col)
        resid_vals = res_table.get_column("Residual")
        freq_vals = res_table.get_column("frequency")
        aoa_vals = res_table.get_column("attack-angle")
        chord_vals = res_table.get_column("chord-length")
        vel_vals = res_table.get_column("free-stream-velocity")
        dt_vals = res_table.get_column("suction-side-displacement-thickness")

        with (ANALYSIS_VAL / "cv_predictions_and_residuals.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow([
                "row_id", "frequency", "attack-angle", "chord-length",
                "free-stream-velocity", "suction-side-displacement-thickness",
                "actual_sspl", "cv_pred_LinearRegression", "cv_pred_RandomForest",
                "cv_pred_SVM", "residual_best_model", "abs_residual_best_model"
            ])
            for i in range(len(res_table)):
                w.writerow([
                    i + 1, freq_vals[i], aoa_vals[i], chord_vals[i], vel_vals[i], dt_vals[i],
                    actual_vals[i], lr_vals[i], rf_vals[i], svm_vals[i],
                    resid_vals[i], abs(resid_vals[i]),
                ])

        abs_res = np.abs(resid_vals)
        top5_idx = np.argsort(abs_res)[::-1][:5]
        summary_lines = [
            f"Best Model (10-Fold CV): {best_model_name}",
            f"Observations evaluated: {len(res_table)}",
            f"Mean Residual (bias): {float(np.mean(resid_vals)):+.6f} dB",
            f"Std Dev of Residuals: {float(np.std(resid_vals, ddof=1)):.6f} dB",
            f"Median Residual: {float(np.median(resid_vals)):+.6f} dB",
            f"Min Residual (max overprediction): {float(np.min(resid_vals)):+.6f} dB",
            f"Max Residual (max underprediction): {float(np.max(resid_vals)):+.6f} dB",
            f"Residuals within +/-2 dB: {int(np.sum(abs_res <= 2.0))} / {len(res_table)} ({100*np.mean(abs_res <= 2.0):.2f}%)",
            f"Residuals within +/-5 dB: {int(np.sum(abs_res <= 5.0))} / {len(res_table)} ({100*np.mean(abs_res <= 5.0):.2f}%)",
            "",
            "Top 5 Largest Absolute Residuals:",
        ]
        for idx in top5_idx:
            summary_lines.append(
                f"  Row {idx+1}: freq={freq_vals[idx]} Hz, AoA={aoa_vals[idx]} deg, chord={chord_vals[idx]} m, "
                f"vel={vel_vals[idx]} m/s, actual={actual_vals[idx]:.3f} dB, pred={res_table.get_column(best_pred_col)[idx]:.3f} dB, "
                f"residual={resid_vals[idx]:+.3f} dB"
            )
        (ANALYSIS_VAL / "residual_analysis_summary.txt").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
        print("\n".join(summary_lines))

        # Capture Genuine Orange Screenshots of Models, Test & Score, Experiment, Predictions & Canvas
        EV_MODELS.mkdir(parents=True, exist_ok=True)
        grab_widget(w_prep, EV_MODELS / "orange_preprocess_normalize.png", 860, 560, app)
        grab_widget(w_lr, EV_MODELS / "orange_linear_regression_config.png", 640, 480, app)
        grab_widget(w_rf, EV_MODELS / "orange_random_forest_config.png", 640, 480, app)
        grab_widget(w_svm, EV_MODELS / "orange_svm_config.png", 720, 560, app)
        grab_widget(w_dt_coef, EV_MODELS / "orange_lr_coefficients_table.png", 720, 420, app)
        grab_widget(w_ts_main, EV_MODELS / "orange_test_and_score_main.png", 1040, 620, app)
        grab_widget(w_ts_ctrl, EV_MODELS / "orange_test_and_score_controlled_experiment.png", 1040, 620, app)

        w_preds_widget = scheme.widget_for_node(n_preds_widget)
        grab_widget(w_preds_widget, EV_MODELS / "orange_predictions_widget.png", 1080, 640, app)

        grab_widget(w_sc_actpred, EV_VIS / "plot10_actual_vs_cv_predicted.png", 1140, 760, app)
        grab_widget(w_sc_res, EV_VIS / "plot11_cv_residuals_vs_actual.png", 1140, 760, app)
        grab_widget(w_dist_res, EV_VIS / "plot12_cv_residuals_distribution.png", 1080, 700, app)

        # Save Complete Workflow .ows & Full Canvas Screenshot
        OWS_MAIN.parent.mkdir(parents=True, exist_ok=True)
        mw.save_scheme_to(scheme, str(OWS_MAIN))
        pump(app, 450)
        EV_WF.mkdir(parents=True, exist_ok=True)
        mw.grab().save(str(EV_WF / "orange_complete_workflow_canvas.png"), "PNG")
        print("Saved complete Orange workflow:", OWS_MAIN)

        # Verify all widgets have zero Error messages
        for n in all_nodes:
            w = scheme.widget_for_node(n)
            errs = [m.text for m in w.Error.active] if hasattr(w, "Error") else []
            if errs:
                print(f"WARNING/ERROR in node {n.title}: {errs}")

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
            QTimer.singleShot(250, self.run_all)
            return self.application.exec()


if __name__ == "__main__":
    sys.exit(CompleteWorkflowRunner().run(["orange-canvas", "--no-splash", "--no-welcome"]))
