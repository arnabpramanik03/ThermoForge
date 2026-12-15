"""Responsive wrappers and report transfer. Existing pages remain intact."""
import base64,io
from PySide6.QtWidgets import (QScrollArea,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QLabel,QMessageBox,QFrame,QLineEdit,QAbstractSpinBox,QComboBox,QFormLayout,QSizePolicy,QTabWidget)
from PySide6.QtCore import Qt
from src.ui.rc2_capture import prepare_class,build_body
from src.ui.release_report_tools import snapshot_attachments

def actual_page(window,index):return window.rc2_pages[index]

def plot_attachment(page,caption):
    # Do not fabricate a graph; capture only a currently populated canvas.
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
    for canvas in page.findChildren(FigureCanvasQTAgg):
        fig=canvas.figure
        if any(ax.has_data() for ax in fig.axes):
            buf=io.BytesIO();fig.savefig(buf,format='png',dpi=180,bbox_inches='tight')
            return [{'kind':'image','caption':caption,'data':base64.b64encode(buf.getvalue()).decode()}]
    return []

def add_to_report(window,title,body,attachments):
    report=actual_page(window,6)
    # Append; preserve existing report body, title and user-authored attachments.
    if not report.fields['Title'].text().strip():report.fields['Title'].setText(title)
    old=report.editor.toPlainText().rstrip()
    report.editor.setPlainText((old+'\n\n' if old else '')+body)
    report.attachments.extend(attachments);report.update_status()
    window.switch_page(6)

def thermal_report(window,index,title):
    p=actual_page(window,index);state=getattr(p,'_tf_rc2_snapshot',None)
    body=build_body(title,state)
    # Capture current visible graph only when available; identify its provenance separately.
    attachments=plot_attachment(p,title+' | current displayed graph (verify it corresponds to the captured calculation)')
    add_to_report(window,title+' analysis',body,attachments)

def material_report(window):
    p=actual_page(window,4)
    chosen=p.get_comparison_materials()
    if not chosen:
        one=p.get_selected_material()
        chosen=[one] if isinstance(one,dict) else []
    if not chosen:raise ValueError('Check comparison materials or select a material row first.')
    import pandas as pd
    df=pd.DataFrame(chosen)
    # Preserve available grade, values, sources and notes; do not invent missing values.
    attachments=snapshot_attachments(df,'Selected material properties (database values; verify sources and reference conditions)')
    add_to_report(window,'Material properties report',
      '# Objective\nDocument selected material database records.\n# Material data\nSee attached source records and properties. Blank entries denote unavailable values.\n# Limitations\nRepresentative data are not certified design allowables.',attachments)

def cfd_report(window,calc=False):
    p=actual_page(window,5)
    if calc:
        if not p.calc_source:raise ValueError('Run a successful calculation first.')
        title=p.calc_source; data=p.calc_result; fig=None
    else:
        if not p.report_source:raise ValueError('Run a successful analysis first.')
        title=p.report_source;data=p.result;fig=p.figure
    at=snapshot_attachments(data,title,fig)
    body='# Objective\nDocument a completed CFD post-processing operation.\n# Analysis settings\n'+title+'\n# Results\nSee attached results'+(' and plot.' if fig is not None else '.')+'\n# Limitations\nResidual targets and mesh sensitivity alone do not establish convergence or grid independence. Synthetic cases are demonstrations.'
    add_to_report(window,'CFD engineering report',body,at)

def guard(window,action):
    try:action()
    except Exception as e:QMessageBox.warning(window,'ThermoForge report',str(e))

def panelize(window):
    stack=window.pages
    pages=[stack.widget(i) for i in range(stack.count())];window.rc2_pages=pages
    if len(pages)!=8:raise RuntimeError('Unexpected page layout')
    for page in pages:stack.removeWidget(page)
    for i,page in enumerate(pages):
        shell=QWidget();layout=QVBoxLayout(shell);layout.setContentsMargins(0,0,0,0)
        if i in (1,2,3,4):
            bar=QHBoxLayout();bar.setContentsMargins(12,6,12,0)
            btn=QPushButton('Generate report');btn.setObjectName('rc2_generate_report')
            title=('','Heat Transfer','Heat Sink Analysis','Dimensionless Numbers','Material Database')[i]
            btn.clicked.connect(lambda checked=False,i=i,title=title:guard(window,lambda:material_report(window) if i==4 else thermal_report(window,i,title)))
            bar.addStretch();bar.addWidget(btn);layout.addLayout(bar)
        for form in page.findChildren(QWidget):
            ly=form.layout()
            if isinstance(ly,QFormLayout):
                ly.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
                ly.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        for typ in (QLineEdit,QComboBox,QAbstractSpinBox,QPushButton):
            for w in page.findChildren(typ):
                w.setMinimumHeight(max(30,w.minimumHeight()))
        # Full page scroll wrappers for pages that do not already supply a root scroll.
        # Existing Material and CFD internal scrolling is retained; outer scroll protects small screens.
        minsize=page.minimumSizeHint()
        page.setMinimumSize(max(680,minsize.width()),max(460,minsize.height()))
        scroll=QScrollArea();scroll.setFrameShape(QFrame.Shape.NoFrame);scroll.setWidgetResizable(True)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setWidget(page);layout.addWidget(scroll,1);stack.addWidget(shell)
    sidebar=window.findChild(QFrame,'sidebar')
    if sidebar is None:raise RuntimeError('Sidebar not found')
    container=sidebar.parentWidget().layout()
    container.removeWidget(sidebar)
    nav=QScrollArea();nav.setFrameShape(QFrame.Shape.NoFrame);nav.setWidgetResizable(True)
    nav.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    nav.setWidget(sidebar);nav.setFixedWidth(260);container.insertWidget(0,nav)
    side=sidebar.layout();toggle=QPushButton('Collapse sidebar');toggle.setObjectName('rc2_sidebar_toggle');side.insertWidget(0,toggle)
    names=[b.text() for b in window.buttons]
    labels=sidebar.findChildren(QLabel)
    short=['Home','Heat','Sink','Nu/Re','Mat','CFD','Report','About']
    def switch():
        collapsed=sidebar.width()>100
        sidebar.setFixedWidth(88 if collapsed else 245);nav.setFixedWidth(103 if collapsed else 260)
        toggle.setText('Expand' if collapsed else 'Collapse sidebar')
        for lab in labels:lab.setVisible(not collapsed)
        for n,b in enumerate(window.buttons):
            b.setToolTip(names[n]);b.setText(short[n] if collapsed else names[n])
        sidebar.setMinimumHeight(side.minimumSize().height())
    toggle.clicked.connect(switch)
    sidebar.setMinimumHeight(side.minimumSize().height())
    window.setMinimumSize(800,500)
