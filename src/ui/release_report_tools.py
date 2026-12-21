"""Pure helpers for report attachments; no mutation of existing data."""
import base64
import math
import io

def format_cell(value):
    if value is None:return ""
    try:
        if math.isnan(value):return ""
    except (TypeError,ValueError):pass
    if isinstance(value,float):return format(value,'.12g')
    return str(value)

def snapshot_attachments(frame, caption, figure=None, *, graph_warnings=None):
    if frame.empty:raise ValueError("Run an analysis first.")
    if len(frame)>500:raise ValueError("Report tables are limited to 500 rows. Export the full results separately or reduce the dataset.")
    # Split wide result tables into groups of 7 fields with an explicit row index.
    attachments=[]
    for start in range(0,len(frame.columns),7):
        part=frame.iloc[:,start:start+7]
        rows=[["Row"]+[str(c) for c in part.columns]]
        rows.extend([[str(i)]+[format_cell(v) for v in record] for i,record in enumerate(part.itertuples(index=False,name=None),1)])
        attachments.append({"kind":"table","caption":caption+(f" | columns {start+1}–{start+len(part.columns)}" if len(frame.columns)>7 else ""), "rows":rows})
    if figure is not None:
        from src.ui.publication_plot import capture_graph
        warning=capture_graph(figure,caption+" | plot",attachments)
        if warning:
            if graph_warnings is not None:graph_warnings.append(warning)
            else:
                import logging
                logging.getLogger(__name__).warning(warning)
    return attachments

def numbered_lines(body):
    n=0
    for line in body.splitlines():
        if line.startswith("# "):
            n+=1;yield "# "+str(n)+". "+line[2:]
        else:yield line

def captioned_attachments(items):
    counts={"table":0,"image":0}
    for item in items:
        kind=item["kind"]
        if kind not in counts:raise ValueError("Unknown attachment type")
        counts[kind]+=1
        yield dict(item,caption=("Table" if kind=="table" else "Figure")+f" {counts[kind]}. "+item["caption"])
