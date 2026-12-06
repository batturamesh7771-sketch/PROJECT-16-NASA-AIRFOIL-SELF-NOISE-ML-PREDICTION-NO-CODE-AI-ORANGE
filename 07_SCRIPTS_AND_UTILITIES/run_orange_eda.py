#!/usr/bin/env python3
"""
Phase 3, 4, 5: Launch the real Orange Data Mining 3.41.0 application,
construct and execute the Exploratory Data Analysis (EDA) workflow,
verify variable roles, extract real widget summaries, and capture screenshots.
"""

import csv
import os
import sys
import time
from pathlib import Path

from AnyQt.QtCore import QTimer, Qt
from AnyQt.QtWidgets import QApplication
from orangecanvas.registry import global_registry
from orangecanvas.scheme import SchemeNode, SchemeLink, SchemeTextAnnotation
from orangewidget.utils.filedialogs import RecentPath
from Orange.canvas.__main__ import OMain

PROJECT_ROOT = Path.home() / "Documents" / "AEROSPACE_DSAI_AIRFOIL_PROJECT"
CSV_ORIG = PROJECT_ROOT / "02_DATA" / "CONVERTED" / "airfoil_original.csv"
EV_DATASET = PROJECT_ROOT / "05_EVIDENCE" / "DATASET"
EV_VIS = PROJECT_ROOT / "05_EVIDENCE" / "VISUALIZATIONS"
EV_WF = PROJECT_ROOT / "05_EVIDENCE" / "ORANGE_WORKFLOW"
EDA_OUT = PROJECT_ROOT / "04_ANALYSIS" / "EXPLORATORY_ANALYSIS"
OWS_EDA = PROJECT_ROOT / "03_ORANGE_WORKFLOW" / "Airfoil_EDA_Checkpoint.ows"


def pump(app, ms=250):
    deadline = time.monotonic() + ms / 1000.0
    while time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.015)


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


def set_plot_annotations(w, title_text, x_label, y_label):
    if hasattr(w, "plotview") and hasattr(w.plotview, "parameter_setter"):
        ps = w.plotview.parameter_setter
        w.set_visual_settings((ps.ANNOT_BOX, ps.TITLE_LABEL, ps.TITLE_LABEL), title_text)
        w.set_visual_settings((ps.ANNOT_BOX, ps.X_AXIS_LABEL, ps.TITLE_LABEL), x_label)
        w.set_visual_settings((ps.ANNOT_BOX, ps.Y_AXIS_LABEL, ps.TITLE_LABEL), y_label)
    elif hasattr(w, "graph") and hasattr(w.graph, "plot_widget"):
        pi = w.graph.plot_widget.plotItem
        pi.setTitle(title_text)
        pi.getAxis("bottom").setLabel(x_label)
        pi.getAxis("left").setLabel(y_label)


def find_desc(reg, name_substring):
    for w in reg.widgets():
        if w.qualified_name == name_substring:
            return w
    raise KeyError(f"Widget not found: {name_substring}")


class EdaRunner(OMain):
    def run_eda(self):
        import traceback
        app = self.application
        mw = self.window
        try:
            self._run_eda_inner()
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

    def _run_eda_inner(self):
        app = self.application
        mw = self.window
        mw.resize(1440, 880)
        mw.show()
        pump(app, 600)

        doc = mw.current_document()
        scheme = doc.scheme()
        scheme.set_title("Airfoil Self-Noise EDA Workflow")
        reg = global_registry()

        # Annotations
        doc.addAnnotation(SchemeTextAnnotation(
            (40, 30, 520, 44),
            "NASA Airfoil Self-Noise (UCI ID 291) — Branch A: Exploratory Data Analysis",
            content_type="text/plain",
            font={"family": "Segoe UI", "size": 13, "bold": True},
        ))

        # Nodes
        d_file = find_desc(reg, "Orange.widgets.data.owfile.OWFile")
        d_sel = find_desc(reg, "Orange.widgets.data.owselectcolumns.OWSelectAttributes")
        d_table = find_desc(reg, "Orange.widgets.data.owtable.OWTable")
        d_info = find_desc(reg, "Orange.widgets.data.owdatainfo.OWDataInfo")
        d_stats = find_desc(reg, "Orange.widgets.data.owfeaturestatistics.OWFeatureStatistics")
        d_dist = find_desc(reg, "Orange.widgets.visualize.owdistributions.OWDistributions")
        d_scat = find_desc(reg, "Orange.widgets.visualize.owscatterplot.OWScatterPlot")
        d_box = find_desc(reg, "Orange.widgets.visualize.owboxplot.OWBoxPlot")

        n_file = SchemeNode(d_file, title="File (Original Data)", position=(100, 220))
        n_sel = SchemeNode(d_sel, title="Select Columns (Target = SSPL)", position=(290, 220))
        n_table = SchemeNode(d_table, title="Data Table (Original)", position=(520, 90))
        n_info = SchemeNode(d_info, title="Data Info (Original)", position=(520, 190))
        n_stats = SchemeNode(d_stats, title="Column Statistics", position=(520, 290))
        n_dist = SchemeNode(d_dist, title="Distributions (EDA)", position=(520, 390))
        n_box = SchemeNode(d_box, title="Box Plot (Original)", position=(520, 490))
        n_scat1 = SchemeNode(d_scat, title="Scatter: Freq vs SSPL", position=(760, 140))
        n_scat2 = SchemeNode(d_scat, title="Scatter: Attack Angle vs SSPL", position=(760, 270))
        n_scat3 = SchemeNode(d_scat, title="Scatter: Velocity vs SSPL", position=(760, 400))

        for n in [n_file, n_sel, n_table, n_info, n_stats, n_dist, n_box, n_scat1, n_scat2, n_scat3]:
            doc.addNode(n)

        doc.addLink(SchemeLink(n_file, "Data", n_sel, "Data"))
        for target in [n_table, n_info, n_stats, n_dist, n_box, n_scat1, n_scat2, n_scat3]:
            doc.addLink(SchemeLink(n_sel, "Data", target, "Data"))

        pump(app, 500)

        # Configure File widget
        w_file = scheme.widget_for_node(n_file)
        w_file.add_path(str(CSV_ORIG))
        w_file.source = w_file.LOCAL_FILE
        w_file.load_data()
        pump(app, 600)

        # Configure Select Columns: scaled-sound-pressure as Target, 5 features as Features
        w_sel = scheme.widget_for_node(n_sel)
        domain = w_file.data.domain
        target_var = domain["scaled-sound-pressure"]
        feat_vars = [v for v in domain.attributes + domain.class_vars if v.name != "scaled-sound-pressure"]
        w_sel.used_attrs[:] = feat_vars
        w_sel.class_attrs[:] = [target_var]
        w_sel.meta_attrs[:] = []
        w_sel.available_attrs[:] = []
        w_sel.update_domain_role_hints()
        w_sel.commit.now()
        w_sel.update_var_counts()
        pump(app, 800)

        # Verify File + Select Columns + Data Info + Column Statistics
        print("OWFile loaded:", len(w_file.data), "rows,", len(w_file.data.domain.variables), "vars")
        out_dom = w_sel.output_data.domain
        print("OWSelectAttributes features:", [a.name for a in out_dom.attributes])
        print("OWSelectAttributes target:", [c.name for c in out_dom.class_vars])

        w_info = scheme.widget_for_node(n_info)
        w_table = scheme.widget_for_node(n_table)
        w_stats = scheme.widget_for_node(n_stats)
        w_dist = scheme.widget_for_node(n_dist)
        w_box = scheme.widget_for_node(n_box)
        w_s1 = scheme.widget_for_node(n_scat1)
        w_s2 = scheme.widget_for_node(n_scat2)
        w_s3 = scheme.widget_for_node(n_scat3)

        # Check no errors
        for node, wid in [(n_file, w_file), (n_sel, w_sel), (n_info, w_info), (n_table, w_table),
                          (n_stats, w_stats), (n_dist, w_dist), (n_box, w_box),
                          (n_scat1, w_s1), (n_scat2, w_s2), (n_scat3, w_s3)]:
            errs = [m.text for m in wid.Error.active] if hasattr(wid, "Error") else []
            if errs:
                print(f"ERROR in {node.title}: {errs}")

        # Export Orange Data Info snapshot
        EDA_OUT.mkdir(parents=True, exist_ok=True)
        from AnyQt.QtWidgets import QLabel
        lbl_texts = [l.text() for l in w_info.findChildren(QLabel) if l.text().strip()]
        (EDA_OUT / "orange_data_info_snapshot.txt").write_text("\n".join(lbl_texts), encoding="utf-8")

        # Capture dataset inspection widgets
        grab_widget(w_file, EV_DATASET / "orange_file_widget.png", 640, 560, app)
        grab_widget(w_sel, EV_DATASET / "orange_select_columns_widget.png", 720, 600, app)
        grab_widget(w_info, EV_DATASET / "orange_data_info_original.png", 560, 480, app)
        grab_widget(w_table, EV_DATASET / "orange_data_table_original.png", 1040, 680, app)
        grab_widget(w_stats, EV_DATASET / "orange_column_statistics.png", 1060, 480, app)

        # Configure & capture Scatter Plot 1: Frequency vs SSPL
        od = w_sel.output_data.domain
        w_s1.attr_x = od["frequency"]
        w_s1.attr_y = od["scaled-sound-pressure"]
        w_s1.attr_color = od["attack-angle"]
        w_s1.graph.show_grid = True
        w_s1.graph.alpha_value = 180
        w_s1.graph.point_width = 7
        w_s1.attr_changed()
        w_s1.graph.update_colors()
        w_s1.graph.update_grid_visibility()
        set_plot_annotations(
            w_s1,
            "Frequency vs Scaled Sound Pressure Level (Original NASA Dataset, n = 1,503)",
            "Frequency (Hz)",
            "Scaled Sound Pressure Level (dB)",
        )
        grab_widget(w_s1, EV_VIS / "plot1_frequency_vs_sspl.png", 1140, 760, app)

        # Configure & capture Scatter Plot 2: Angle of Attack vs SSPL
        w_s2.attr_x = od["attack-angle"]
        w_s2.attr_y = od["scaled-sound-pressure"]
        w_s2.attr_color = od["free-stream-velocity"]
        w_s2.graph.show_grid = True
        w_s2.graph.alpha_value = 180
        w_s2.graph.point_width = 7
        w_s2.attr_changed()
        w_s2.graph.update_colors()
        w_s2.graph.update_grid_visibility()
        set_plot_annotations(
            w_s2,
            "Angle of Attack vs Scaled Sound Pressure Level (Original NASA Dataset, n = 1,503)",
            "Angle of Attack (degrees)",
            "Scaled Sound Pressure Level (dB)",
        )
        grab_widget(w_s2, EV_VIS / "plot2_attack_angle_vs_sspl.png", 1140, 760, app)

        # Configure & capture Scatter Plot 3: Free-Stream Velocity vs SSPL
        w_s3.attr_x = od["free-stream-velocity"]
        w_s3.attr_y = od["scaled-sound-pressure"]
        w_s3.attr_color = od["frequency"]
        w_s3.graph.show_grid = True
        w_s3.graph.alpha_value = 180
        w_s3.graph.point_width = 8
        w_s3.attr_changed()
        w_s3.graph.update_colors()
        w_s3.graph.update_grid_visibility()
        set_plot_annotations(
            w_s3,
            "Free-Stream Velocity vs Scaled Sound Pressure Level (Original NASA Dataset, n = 1,503)",
            "Free-Stream Velocity (m/s)",
            "Scaled Sound Pressure Level (dB)",
        )
        grab_widget(w_s3, EV_VIS / "plot3_velocity_vs_sspl.png", 1140, 760, app)

        # Configure & capture Distributions (3 variables)
        dist_configs = [
            ("frequency", "Frequency Distribution (airfoil_original.csv, n = 1,503)", "Frequency (Hz)", "Count (Observations)", "plot4_frequency_distribution.png", 10),
            ("chord-length", "Chord-Length Distribution (airfoil_original.csv, n = 1,503)", "Chord Length (m)", "Count (Observations)", "plot5_chord_length_distribution.png", 0),
            ("suction-side-displacement-thickness", "Suction-Side Displacement Thickness Distribution (n = 1,503)", "Suction-Side Displacement Thickness (m)", "Count (Observations)", "plot6_displacement_thickness_distribution.png", 12),
        ]
        for col_name, title_t, xl, yl, fname, target_bins in dist_configs:
            w_dist.var = od[col_name]
            w_dist._on_var_changed()
            if target_bins == 0:
                w_dist.number_of_bins = 0
            else:
                w_dist.number_of_bins = min(
                    range(len(w_dist.binnings)),
                    key=lambda i: abs(len(w_dist.binnings[i].thresholds) - target_bins),
                )
            w_dist._set_bin_width_slider_label()
            w_dist.replot()
            set_plot_annotations(w_dist, title_t, xl, yl)
            grab_widget(w_dist, EV_VIS / fname, 1080, 700, app)

        # Configure & capture Box Plots (SSPL, Free-Stream Velocity, Displacement Thickness)
        for col_name, fname in [
            ("scaled-sound-pressure", "plot7_boxplot_sspl_original.png"),
            ("free-stream-velocity", "plot8_boxplot_velocity_original.png"),
            ("suction-side-displacement-thickness", "plot9_boxplot_displacement_thickness_original.png"),
        ]:
            w_box.attribute = od[col_name]
            w_box.group_var = None
            w_box._set_list_view_selections()
            w_box.compute_box_data()
            w_box.update_graph()
            grab_widget(w_box, EV_VIS / fname, 1020, 620, app)

        # Save EDA checkpoint .ows and canvas screenshot
        mw.save_scheme_to(scheme, str(OWS_EDA))
        pump(app, 400)
        EV_WF.mkdir(parents=True, exist_ok=True)
        mw.grab().save(str(EV_WF / "orange_eda_canvas.png"), "PNG")
        print("Saved EDA checkpoint:", OWS_EDA)

    def run(self, argv):
        self.parse_arguments(argv)
        self.activate_default_config()
        from contextlib import ExitStack
        with ExitStack() as stack:
            self.stack = stack
            self.setup_application()
            stack.callback(self.tear_down_application)
            self.setup_sys_redirections()
            stack.callback(self.tear_down_sys_redirections)
            self.setup_logging()
            stack.callback(self.tear_down_logging)
            registry = self.run_discovery()
            from orangecanvas.registry import set_global_registry
            set_global_registry(registry)
            mainwindow = self.setup_main_window()
            QTimer.singleShot(250, self.run_eda)
            return self.application.exec()


if __name__ == "__main__":
    sys.exit(EdaRunner().run(["orange-canvas", "--no-splash", "--no-welcome"]))
