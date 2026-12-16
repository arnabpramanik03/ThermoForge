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

def inline_markup(value):
    out=[]
    for c in str(value):
        if c in SUB:out.append('<sub>'+SUB[c]+'</sub>')
        elif c in SUP:out.append('<super>'+SUP[c]+'</super>')
        else:out.append(html.escape(c))
    return ''.join(out)

def rows_for(a):
    rows=a['rows']
    if not rows or not rows[0] or any(len(r)!=len(rows[0]) for r in rows):raise ValueError('Invalid table rows')
    return [[str(x) for x in rows[0]]]+[[cell_text(x) for x in r] for r in rows[1:]]

def sections(body):
    n=0
    for line in body.splitlines():
        if line.startswith('# '):n+=1;yield True,f'{n}. {line[2:]}'
        elif line.strip():yield False,line

def attachments(d):
    counts={'table':0,'image':0}
    for a in d['attachments']:
        k=a['kind']
        if k not in counts:raise ValueError('Unknown attachment kind')
        counts[k]+=1
        caption=re.sub(r'^(?:Figure|Table)\s+\d+\.?\s*','',str(a['caption']),flags=re.I)
        yield k,('Figure' if k=='image' else 'Table')+f' {counts[k]}. '+caption,a

def image_bytes(a):
    from PIL import Image
    raw=base64.b64decode(a['data'],validate=True)
    with Image.open(io.BytesIO(raw)) as im:
        im.verify()
    return raw

def render_html(d):
    m=d['meta'];e=html.escape
    out=['<h1 style="color:#38bdf8">'+e(m.get('Title',''))+'</h1><p>'+e(' | '.join(m.get(k,'') for k in ('Author','Institution','Date')))+'</p>']
    for h,line in sections(d['body']):
        tag='h2' if h else 'p';out.append(f'<{tag}>'+inline_markup(line).replace('<super>','<sup>').replace('</super>','</sup>')+f'</{tag}>')
    for kind,cap,a in attachments(d):
        out.append('<h3>'+e(cap)+'</h3>')
        if kind=='image':out.append('<img width="520" src="data:image/png;base64,'+base64.b64encode(image_bytes(a)).decode()+'">')
        else:out.append('<table border="1" cellspacing="0" cellpadding="4">'+''.join('<tr>'+''.join('<td>'+e(c)+'</td>' for c in r)+'</tr>' for r in rows_for(a))+'</table>')
    return ''.join(out)

def export_report(d,path):
    path=Path(path);m=d['meta'];title=str(m.get('Title','')).strip()
    if not title:raise ValueError('Enter a report title.')
    if path.suffix.lower() not in ('.pdf','.docx'):raise ValueError('Unsupported report format')
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,name=tempfile.mkstemp(prefix='.thermoforge-',suffix=path.suffix,dir=path.parent);os.close(fd)
    try:
        (_pdf if path.suffix.lower()=='.pdf' else _word)(d,Path(name))
        os.replace(name,path)
    finally:
        if os.path.exists(name):os.unlink(name)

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
    st['Heading1'].fontName='TFReportBold';st['Heading1'].fontSize=14;st['Heading1'].leading=19;st['Heading1'].textColor=navy;st['Heading1'].spaceBefore=12
    st['Heading2'].fontName='TFReportBold';st['Heading2'].fontSize=10;st['Heading2'].leading=14;st['Heading2'].textColor=navy
    st.add(ParagraphStyle('CoverTitle',fontName='TFReportBold',fontSize=25,leading=33,textColor=navy,spaceAfter=18))
    st.add(ParagraphStyle('CoverBrand',fontName='TFReportBold',fontSize=20,leading=27,textColor=cyan,spaceAfter=10))
    st.add(ParagraphStyle('TableCell',fontName='TFReport',fontSize=8.2,leading=11,spaceAfter=0,splitLongWords=True))
    st.add(ParagraphStyle('TableHeader',parent=st['TableCell'],fontName='TFReportBold',textColor=colors.white))
    def p(t,s='BodyText'):return Paragraph(inline_markup(t),st[s])
    m=d['meta'];title=m['Title']; width=479
    band=Table([[p('THERMOFORGE  |  ENGINEERING ANALYSIS STUDIO','TableHeader')]],colWidths=[width])
    band.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),navy),('TOPPADDING',(0,0),(-1,-1),13),('BOTTOMPADDING',(0,0),(-1,-1),13)]))
    story=[band,Spacer(1,95),p('ENGINEERING REPORT','CoverBrand'),p(title,'CoverTitle')]
    meta=[[p(k,'Heading2'),p(m.get(k,''))] for k in ('Author','Institution','Date')]
    t=Table(meta,colWidths=[105,width-105]);t.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#CBD5E1')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),9)]))
    story.extend([t,Spacer(1,30),p('Generated offline • Review engineering assumptions before use.'),PageBreak()])
    for h,line in sections(d['body']):story.append(p(line,'Heading1' if h else 'BodyText'))
    for kind,cap,a in attachments(d):
        if kind=='image':
            img=Image(io.BytesIO(image_bytes(a)));scale=min(width/img.imageWidth,455/img.imageHeight,1.0)
            img.drawWidth=img.imageWidth*scale;img.drawHeight=img.imageHeight*scale
            story.append(KeepTogether([Spacer(1,10),img,p(cap,'Heading2')]))
        else:
            rows=rows_for(a);n=len(rows[0])
            if n>8:raise ValueError('At most eight columns per report table; split wide data into tables.')
            table=LongTable([[p(c,'TableHeader' if i==0 else 'TableCell') for c in row] for i,row in enumerate(rows)],colWidths=[width/n]*n,repeatRows=1)
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),navy),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#EFF6FF')]),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#CBD5E1')),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
            cap_p=p(cap,'Heading2');cap_p.keepWithNext=True;story.extend([cap_p,table,Spacer(1,8)])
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
    doc=Document(str(__import__("pathlib").Path(__file__).resolve().parents[2] / "data" / "report_template.docx")); sec=doc.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297);sec.left_margin=sec.right_margin=Mm(20)
    sec.top_margin=sec.bottom_margin=Mm(20)
    normal=doc.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10.5)
    for name in ['Title','Heading 1','Heading 2']:doc.styles[name].font.color.rgb=RGBColor.from_string('173554')
    m=d['meta'];doc.core_properties.title=m['Title'];doc.core_properties.author=m.get('Author','')
    sec.header.paragraphs[0].text='ThermoForge | Engineering Analysis Studio'
    f=sec.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;f.text='ThermoForge | Page ';field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
    def runs(p,text):
        # Preserve Unicode maths, explicitly format supported superscripts and subscripts.
        for v in re.findall(r'[₀-₉₊₋₌₍₎]+|[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾]+|[^₀-₉₊₋₌₍₎⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾]+',str(text)):
            if all(c in SUB for c in v):p.add_run(''.join(SUB[c] for c in v)).font.subscript=True
            elif all(c in SUP for c in v):p.add_run(''.join(SUP[c] for c in v)).font.superscript=True
            else:p.add_run(v)
    doc.add_heading('THERMOFORGE',0);doc.add_paragraph('ENGINEERING ANALYSIS STUDIO')
    p=doc.add_heading(m['Title'],1);p.paragraph_format.space_before=Pt(65);p.paragraph_format.space_after=Pt(25)
    for k in ('Author','Institution','Date'):
        p=doc.add_paragraph();p.add_run(k+': ').bold=True;runs(p,m.get(k,''))
    doc.add_paragraph('Generated offline • Review engineering assumptions before use.');doc.add_page_break()
    for h,line in sections(d['body']):
        p=doc.add_heading('',1) if h else doc.add_paragraph();runs(p,line)
    for kind,cap,a in attachments(d):
        if kind=='image':
            raw=image_bytes(a)
            with Image.open(io.BytesIO(raw)) as im:w=min(6.5,6.0*im.width/im.height)
            p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True;p.add_run().add_picture(io.BytesIO(raw),width=Inches(w))
            p=doc.add_paragraph(cap,style='Caption');p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        else:
            p=doc.add_heading(cap,2);p.paragraph_format.keep_with_next=True
            rows=rows_for(a);t=doc.add_table(rows=0,cols=len(rows[0]));t.style='Light Shading Accent 1'
            for i,r in enumerate(rows):
                row=t.add_row()
                if i==0:row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
                for c,val in zip(row.cells,r):runs(c.paragraphs[0],val)
    doc.save(path)

# ThermoForge release refinement rc2
