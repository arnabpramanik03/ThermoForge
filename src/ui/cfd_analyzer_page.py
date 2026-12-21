"""Original CFD post-processing workspace, not a CFD solver."""
from pathlib import Path
import numpy as np
import pandas as pd
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QFormLayout,QLabel,QPushButton,QComboBox,
    QLineEdit,QFileDialog,QMessageBox,QTableWidget,QTableWidgetItem,QHeaderView,QTabWidget,QSplitter,
    QListWidget,QAbstractItemView,QCheckBox,QDoubleSpinBox,QScrollArea)
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg, NavigationToolbar2QT
from src.cfd import cfd_backend as b
from src.ui.release_refinement import ScientificSpinBox
from src.ui.release_report_tools import snapshot_attachments

class CFDAnalyzerPage(QWidget):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.datasets={}; self.result=pd.DataFrame(); self.calc_result=pd.DataFrame(); self.report_source=None; self.calc_source=None
        root=QVBoxLayout(self); root.setContentsMargins(16,16,16,16)
        title=QLabel("CFD Data Analyzer"); title.setStyleSheet("font-size:28px;font-weight:bold;color:#38BDF8")
        root.addWidget(title)
        root.addWidget(QLabel("Post-process simulation and experimental datasets • No built-in CFD solver"))
        top=QHBoxLayout(); root.addLayout(top)
        for label,func in [("Import files",self.import_files),("Load demo data",self.load_samples),
                           ("Open session",self.open_session),("Save session",self.save_session),("Remove case",self.remove_case)]:
            self.button(top,label,func)
        self.active=QComboBox(); root.addWidget(self.active)
        self.status=QLabel("Import a dataset or load synthetic demo cases."); self.status.setWordWrap(True); root.addWidget(self.status)
        self.tabs=QTabWidget(); root.addWidget(self.tabs,1)
        data=QWidget(); self.tabs.addTab(data,"Data & statistics"); dl=QVBoxLayout(data)
        bar=QHBoxLayout(); dl.addLayout(bar)
        self.filter=QLineEdit(); self.filter.setPlaceholderText("Filter displayed rows…"); bar.addWidget(self.filter,1)
        self.button(bar,"Statistics",self.show_stats); self.button(bar,"Export data",lambda:self.export_frame(self.current()))
        self.button(bar,"Export statistics",lambda:self.export_frame(b.statistics(self.current())))
        self.preview=QTableWidget(); self.stats=QTableWidget()
        split=QSplitter(Qt.Orientation.Vertical); split.addWidget(self.preview); split.addWidget(self.stats); dl.addWidget(split,1)
        analysis=QWidget(); analysis_scroll=QScrollArea(); analysis_scroll.setWidgetResizable(True); analysis_scroll.setWidget(analysis); self.tabs.addTab(analysis_scroll,"Plots & analysis"); al=QVBoxLayout(analysis)
        controls=QHBoxLayout(); al.addLayout(controls)
        self.mode=QComboBox(); self.mode.addItems(["XY plot","Residual history","Mesh independence","Benchmark validation","Multi-case comparison"])
        controls.addWidget(self.mode)
        self.x=QComboBox(); self.y=QComboBox(); controls.addWidget(QLabel("X / reference")); controls.addWidget(self.x,1)
        controls.addWidget(QLabel("Y / simulation")); controls.addWidget(self.y,1)
        self.button(controls,"Run analysis",self.analyze)
        opts=QHBoxLayout(); al.addLayout(opts)
        self.kind=QComboBox(); self.kind.addItems(["Line","Scatter","Bar","Histogram"]); opts.addWidget(self.kind)
        self.color=QComboBox(); self.color.addItems(["Cyan","Orange","Green","Purple","Blue"]); opts.addWidget(self.color)
        self.logx=QCheckBox("Log X"); self.logy=QCheckBox("Log Y"); self.grid=QCheckBox("Grid"); self.grid.setChecked(True)
        self.legend=QCheckBox("Legend"); self.legend.setChecked(True)
        for w in (self.logx,self.logy,self.grid,self.legend): opts.addWidget(w)
        self.target=ScientificSpinBox(); self.target.setDecimals(12); self.target.setRange(1e-12,1); self.target.setValue(1e-5)
        opts.addWidget(QLabel("Residual target")); opts.addWidget(self.target)
        labels=QHBoxLayout(); al.addLayout(labels)
        self.plot_title=QLineEdit(); self.plot_title.setPlaceholderText("Plot title (optional)")
        self.xlabel=QLineEdit(); self.xlabel.setPlaceholderText("X label")
        self.ylabel=QLineEdit(); self.ylabel.setPlaceholderText("Y label")
        for w in (self.plot_title,self.xlabel,self.ylabel): labels.addWidget(w)
        self.figure=Figure(figsize=(8,4),facecolor="#162033"); self.canvas=FigureCanvasQTAgg(self.figure); self.canvas.setMinimumHeight(350)
        hs=QSplitter(Qt.Orientation.Horizontal)
        choices=QWidget(); choices.setMaximumWidth(235); cl=QVBoxLayout(choices); cl.addWidget(QLabel("Residual columns / comparison cases"))
        self.series=QListWidget(); self.cases=QListWidget()
        for w in (self.series,self.cases):
            w.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection); cl.addWidget(w)
        hs.addWidget(choices)
        graph=QWidget(); gl=QVBoxLayout(graph); gl.addWidget(NavigationToolbar2QT(self.canvas,self)); gl.addWidget(self.canvas,1)
        hs.addWidget(graph); hs.setStretchFactor(1,4)
        vs=QSplitter(Qt.Orientation.Vertical); vs.addWidget(hs)
        self.results=QTableWidget(); self.results.setMinimumHeight(155); vs.addWidget(self.results); vs.setStretchFactor(0,4); vs.setStretchFactor(1,1); vs.setChildrenCollapsible(False); al.addWidget(vs,1)
        bottom=QHBoxLayout(); al.addLayout(bottom)
        self.button(bottom,"Export results",lambda:self.export_frame(self.result))
        self.button(bottom,"Export graph",self.export_graph)
        self.button(bottom,"Send to report",self.send_analysis_report)
        self.hint=QLabel("Mesh uses counts in ascending order; successive changes alone do not establish grid independence. Residual targets alone do not establish convergence.")
        self.hint.setWordWrap(True); al.addWidget(self.hint)
        calc=QWidget(); self.tabs.addTab(calc,"Thermal & flow calculations"); layout=QVBoxLayout(calc)
        scroll=QScrollArea(); scroll.setWidgetResizable(True); layout.addWidget(scroll,1)
        cw=QWidget(); scroll.setWidget(cw); form=QFormLayout(cw); self.inputs={}
        for key,label in [("Q","Heat transfer rate Q (W, positive)"),("A","Area A (m²)"),("Ts","Surface temperature (°C)"),
            ("Tb","Bulk temperature (°C)"),("L","Characteristic length (m)"),("rho","Density (kg/m³)"),
            ("V","Speed (m/s)"),("mu","Dynamic viscosity (Pa·s)"),("k","Thermal conductivity (W/m·K)"),
            ("cp","Specific heat (J/kg·K)"),("Pin","Inlet pressure (Pa)"),("Pout","Outlet pressure (Pa)")]:
            edit=QLineEdit(); edit.setPlaceholderText("Optional"); self.inputs[key]=edit; form.addRow(label,edit)
        note=QLabel("Use consistent SI inputs and fluid properties at the appropriate conditions. Effective h assumes positive surface-to-bulk temperature difference and heat transferred over the specified area.")
        note.setWordWrap(True); form.addRow(note)
        cb=QHBoxLayout(); layout.addLayout(cb); self.button(cb,"Calculate",self.run_calc); self.button(cb,"Export calculations",lambda:self.export_frame(self.calc_result))
        self.button(cb,"Send to report",self.send_calculation_report)
        self.calc_table=QTableWidget(); layout.addWidget(self.calc_table,1)
        self.active.currentTextChanged.connect(self.refresh)
        self.filter.textChanged.connect(self.refresh_preview)
        self.mode.currentTextChanged.connect(self.mode_changed)
        self.mode_changed()
    def button(self,layout,label,func):
        p=QPushButton(label); layout.addWidget(p); p.clicked.connect(lambda checked=False:self.guard(func)); return p
    def guard(self,fn):
        try: fn()
        except Exception as exc:
            self.status.setText(str(exc)); QMessageBox.warning(self,"CFD Analyzer",str(exc))
    def current(self):
        if self.active.currentText() not in self.datasets: raise ValueError("Load a dataset first")
        return self.datasets[self.active.currentText()]
    def fill(self,table,df,limit=3000):
        table.setSortingEnabled(False); table.clear(); table.setColumnCount(len(df.columns)); table.setRowCount(min(len(df),limit))
        table.setHorizontalHeaderLabels([str(c) for c in df.columns]); table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setAlternatingRowColors(True); table.verticalHeader().setVisible(False)
        for r,row in enumerate(df.head(limit).itertuples(index=False,name=None)):
            for c,val in enumerate(row):
                item=QTableWidgetItem()
                if pd.isna(val): item.setText("—")
                elif isinstance(val,(float,np.floating,int,np.integer)) and not isinstance(val,bool):
                    item.setData(Qt.ItemDataRole.DisplayRole,float(val))
                else: item.setText(str(val))
                table.setItem(r,c,item)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        table.resizeColumnsToContents(); table.setSortingEnabled(True)
    def add(self,frames):
        for name,df in frames.items():
            new=name; i=2
            while new in self.datasets: new=f"{name} ({i})"; i+=1
            self.datasets[new]=df
        self.sync()
    def sync(self,active=None):
        old=active or self.active.currentText(); self.active.blockSignals(True); self.active.clear(); self.active.addItems(list(self.datasets))
        if old in self.datasets:self.active.setCurrentText(old)
        self.active.blockSignals(False); self.cases.clear(); self.cases.addItems(list(self.datasets)); self.cases.selectAll(); self.refresh()
    def import_files(self):
        files,_=QFileDialog.getOpenFileNames(self,"Import CFD data","","CFD data (*.csv *.xlsx *.txt *.dat *.xy *.out *.tsv);;All files (*)")
        imported={}; errors=[]
        for path in files:
            try:
                for n,d in b.import_data(path).items():
                    key=f"{Path(path).name} | {n}"; base=key; j=2
                    while key in imported:key=f"{base} ({j})"; j+=1
                    imported[key]=d
            except Exception as exc: errors.append(f"{Path(path).name}: {exc}")
        if imported:self.add(imported)
        if errors: QMessageBox.warning(self,"Import warnings","\n".join(errors))
    def load_samples(self):
        fresh={k:d for k,d in b.samples().items() if k not in self.datasets}
        if fresh:self.add(fresh)
        else:self.status.setText("Demo datasets already loaded.")
    def remove_case(self):
        name=self.active.currentText()
        if name and QMessageBox.question(self,"Remove case",f"Remove {name} from this session?")==QMessageBox.StandardButton.Yes:
            del self.datasets[name]; self.sync()
    def refresh(self,*_):
        self.x.clear(); self.y.clear(); self.series.clear()
        if not self.datasets:
            self.fill(self.preview,pd.DataFrame()); self.fill(self.stats,pd.DataFrame()); return
        df=self.current(); cols=list(df.columns); self.x.addItems(cols); self.y.addItems(cols)
        if len(cols)>1:self.y.setCurrentIndex(1)
        self.series.addItems(cols[1:]); self.series.selectAll(); self.refresh_preview(); self.show_stats()
        self.status.setText(f"{self.active.currentText()}: {len(df):,} rows, {len(cols)} columns. Preview capped at 3,000 rows; analyses use all rows.")
    def refresh_preview(self,*_):
        if not self.datasets:return
        df=self.current(); term=self.filter.text().strip()
        if term: df=df[df.astype(str).apply(lambda s:s.str.contains(term,case=False,regex=False)).any(axis=1)]
        self.fill(self.preview,df)
    def show_stats(self):
        frame=b.statistics(self.current())
        self.fill(self.stats,frame)
        self._scientific_hook('on_cfd_stats',frame)

    def _scientific_hook(self,name,*args):
        try:
            from src.ui import scientific_bridge
            getattr(scientific_bridge,name)(self,*args)
        except Exception as exc:
            w=self.window()
            if hasattr(w,'statusBar'):w.statusBar().showMessage('Automatic CFD reporting failed: '+str(exc),12000)
    def mode_changed(self,*_):
        mode=self.mode.currentText()
        self.series.setEnabled(mode=="Residual history"); self.cases.setEnabled(mode=="Multi-case comparison")
        self.kind.setEnabled(mode in ("XY plot","Multi-case comparison"))
        self.target.setEnabled(mode=="Residual history")
        self.logy.setChecked(mode=="Residual history")
    def analyze(self):
        self.report_source=None
        self._tf_analysis_key=None
        df=self.current(); x=self.x.currentText(); y=self.y.currentText(); mode=self.mode.currentText()
        if not x or not y:raise ValueError("Select columns")
        if mode in ("Mesh independence","Benchmark validation") and x==y:
            raise ValueError("Select distinct X and Y columns.")
        if mode=="Mesh independence":
            count=b.numeric(df,x).dropna()
            if len(count)<2 or (count<=0).any() or not np.allclose(count,np.round(count),rtol=0,atol=1e-8):
                raise ValueError("Mesh X must be positive integer cell/element counts.")
            if not any(word in x.lower() for word in ("mesh","cell","element","node","count","grid")):
                raise ValueError("Mesh X column must identify counts (e.g. Elements). Rename the input header if needed.")
        if mode=="Residual history":
            if not any(word in x.lower() for word in ("iter","step","time")):
                raise ValueError("Residual X should identify iterations, steps or time. Rename the input header if needed.")
        traces=[]; result=pd.DataFrame(); subtitle=""
        if mode=="Residual history":
            ys=[w.text() for w in self.series.selectedItems() if w.text()!=x]
            if not ys:raise ValueError("Select residual columns")
            result=b.residuals(df,x,ys,self.target.value())
            traces=[(c,b.paired(df,x,c)) for c in ys]
        elif mode=="Mesh independence":
            result=b.mesh_independence(df,x,y); traces=[(y,b.paired(df,x,y).sort_values("x"))]
        elif mode=="Benchmark validation":
            result,summary=b.validation(df,x,y)
            for k in summary.columns: result[k]=summary[k].iloc[0]
            traces=[("Simulation",b.paired(df,x,y))]
        elif mode=="Multi-case comparison":
            chosen={i.text():self.datasets[i.text()] for i in self.cases.selectedItems()}
            result=b.compare(chosen,x,y)
            for name,d in chosen.items():
                try:traces.append((name,b.paired(d,x,y)))
                except ValueError:pass
            subtitle=f"Plotted {len(traces)} of {len(chosen)} selected cases; matching column names required."
        else:
            a=b.paired(df,x,y); traces=[(y,a)]; result=a.rename(columns={"x":"X: "+x,"y":"Y: "+y})
        if not traces:raise ValueError("No plottable case")
        kind=self.kind.currentText() if mode in ("XY plot","Multi-case comparison") else ("Scatter" if mode=="Benchmark validation" else "Line")
        self.figure.clear(); ax=self.figure.add_subplot(111); ax.set_facecolor("#0E1521")
        palette=["#38BDF8","#FB923C","#4ADE80","#C084FC","#60A5FA"]
        skipped=0; plotted=0
        for i,(name,a) in enumerate(traces):
            before=len(a)
            if self.logx.isChecked() and kind!="Histogram":a=a[a.x>0]
            if self.logy.isChecked() and kind!="Histogram":a=a[a.y>0]
            if self.logx.isChecked() and kind=="Histogram":a=a[a.y>0]
            skipped+=before-len(a)
            if a.empty:continue
            color=palette[(self.color.currentIndex()+i)%len(palette)]
            if kind=="Scatter":ax.scatter(a.x,a.y,label=name,color=color,s=20)
            elif kind=="Bar":
                if len(a)>500:raise ValueError("Bar plot limited to 500 points; use line or scatter")
                ax.bar(a.x,a.y,label=name,color=color,alpha=.65)
            elif kind=="Histogram":ax.hist(a.y,bins=30,label=name,color=color,alpha=.55)
            else:ax.plot(a.x,a.y,label=name,color=color,linewidth=1.8,marker="o" if mode=="Mesh independence" else None)
            plotted+=1
        if not plotted:raise ValueError("No data satisfy the chosen logarithmic scales")
        if mode=="Residual history":ax.axhline(self.target.value(),color="#FCA5A5",ls="--",label="Target")
        if mode=="Benchmark validation":
            a=traces[0][1]; lo=min(a.x.min(),a.y.min()); hi=max(a.x.max(),a.y.max())
            if (self.logx.isChecked() or self.logy.isChecked()):lo=min([v for v in [*a.x,*a.y] if v>0])
            ax.plot([lo,hi],[lo,hi],ls="--",color="#A3A3A3",label="Ideal agreement")
        ax.set_xscale("log" if self.logx.isChecked() else "linear"); ax.set_yscale("log" if self.logy.isChecked() else "linear")
        ax.set_title(self.plot_title.text() or mode,color="#F1F5F9"); ax.set_xlabel(self.xlabel.text() or (y if kind=="Histogram" else x),color="#CBD5E1")
        ax.set_ylabel(self.ylabel.text() or ("Frequency" if kind=="Histogram" else y),color="#CBD5E1"); ax.tick_params(colors="#CBD5E1")
        if self.grid.isChecked():ax.grid(True,alpha=.2)
        else:ax.grid(False)
        for spine in ax.spines.values():spine.set_color("#475569")
        if self.legend.isChecked():ax.legend(facecolor="#162033",edgecolor="#475569",labelcolor="#F1F5F9",fontsize=8)
        if not self.logx.isChecked():ax.ticklabel_format(axis="x",style="sci",scilimits=(-4,5),useMathText=True)
        if not self.logy.isChecked():ax.ticklabel_format(axis="y",style="sci",scilimits=(-4,5),useMathText=True)
        self.figure.tight_layout(); self.canvas.draw_idle(); self.result=result; self.fill(self.results,result)
        self.report_source=f"{mode} | {self.active.currentText()} | X: {x} | Y: {y}"
        if mode=="Residual history": self.report_source+=f" | target {self.target.value():.4g}"
        if skipped: self.report_source+=f" | {skipped} points hidden by logarithmic scale"
        self.status.setText(f"{mode}: {len(result)} result rows. {skipped} points excluded from plot by log scale. {subtitle}")
        self._scientific_hook('on_cfd_analysis')
    def run_calc(self):
        self.calc_source=None
        self._tf_calc_key=None
        values={k:v.text() for k,v in self.inputs.items()}
        self.calc_result=b.calculate(values); self.fill(self.calc_table,self.calc_result)
        self.calc_source="Thermal and flow calculation | "+", ".join(f"{k}={v}" for k,v in values.items() if v.strip())
        self._scientific_hook('on_cfd_calc',values)
    def send_analysis_report(self):
        if not self.report_source or not self.figure.axes:raise ValueError("Run a successful analysis first.")
        from src.ui.rc2_ui import cfd_report
        cfd_report(self.window())
    def send_calculation_report(self):
        if not self.calc_source:raise ValueError("Run a successful calculation first.")
        from src.ui.rc2_ui import cfd_report
        cfd_report(self.window(),calc=True)
    def send_report(self,attachments):
        window=self.window()
        report=window.rc2_pages[6]
        report.accept_cfd_snapshot(attachments)
        window.switch_page(6)
    def export_frame(self,df):
        if df.empty:raise ValueError("Generate or load data first")
        path,selected=QFileDialog.getSaveFileName(self,"Export data","ThermoForge_CFD.xlsx","Excel (*.xlsx);;CSV (*.csv)")
        if path:
            if not Path(path).suffix:path+=(".csv" if "CSV" in selected else ".xlsx")
            b.safe_export(df,path); self.status.setText(f"Saved {path}")
    def export_graph(self):
        if not self.figure.axes:raise ValueError("Generate a plot first")
        try:from src.ui.graph_export_dialog import GraphExportDialog
        except ImportError:GraphExportDialog=None
        if GraphExportDialog is not None:
            GraphExportDialog(figure=self.figure,default_name="ThermoForge_CFD",parent=self).exec(); return
        path,selected=QFileDialog.getSaveFileName(self,"Save graph","ThermoForge_CFD.png","PNG (*.png);;PDF (*.pdf);;SVG (*.svg);;JPEG (*.jpg);;TIFF (*.tiff)")
        if path:
            if not Path(path).suffix:path+=selected.split("*")[-1].strip(")")
            self.figure.savefig(path,dpi=300,bbox_inches="tight")
    def save_session(self):
        if not self.datasets:raise ValueError("No datasets loaded")
        path,_=QFileDialog.getSaveFileName(self,"Save session","ThermoForge_CFD.json","CFD session (*.json)")
        if not path:return
        if not Path(path).suffix:path+=".json"
        settings={k:getattr(self,k).currentText() for k in ("active","mode","x","y","kind","color")}
        settings.update({k:getattr(self,k).isChecked() for k in ("logx","logy","grid","legend")})
        settings.update({k:getattr(self,k).text() for k in ("plot_title","xlabel","ylabel","filter")})
        settings["target"]=self.target.value(); settings["inputs"]={k:v.text() for k,v in self.inputs.items()}
        settings["series"]=[i.text() for i in self.series.selectedItems()]; settings["cases"]=[i.text() for i in self.cases.selectedItems()]
        b.save_session(path,self.datasets,settings); self.status.setText(f"Saved session: {path}")
    def open_session(self):
        path,_=QFileDialog.getOpenFileName(self,"Open session","","CFD session (*.json)")
        if not path:return
        datasets,s=b.load_session(path)
        if self.datasets and QMessageBox.question(self,"Replace session","Replace currently loaded datasets?")==QMessageBox.StandardButton.No:return
        self.datasets=datasets; self.sync(s.get("active"))
        for k in ("mode","x","y","kind","color"):
            if isinstance(s.get(k),str):getattr(self,k).setCurrentText(s[k])
        for k in ("logx","logy","grid","legend"):
            if isinstance(s.get(k),bool):getattr(self,k).setChecked(s[k])
        for k in ("plot_title","xlabel","ylabel","filter"):
            if isinstance(s.get(k),str):getattr(self,k).setText(s[k])
        if isinstance(s.get("target"),(int,float)):self.target.setValue(s["target"])
        if isinstance(s.get("inputs"),dict):
            for k,v in self.inputs.items():v.setText(str(s["inputs"].get(k,"")))
        for k in ("series","cases"):
            if isinstance(s.get(k),list):
                w=getattr(self,k)
                for i in range(w.count()):w.item(i).setSelected(w.item(i).text() in s[k])
        self.report_source=None; self.calc_source=None
        self.figure.clear(); self.canvas.draw_idle(); self.result=pd.DataFrame(); self.fill(self.results,self.result)
        self.calc_result=pd.DataFrame(); self.fill(self.calc_table,self.calc_result)
        self.status.setText("Session restored. Run analysis or calculations to regenerate output.")

# ThermoForge release refinement rc1

# ThermoForge release refinement rc2
