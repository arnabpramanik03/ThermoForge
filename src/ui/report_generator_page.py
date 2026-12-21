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
        for key in ['Title','Author','Department','Institution','Date']:
            w=QLineEdit(); self.fields[key]=w; f.addRow(key,w)
        self.fields['Author'].setPlaceholderText('Report author(s), not software developers')
        self.fields['Department'].setPlaceholderText('Optional department')
        self.fields['Institution'].setPlaceholderText('Optional institution or organization')
        from datetime import date
        self.fields['Date'].setText(date.today().isoformat()); l.addLayout(f)
        row=QHBoxLayout(); self.template=QComboBox(); self.template.addItems(['Engineering','Research','Technical']); row.addWidget(self.template)
        self.btn(row,'Load template',self.load_template); self.btn(row,'Open session',self.open_session); self.btn(row,'Save session',self.save_session); l.addLayout(row)
        self.tabs=QTabWidget(); self.editor=QPlainTextEdit(); self.editor.setPlaceholderText('Use # Heading for sections; enter equations and references as text.'); self.preview=QTextBrowser(); self.tabs.addTab(self.editor,'Report editor'); self.tabs.addTab(self.preview,'Preview'); l.addWidget(self.tabs,1)
        row=QHBoxLayout(); self.btn(row,'Add image / graph',self.add_image); self.btn(row,'Import CSV / Excel',self.add_table); self.btn(row,'Remove last attachment',self.remove_attachment); self.btn(row,'Refresh preview',self.refresh); l.addLayout(row)
        auto_row=QHBoxLayout()
        self.btn(auto_row,'Refresh automatic draft',self.refresh_automatic)
        self.btn(auto_row,'New report',self.new_automatic_report)
        l.addLayout(auto_row)
        self.status=QLabel('Complete an analysis to capture the report automatically'); self.status.setWordWrap(True); l.addWidget(self.status)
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
        if self.attachments:
            marker="[[TF_ATTACHMENT:"+str(len(self.attachments)-1)+"]]"
            self.attachments.pop()
            self.editor.setPlainText("\n".join(line for line in self.editor.toPlainText().splitlines() if line.strip()!=marker))
            self.update_status()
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
    def showEvent(self,event):
        super().showEvent(event)
        try:
            from src.ui.scientific_bridge import sync_report,window_for
            w=window_for(self)
            if w is not None:sync_report(self,w)
            if self.editor.toPlainText() and not getattr(self,'_tf_preview_shown',False):
                self._tf_preview_shown=True
                self.refresh()
        except Exception as exc:self.status.setText('Report refresh failed: '+str(exc))

    def refresh_automatic(self):
        from src.ui.scientific_bridge import manual_refresh
        manual_refresh(self)

    def new_automatic_report(self):
        from src.ui.scientific_bridge import new_report
        new_report(self)

    def export(self,fmt):
        from re import sub
        from PySide6.QtCore import QStandardPaths
        from .export_destination import (ExportDestinationError, remember_export_directory,
                                         suggested_directory)
        if fmt not in ('pdf','docx'):return
        if not self.fields['Title'].text().strip():
            QMessageBox.warning(self,'Export','Enter a report title or complete an analysis first.');return
        downloads=QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation)
        folder=suggested_directory(downloads)
        title=sub(r'[<>:"/\\|?*\x00-\x1f]','_',self.fields['Title'].text()).strip(' .')[:90] or 'ThermoForge_Report'
        data=self.data()
        while True:
            dialog=QFileDialog(self,'Export '+fmt.upper(),str(folder) if folder is not None else '')
            dialog.setOption(QFileDialog.Option.DontUseNativeDialog,True)
            dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
            dialog.setFileMode(QFileDialog.FileMode.AnyFile)
            dialog.setNameFilter(fmt.upper()+' (*.'+fmt+')')
            dialog.setDefaultSuffix(fmt)
            dialog.selectFile(title+'.'+fmt)
            if not dialog.exec():return
            files=dialog.selectedFiles()
            if not files:return
            path=Path(files[0])
            if path.suffix.lower()!='.'+fmt:
                if path.suffix:
                    QMessageBox.warning(self,'Export','Please use the .'+fmt+' extension.');return
                path=path.with_suffix('.'+fmt)
                if path.exists() and QMessageBox.question(self,'Overwrite?','Replace '+str(path)+'?')!=QMessageBox.StandardButton.Yes:return
            try:
                export_report(data,path)
            except ExportDestinationError as exc:
                answer=QMessageBox.question(self,'Cannot save to this location',
                    str(exc)+'\n\nExisting report files have not been replaced. '
                    'Would you like to choose another save location?',
                    QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No)
                if answer!=QMessageBox.StandardButton.Yes:return
                folder=suggested_directory(downloads,exclude=path.parent,use_last=True)
                title=path.stem
                continue
            except Exception as exc:
                QMessageBox.critical(self,'Report export failed',
                    'Unable to generate '+fmt.upper()+' report.\n'+type(exc).__name__+': '+str(exc)+
                    '\nThe existing destination report, if any, has not been replaced. '
                    'This error does not establish a Windows security block.')
                return
            saved_preference=remember_export_directory(path.parent)
            message='Report saved successfully:\n'+str(path)
            if not saved_preference:message+='\n\nThe last-used folder preference could not be saved.'
            QMessageBox.information(self,'Export',message)
            return

# ThermoForge release refinement rc1
