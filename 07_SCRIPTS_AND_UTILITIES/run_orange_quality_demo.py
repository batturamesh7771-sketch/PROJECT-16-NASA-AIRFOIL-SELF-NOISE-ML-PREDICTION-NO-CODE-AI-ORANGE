#!/usr/bin/env python3
"""
Phase 6 (Orange Evidence): Open Orange Data Mining 3.41.0, load both
airfoil_modified_corrupted.csv and airfoil_cleaned.csv, demonstrate detection
of missing values & extreme outliers via Data Info / Data Table / Box Plot,
capture genuine Orange screenshots, and save Airfoil_Data_Quality_Audit.ows.
"""

import os
import sys
import time
import traceback
from contextlib import ExitStack
from pathlib import Path

from AnyQt.QtCore import QTimer
from AnyQt.QtWidgets import QApplication
from orangecanvas.registry import global_registry, set_global_registry
from orangecanvas.scheme import SchemeNode, SchemeLink, SchemeTextAnnotation
from Orange.canvas.__main__ import OMain

PROJECT_ROOT = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"
CSV_CORR = PROJECT_ROOT / "02_DATA" / "MODIFIED_CORRUPTED" / "airfoil_modified_corrupted.csv"
CSV_CLEAN = PROJECT_ROOT / "02_DATA" / "CLEANED" / "airfoil_cleaned.csv"
EV_QC = PROJECT_ROOT / "05_EVIDENCE" / "QUALITY_CHECKS"
OWS_QC = PROJECT_ROOT / "03_ORANGE_WORKFLOW" / "Airfoil_Data_Quality_Audit.ows"


def pump(app, ms=300):
    deadline = time.monotonic() + ms / 1000.0
    while time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.015)


def grab_widget(w, out_path: Path, width=960, height=620, app=None):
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


def find_desc(reg, qname):
    for w in reg.widgets():
        if w.qualified_name == qname:
            return w
    raise KeyError(qname)


class QualityRunner(OMain):
    def run_qc(self):
        app = self.application
        mw = self.window
        try:
            self._run_inner()
        except Exception:
            traceback.print_exc()
            QApplication.closeAllWindows()
            app.exit(1)
            return
        mw.setWindowModified(False)
        QApplication.closeAllWindows()
        app.exit(0)
        sys.stdout.flush()
        QTimer.singleShot(150, lambda: os._exit(0))

    def _run_inner(self):
        app = self.application
        mw = self.window
        mw.resize(1280, 760)
        mw.show()
        pump(app, 500)

        doc = mw.current_document()
        scheme = doc.scheme()
        scheme.set_title("Airfoil Data Quality Audit (Corrupted vs Cleaned)")
        reg = global_registry()

        doc.addAnnotation(SchemeTextAnnotation(
            (40, 30, 560, 40),
            "Data Quality Audit: Artificially Corrupted Copy (Top) vs Cleaned Copy (Bottom)",
            content_type="text/plain",
            font={"family": "Segoe UI", "size": 12, "bold": True},
        ))

        d_file = find_desc(reg, "Orange.widgets.data.owfile.OWFile")
        d_sel = find_desc(reg, "Orange.widgets.data.owselectcolumns.OWSelectAttributes")
        d_info = find_desc(reg, "Orange.widgets.data.owdatainfo.OWDataInfo")
        d_table = find_desc(reg, "Orange.widgets.data.owtable.OWTable")
        d_stats = find_desc(reg, "Orange.widgets.data.owfeaturestatistics.OWFeatureStatistics")
        d_box = find_desc(reg, "Orange.widgets.visualize.owboxplot.OWBoxPlot")

        # Top branch: Corrupted
        n_fc = SchemeNode(d_file, title="File (Corrupted)", position=(100, 150))
        n_sc = SchemeNode(d_sel, title="Select Columns (Corrupted)", position=(290, 150))
        n_ic = SchemeNode(d_info, title="Data Info (Corrupted)", position=(500, 90))
        n_tc = SchemeNode(d_table, title="Data Table (Corrupted)", position=(500, 175))
        n_stc = SchemeNode(d_stats, title="Column Statistics (Corrupted)", position=(500, 255))
        n_bc = SchemeNode(d_box, title="Box Plot (Corrupted)", position=(700, 150))

        # Bottom branch: Cleaned
        n_fl = SchemeNode(d_file, title="File (Cleaned)", position=(100, 410))
        n_sl = SchemeNode(d_sel, title="Select Columns (Cleaned)", position=(290, 410))
        n_il = SchemeNode(d_info, title="Data Info (Cleaned)", position=(500, 360))
        n_stl = SchemeNode(d_stats, title="Column Statistics (Cleaned)", position=(500, 445))
        n_bl = SchemeNode(d_box, title="Box Plot (Cleaned)", position=(700, 410))

        for n in [n_fc, n_sc, n_ic, n_tc, n_stc, n_bc, n_fl, n_sl, n_il, n_stl, n_bl]:
            doc.addNode(n)

        doc.addLink(SchemeLink(n_fc, "Data", n_sc, "Data"))
        for t in [n_ic, n_tc, n_stc, n_bc]:
            doc.addLink(SchemeLink(n_sc, "Data", t, "Data"))

        doc.addLink(SchemeLink(n_fl, "Data", n_sl, "Data"))
        for t in [n_il, n_stl, n_bl]:
            doc.addLink(SchemeLink(n_sl, "Data", t, "Data"))

        pump(app, 500)

        def setup_branch(n_f, n_s, csv_path):
            wf = scheme.widget_for_node(n_f)
            wf.add_path(str(csv_path))
            wf.source = wf.LOCAL_FILE
            wf.load_data()
            pump(app, 500)
            ws = scheme.widget_for_node(n_s)
            dom = wf.data.domain
            ws.used_attrs[:] = [v for v in dom.attributes + dom.class_vars if v.name != "scaled-sound-pressure"]
            ws.class_attrs[:] = [dom["scaled-sound-pressure"]]
            ws.meta_attrs[:] = []
            ws.available_attrs[:] = []
            ws.update_domain_role_hints()
            ws.commit.now()
            ws.update_var_counts()
            pump(app, 600)
            return ws.output_data.domain

        dom_c = setup_branch(n_fc, n_sc, CSV_CORR)
        dom_l = setup_branch(n_fl, n_sl, CSV_CLEAN)

        w_ic = scheme.widget_for_node(n_ic)
        w_tc = scheme.widget_for_node(n_tc)
        w_stc = scheme.widget_for_node(n_stc)
        w_bc = scheme.widget_for_node(n_bc)
        w_il = scheme.widget_for_node(n_il)
        w_stl = scheme.widget_for_node(n_stl)
        w_bl = scheme.widget_for_node(n_bl)

        grab_widget(w_ic, EV_QC / "orange_data_info_corrupted.png", 520, 420, app)
        grab_widget(w_tc, EV_QC / "orange_data_table_corrupted.png", 1040, 620, app)
        grab_widget(w_stc, EV_QC / "orange_column_stats_corrupted.png", 1080, 460, app)

        w_bc.attribute = dom_c["free-stream-velocity"]
        w_bc.group_var = None
        w_bc._set_list_view_selections()
        w_bc.compute_box_data()
        w_bc.update_graph()
        grab_widget(w_bc, EV_QC / "orange_boxplot_velocity_corrupted.png", 1020, 560, app)

        grab_widget(w_il, EV_QC / "orange_data_info_cleaned.png", 520, 420, app)
        grab_widget(w_stl, EV_QC / "orange_column_stats_cleaned.png", 1080, 460, app)

        w_bl.attribute = dom_l["free-stream-velocity"]
        w_bl.group_var = None
        w_bl._set_list_view_selections()
        w_bl.compute_box_data()
        w_bl.update_graph()
        grab_widget(w_bl, EV_QC / "orange_boxplot_velocity_cleaned.png", 1020, 560, app)

        mw.save_scheme_to(scheme, str(OWS_QC))
        pump(app, 350)
        mw.grab().save(str(EV_QC / "orange_data_quality_canvas.png"), "PNG")
        print("Saved:", OWS_QC)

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
            QTimer.singleShot(250, self.run_qc)
            return self.application.exec()


if __name__ == "__main__":
    sys.exit(QualityRunner().run(["orange-canvas", "--no-splash", "--no-welcome"]))
