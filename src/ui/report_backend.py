"""Report renderer v2. Compatible with existing {"meta","body","attachments"} sessions."""
import base64,html,io,math,os,re,tempfile
from pathlib import Path

SUB=dict(zip("₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎","0123456789+-=()"))
SUP=dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾","0123456789+-=()"))
NUMBER=re.compile(r"^[+-]?(?:\d+\.\d*|\.\d+|\d+[eE][+-]?\d+|\d+\.\d*[eE][+-]?\d+)$")

def cell_text(value):
    s=str(value) if value is not None else ""
    if not s.strip() or s.strip().lower() in ('nan','none','<na>'):return '—'
    if NUMBER.fullmatch(s.strip()):
        try:
            v=float(s)
            if math.isfinite(v):return format(v,'.7g')
        except ValueError:pass
    return s

SCI=re.compile(r'(?<![\w.])([+-]?(?:\d+(?:\.\d*)?|\.\d+))[eE]([+-]?\d+)(?![\w.])')
NOTATION={'Ac':'A_{c}','Lc':'L_{c}','Ab':'A_{b}','Qtotal':'Q_{total}','Atotal':'A_{total}','ηoverall':'η_{overall}','Cp':'C_{p}','Ts':'T_{s}','Tb':'T_{b}','Pin':'p_{in}','Pout':'p_{out}','φi':'φ_{i}','φprev':'φ_{prev}','log10':'log_{10}'}
def math_text(t):
    for old,new in (('kAc','k A_{c}'),('mLc','m L_{c}'),('NAc','N A_{c}'),('ηoverall Atotal','η_{overall} A_{total}'),('P Lc','P L_{c}'),('μCp','μ C_{p}'),('ρCp','ρ C_{p}'),('VCp','V C_{p}')):
        t=t.replace(old,new)
    return re.sub(r"(?<!\w)(?:"+"|".join(map(re.escape,NOTATION))+r")(?!\w)",lambda m:NOTATION[m.group()],t)
def math_runs(value):
    value=SCI.sub(lambda m:m.group(1)+'\u00a0×\u00a010^{'+str(int(m.group(2)))+'}',str(value))
    token=re.compile(r'(_|\^)\{([^{}]+)\}|([₀-₉₊₋₌₍₎]+)|([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾]+)')
    pos=0
    for m in token.finditer(value):
        if m.start()>pos:yield 'normal',value[pos:m.start()]
        if m[1]:yield ('sub' if m[1]=='_' else 'super'),m[2]
        elif m[3]:yield 'sub',''.join(SUB[c] for c in m[3])
        else:yield 'super',''.join(SUP[c] for c in m[4])
        pos=m.end()
    if pos<len(value):yield 'normal',value[pos:]
def inline_markup(value):
    return ''.join(html.escape(t) if k=='normal' else f'<{k}>'+html.escape(t)+f'</{k}>' for k,t in math_runs(value))

def rows_for(a):
    rows=a['rows']
    if not rows or not rows[0] or any(len(r)!=len(rows[0]) for r in rows):raise ValueError('Invalid table rows')
    return [[str(x) for x in rows[0]]]+[[cell_text(x) for x in r] for r in rows[1:]]

def sections(body):
    n=0
    for line in body.splitlines():
        if line.startswith('# '):n+=1;yield True,f'{n}. {line[2:]}'
        elif line.strip():yield False,line

def content(d):
    """Yield inline attachment references and text; legacy attachments append once."""
    counts={'table':0,'image':0}; seen=set(); n=0; eq=0
    def item(i):
        a=d['attachments'][i];k=a['kind']
        if k not in counts:raise ValueError('Unknown attachment kind')
        counts[k]+=1
        caption=re.sub(r'^(?:Figure|Table)\s+\d+\.?\s*','',str(a['caption']),flags=re.I)
        return k,('Figure' if k=='image' else 'Table')+f' {counts[k]}. '+caption,a
    # Empty headings from older manual templates are not rendered.
    lines=[l for l in d['body'].splitlines() if l.strip()]
    for pos,line in enumerate(lines):
        match=re.fullmatch(r'\[\[TF_ATTACHMENT:(\d+)\]\]',line.strip())
        if match:
            i=int(match.group(1))
            if i>=len(d['attachments']):raise ValueError('Missing report attachment')
            if i not in seen:seen.add(i);yield item(i)
        elif line.startswith('# '):
            if pos+1==len(lines) or lines[pos+1].startswith('# '):continue
            n+=1;yield 'heading',f'{n}. {line[2:]}',None
        elif line.startswith('Equation: '):
            eq+=1;yield 'equation',math_text(line[10:])+f'    ({eq})',None
        else:yield 'paragraph',line,None
    for i in range(len(d['attachments'])):
        if i not in seen:yield item(i)

def image_bytes(a):
    from PIL import Image
    raw=base64.b64decode(a['data'],validate=True)
    with Image.open(io.BytesIO(raw)) as im:
        im.verify()
    return raw

def render_html(d):
    m=d['meta'];e=html.escape
    out=['<h1 style="color:#38bdf8">'+e(m.get('Title',''))+'</h1><p>'+e(' | '.join(m.get(k,'') for k in ('Author','Department','Institution','Date') if m.get(k,'').strip()))+'</p>']
    for kind,cap,a in content(d):
        if kind in ('heading','paragraph','equation'):
            tag='h2' if kind=='heading' else 'p';out.append(f'<{tag}>'+inline_markup(cap).replace('<super>','<sup>').replace('</super>','</sup>')+f'</{tag}>');continue
        out.append('<h3>'+e(cap)+'</h3>')
        if kind=='image':out.append('<img width="520" src="data:image/png;base64,'+base64.b64encode(image_bytes(a)).decode()+'">')
        else:out.append('<table border="1" cellspacing="0" cellpadding="4">'+''.join('<tr>'+''.join('<td>'+inline_markup(c).replace('<super>','<sup>').replace('</super>','</sup>')+'</td>' for c in r)+'</tr>' for r in rows_for(a))+'</table>')
    return ''.join(out)

def export_report(d,path):
    from .export_destination import (create_checked_temp, cleanup_temp,
                                     ExportDestinationError, is_output_error)
    path=Path(path);m=d['meta'];title=str(m.get('Title','')).strip()
    if not title:raise ValueError('Enter a report title.')
    if path.suffix.lower() not in ('.pdf','.docx'):raise ValueError('Unsupported report format')
    temp=create_checked_temp(path)
    try:
        try:
            (_pdf if path.suffix.lower()=='.pdf' else _word)(d,temp)
        except OSError as exc:
            # Missing inputs (template, fonts, assets) are renderer failures,
            # unless the error names the output or that output has disappeared.
            if is_output_error(exc,temp) or not temp.exists():
                raise ExportDestinationError(path,"Writing temporary report",exc,
                    missing_temp=not temp.exists() and isinstance(exc,FileNotFoundError)) from exc
            raise
        try:
            size=temp.stat().st_size
        except OSError as exc:
            raise ExportDestinationError(path,"Verifying temporary report",exc,
                missing_temp=isinstance(exc,FileNotFoundError)) from exc
        if size<100:raise IOError('The exporter produced an empty or incomplete file.')
        try:
            os.replace(temp,path)
        except OSError as exc:
            raise ExportDestinationError(path,"Finalizing report",exc,
                missing_temp=isinstance(exc,FileNotFoundError) and not temp.exists()) from exc
    finally:
        cleanup_temp(temp)

def column_widths(rows,width):
    n=len(rows[0])
    weights=[max(8,min(52,max(len(str(r[i])) for r in rows)))**0.6 for i in range(n)]
    floor=min(42,width/(2*n))
    remaining=width-n*floor
    return [floor+remaining*w/sum(weights) for w in weights]

def _pdf(d,path):
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,LongTable,TableStyle,PageBreak,KeepTogether,Table
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import matplotlib
    fonts=Path(matplotlib.get_data_path())/'fonts'/'ttf'
    pdfmetrics.registerFont(TTFont('TFReport',str(fonts/'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont('TFReportBold',str(fonts/'DejaVuSans-Bold.ttf')))
    navy=colors.HexColor('#173554');cyan=colors.HexColor('#078299');muted=colors.HexColor('#475569')
    st=getSampleStyleSheet()
    for s in st.byName.values():s.fontName='TFReport';s.fontSize=10;s.leading=15;s.spaceAfter=5
    st['Heading1'].fontName='TFReportBold';st['Heading1'].fontSize=13;st['Heading1'].leading=17;st['Heading1'].textColor=navy;st['Heading1'].spaceBefore=9;st['Heading1'].keepWithNext=True
    st['Heading2'].fontName='TFReportBold';st['Heading2'].fontSize=9;st['Heading2'].leading=12;st['Heading2'].textColor=navy;st['Heading2'].keepWithNext=False
    st.add(ParagraphStyle('CoverTitle',fontName='TFReportBold',fontSize=25,leading=33,textColor=navy,spaceAfter=18))
    st.add(ParagraphStyle('CoverBrand',fontName='TFReportBold',fontSize=20,leading=27,textColor=cyan,spaceAfter=10))
    st.add(ParagraphStyle('TableCell',fontName='TFReport',fontSize=8,leading=10,spaceAfter=0,splitLongWords=True))
    st.add(ParagraphStyle('NumericCell',parent=st['TableCell'],fontSize=7.5,splitLongWords=False,alignment=2))
    st.add(ParagraphStyle('Equation',parent=st['BodyText'],fontSize=10,leading=14,alignment=1,spaceBefore=3,spaceAfter=5))
    st.add(ParagraphStyle('TableHeader',parent=st['TableCell'],fontName='TFReportBold',textColor=colors.white))
    def p(t,s='BodyText'):return Paragraph(inline_markup(t),st[s])
    m=d['meta'];title=m['Title']; width=A4[0]-116-12
    band=Table([[p('THERMOFORGE  |  ENGINEERING ANALYSIS STUDIO','TableHeader')]],colWidths=[width])
    band.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),navy),('TOPPADDING',(0,0),(-1,-1),13),('BOTTOMPADDING',(0,0),(-1,-1),13)]))
    story=[band,Spacer(1,12),p(title,'CoverTitle')]
    meta=[[p(k,'Heading2'),p(m.get(k,''))] for k in ('Author','Department','Institution','Date') if m.get(k,'').strip()] or [[p('Report','Heading2'),p('Engineering analysis')]]
    t=Table(meta,colWidths=[105,width-105]);t.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#CBD5E1')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),9)]))
    story.extend([t,Spacer(1,8),p('Generated offline • Review engineering assumptions before use.'),Spacer(1,8)])
    for kind,cap,a in content(d):
        if kind in ('heading','paragraph','equation'):story.append(p(cap,'Heading1' if kind=='heading' else 'Equation' if kind=='equation' else 'BodyText'));continue
        if kind=='image':
            img=Image(io.BytesIO(image_bytes(a)));scale=min((width-12)/img.imageWidth,390/img.imageHeight,1.0)
            img.drawWidth=img.imageWidth*scale;img.drawHeight=img.imageHeight*scale
            # A single bounded table row is indivisible and does not inherit a
            # heading's keepWithNext flag. This avoids cascading keep groups.
            caption=p(cap,'Heading2')
            block=Table([[[img,caption]]],colWidths=[width])
            block.setStyle(TableStyle([('ALIGN',(0,0),(-1,-1),'CENTER'),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
            story.append(block)
        else:
            rows=rows_for(a);n=len(rows[0])
            if n>8:raise ValueError('At most eight columns per report table; split wide data into tables.')
            # Caption is part of the split table, not a KeepTogether chain.
            # Numeric columns use compact nonbreaking formatted values.
            cells=[[p(c,'TableHeader' if i==0 else 'TableCell') for c in row] for i,row in enumerate(rows)]
            widths=column_widths(rows,width)
            for i,row in enumerate(rows[1:],1):
                for j,c in enumerate(row):
                    if NUMBER.fullmatch(c.strip()):
                        q=p(c,'NumericCell')
                        if q.minWidth()<=widths[j]-8:cells[i][j]=q
                        else:
                            small=ParagraphStyle('FitNumeric',parent=st['NumericCell'],fontSize=6.5,leading=9)
                            q=Paragraph(inline_markup(c),small)
                            if q.minWidth()<=widths[j]-8:cells[i][j]=q
            table=LongTable([[p(cap,'Heading2')]+['']*(n-1)]+cells,colWidths=widths,repeatRows=2,splitInRow=1)
            table.setStyle(TableStyle([('SPAN',(0,0),(-1,0)),('BACKGROUND',(0,1),(-1,1),navy),('ROWBACKGROUNDS',(0,2),(-1,-1),[colors.white,colors.HexColor('#EFF6FF')]),('GRID',(0,1),(-1,-1),.3,colors.HexColor('#CBD5E1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),3),('BOTTOMPADDING',(0,0),(-1,-1),3)]))
            story.append(table)
    def footer(c,doc):
        c.setFont('TFReport',8);c.setFillColor(muted);c.drawString(58,814,'ThermoForge | Engineering Analysis Studio');c.drawRightString(537,29,f'Page {doc.page}');c.setStrokeColor(colors.HexColor('#CBD5E1'));c.line(58,805,537,805);c.line(58,43,537,43)
    SimpleDocTemplate(str(path),pagesize=A4,leftMargin=58,rightMargin=58,topMargin=55,bottomMargin=55,title=title,author=m.get('Author','')).build(story,onFirstPage=footer,onLaterPages=footer)

def _word(d,path):
    from docx import Document
    from docx.shared import Mm,Inches,Pt,RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from PIL import Image
    doc=Document(str(__import__("pathlib").Path(__file__).resolve().parents[2] / "data" / "report_template.docx")); sec=doc.sections[0];
    for child in list(doc.element.body):
        if child.tag!=qn('w:sectPr'):doc.element.body.remove(child)
    sec.page_width=Mm(210);sec.page_height=Mm(297);sec.left_margin=sec.right_margin=Mm(20)
    sec.top_margin=sec.bottom_margin=Mm(20)
    normal=doc.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10.5)
    for name in ['Title','Heading 1','Heading 2']:doc.styles[name].font.color.rgb=RGBColor.from_string('173554')
    m=d['meta'];doc.core_properties.title=m['Title'];doc.core_properties.author=m.get('Author','')
    sec.header.paragraphs[0].text='ThermoForge | Engineering Analysis Studio'
    f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;f.text='ThermoForge | Page ';field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
    def runs(p,text):
        # Preserve Unicode maths, explicitly format supported superscripts and subscripts.
        for kind,v in math_runs(text):
            run=p.add_run(v)
            if kind=='sub':run.font.subscript=True
            elif kind=='super':run.font.superscript=True
    doc.add_heading('THERMOFORGE',0);doc.add_paragraph('ENGINEERING ANALYSIS STUDIO')
    p=doc.add_heading(m['Title'],1);p.paragraph_format.space_before=Pt(6);p.paragraph_format.space_after=Pt(8)
    for k in ('Author','Department','Institution','Date'):
        if not m.get(k,'').strip():continue
        p=doc.add_paragraph();p.add_run(k+': ').bold=True;runs(p,m.get(k,''))
    doc.add_paragraph('Generated offline • Review engineering assumptions before use.')
    for kind,cap,a in content(d):
        if kind in ('heading','paragraph','equation'):
            p=doc.add_heading('',1) if kind=='heading' else doc.add_paragraph();runs(p,cap)
            if kind=='equation':p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            continue
        if kind=='image':
            raw=image_bytes(a)
            with Image.open(io.BytesIO(raw)) as im:w=min(6.5,5.4*im.width/im.height)
            p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True;p.add_run().add_picture(io.BytesIO(raw),width=Inches(w))
            p=doc.add_paragraph(cap,style='Caption');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        else:
            p=doc.add_heading(cap,2);p.paragraph_format.keep_with_next=True
            rows=rows_for(a);t=doc.add_table(rows=0,cols=len(rows[0]));t.style='Light Shading Accent 1';t.autofit=False
            widths=column_widths(rows,170)
            for col,wid in zip(t.columns,widths):col.width=Mm(wid)
            for i,r in enumerate(rows):
                row=t.add_row()
                if i==0:row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
                for col,(c,val) in enumerate(zip(row.cells,r)):
                    c.width=Mm(widths[col]);runs(c.paragraphs[0],val)
                    c.paragraphs[0].paragraph_format.space_after=Pt(2)
                    c.paragraphs[0].paragraph_format.space_before=Pt(0)
                    for run in c.paragraphs[0].runs:run.font.size=Pt(8)
    doc.save(path)

# ThermoForge release refinement rc2
