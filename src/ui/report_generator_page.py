import json, base64, csv, io
from pathlib import Path
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QLineEdit,QComboBox,QPlainTextEdit,QTextBrowser,QFileDialog,QMessageBox,QFormLayout,QTabWidget)
from .report_backend import render_html, export_report

class ReportGeneratorPage(QWidget):
    def __init__(self):
        super().__init__(); self.attachments=[]
        l=QVBoxLayout(self); l.setContentsMargins(24,20,24,20)
        title=QLabel('Report Generator'); title.setStyleSheet('font-size:30px;color:#38BDF8;font-weight:bold'); l.addWidget(title)
        l.addWidget(QLabel('Engineering documentation | PDF and editable Word'))
        self.setStyleSheet('QPushButton {background:#173554;color:#E2E8F0;padding:8px;border-radius:5px;} QLineEdit,QPlainTextEdit,QComboBox {background:#162033;border:1px solid #334155;padding:5px;} QTabBar::tab {background:#162033;padding:9px;} QTabBar::tab:selected {background:#173554;color:#38BDF8;}')
        f=QFormLayout(); self.fields={}
        for key in ['Title','Author','Institution','Date']:
            w=QLineEdit(); self.fields[key]=w; f.addRow(key,w)
        from datetime import date
        self.fields['Date'].setText(date.today().isoformat()); l.addLayout(f)
        row=QHBoxLayout(); self.template=QComboBox(); self.template.addItems(['Engineering','Research','Technical']); row.addWidget(self.template)
        self.btn(row,'Load template',self.load_template); self.btn(row,'Open session',self.open_session); self.btn(row,'Save session',self.save_session); l.addLayout(row)
        self.tabs=QTabWidget(); self.editor=QPlainTextEdit(); self.editor.setPlaceholderText('Use # Heading for sections; enter equations and references as text.'); self.preview=QTextBrowser(); self.tabs.addTab(self.editor,'Report editor'); self.tabs.addTab(self.preview,'Preview'); l.addWidget(self.tabs,1)
        row=QHBoxLayout(); self.btn(row,'Add image / graph',self.add_image); self.btn(row,'Import CSV / Excel',self.add_table); self.btn(row,'Remove last attachment',self.remove_attachment); self.btn(row,'Refresh preview',self.refresh); l.addLayout(row)
        self.status=QLabel('No attachments'); l.addWidget(self.status)
        row=QHBoxLayout(); self.btn(row,'Export PDF',lambda:self.export('pdf')); self.btn(row,'Export Word',lambda:self.export('docx')); l.addLayout(row)
    def btn(self,row,name,fn):
        b=QPushButton(name); b.clicked.connect(fn); row.addWidget(b)
    def data(self): return {'meta':{k:v.text() for k,v in self.fields.items()},'body':self.editor.toPlainText(),'attachments':self.attachments}
    def load_template(self):
        if self.editor.toPlainText() and QMessageBox.question(self,'Replace text?','Replace current report text?')!=QMessageBox.StandardButton.Yes:return
        sections={'Engineering':['Objective','Input parameters','Governing equations','Calculations','Results','Conclusion','References'],'Research':['Abstract','Introduction','Methodology','Validation','Results and discussion','Conclusion','References'],'Technical':['Executive summary','Scope','Method','Findings','Recommendations','Appendix','References']}
        self.editor.setPlainText('\n\n'.join('# '+x+'\n' for x in sections[self.template.currentText()]))
    def accept_cfd_snapshot(self,attachments):
        self.attachments.extend(attachments)
        self.update_status()
        self.status.setText(f"{len(self.attachments)} attachments | CFD snapshot added. Export when ready.")
    def update_status(self): self.status.setText(f'{len(self.attachments)} attachments (appended in insertion order)')
    def add_image(self):
        p,_=QFileDialog.getOpenFileName(self,'Image','','Images (*.png *.jpg *.jpeg *.tif *.tiff *.webp)')
        if not p:return
        try:
            from PIL import Image
            with Image.open(p) as im:
                im.thumbnail((2400,2400)); out=io.BytesIO(); im.convert('RGB').save(out,format='PNG')
            self.attachments.append({'kind':'image','caption':Path(p).stem,'data':base64.b64encode(out.getvalue()).decode()}); self.update_status()
        except Exception as e: QMessageBox.critical(self,'Image error',str(e))
    def add_table(self):
        p,_=QFileDialog.getOpenFileName(self,'Import exported results','','Tables (*.csv *.xlsx)')
        if not p:return
        try:
            import pandas as pd
            df=pd.read_csv(p) if p.lower().endswith('.csv') else pd.read_excel(p)
            if len(df)>500 or len(df.columns)>8: raise ValueError('Select a table with at most 500 rows and 8 columns for readable reports.')
            self.attachments.append({'kind':'table','caption':Path(p).stem,'rows':[[str(x) for x in df.columns]]+df.fillna('').astype(str).values.tolist()}); self.update_status()
        except Exception as e: QMessageBox.critical(self,'Import error',str(e))
    def remove_attachment(self):
        if self.attachments:self.attachments.pop(); self.update_status()
    def refresh(self): self.preview.setHtml(render_html(self.data())); self.tabs.setCurrentWidget(self.preview)
    def save_session(self):
        p,_=QFileDialog.getSaveFileName(self,'Save report','','Report session (*.json)')
        if p:
            try: Path(p if p.endswith('.json') else p+'.json').write_text(json.dumps(self.data(),ensure_ascii=False),encoding='utf-8')
            except Exception as e: QMessageBox.critical(self,'Save error',str(e))
    def open_session(self):
        p,_=QFileDialog.getOpenFileName(self,'Open report','','Report session (*.json)')
        if p:
            try:
                d=json.loads(Path(p).read_text(encoding='utf-8')); render_html(d)
                for k,w in self.fields.items():w.setText(str(d['meta'].get(k,'')))
                self.editor.setPlainText(d['body']); self.attachments=d['attachments']; self.update_status()
            except Exception as e: QMessageBox.critical(self,'Open error',str(e))
    def export(self,fmt):
        p,_=QFileDialog.getSaveFileName(self,'Export report','report.'+fmt,fmt.upper()+' (*.'+fmt+')')
        if p:
            try: export_report(self.data(),Path(p if p.lower().endswith('.'+fmt) else p+'.'+fmt)); QMessageBox.information(self,'Export','Report saved.')
            except Exception as e: QMessageBox.critical(self,'Export error',str(e))

# ThermoForge release refinement rc1
