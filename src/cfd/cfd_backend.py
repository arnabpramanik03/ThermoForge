"""ThermoForge CFD post-processing; SI units for calculators."""
import csv
import io
import json
import math
import re
from pathlib import Path
import numpy as np
import pandas as pd

VERSION = 1
MAX_BYTES = 50 * 1024 * 1024

def clean(df):
    df = df.copy().dropna(how="all").reset_index(drop=True)
    if not len(df) or not len(df.columns):
        raise ValueError("No data rows found")
    names = []
    for i, col in enumerate(df.columns):
        base = str(col).strip() or f"Column {i+1}"
        name = base
        n = 2
        while name in names:
            name = f"{base} ({n})"
            n += 1
        names.append(name)
    df.columns = names
    return df

def import_data(path):
    """Return a mapping of series/sheet names to frames; no evaluation of input."""
    p = Path(path)
    if p.stat().st_size > MAX_BYTES:
        raise ValueError("File exceeds 50 MiB import limit")
    if p.suffix.lower() == ".xlsx":
        sheets = pd.read_excel(p, sheet_name=None, engine="openpyxl")
        return {str(k): clean(v) for k,v in sheets.items() if not v.empty}
    raw = p.read_bytes()
    try:
        txt = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        txt = raw.decode("cp1252")
    if '(xy/key/label' in txt:
        labels = re.search(r'\(labels\s+"([^"]+)"\s+"([^"]+)"\)',txt)
        x,y = labels.groups() if labels else ("Position", "Value")
        blocks = re.split(r'\(\(xy/key/label\s+"([^"]+)"\s*\)',txt)
        out = {}
        for i in range(1,len(blocks),2):
            rows = []
            for line in blocks[i+1].splitlines():
                fields = line.strip().strip("()").split()
                if len(fields) == 2:
                    try: rows.append([float(v) for v in fields])
                    except ValueError: pass
            if rows:
                out[f"{blocks[i]} [{i//2+1}]"] = clean(pd.DataFrame(rows,columns=[x,y]))
        if out: return out
        raise ValueError("No valid Fluent XY series")
    lines = [l.strip() for l in txt.splitlines() if l.strip() and not l.lstrip().startswith(("#",";"))]
    if not lines: raise ValueError("Empty input")
    # Fluent console residual logs may repeat the iter header.
    header = next((i for i,l in enumerate(lines) if re.match(r'(?i)^iter\s+continuity\b',l)),None)
    if header is not None:
        cols = lines[header].split()
        # Fluent appends time/iter and remaining-iteration counters; keep physical residual columns.
        if "time/iter" in cols: cols = cols[:cols.index("time/iter")]
        rows = []
        for line in lines[header+1:]:
            parts = line.split()
            if len(parts) >= len(cols):
                try: rows.append([float(v) for v in parts[:len(cols)]])
                except ValueError: pass
        if rows: return {p.stem:clean(pd.DataFrame(rows,columns=cols))}
        raise ValueError("Residual header found but no numeric iterations")
    # Quoted CSV and TSV are handled by pandas. Whitespace tables support numeric headers via generated names.
    sample = "\n".join(lines[:12])
    try: sep = csv.Sniffer().sniff(sample, delimiters=",\t;").delimiter
    except csv.Error: sep = r"\s+"
    first = re.split(sep,lines[0]) if sep==r"\s+" else next(csv.reader([lines[0]],delimiter=sep))
    try:
        [float(v) for v in first]
        hdr = None
    except ValueError: hdr = 0
    df = pd.read_csv(io.StringIO("\n".join(lines)),sep=sep,header=hdr,engine="python",on_bad_lines="error")
    if hdr is None: df.columns = [f"Column {i+1}" for i in range(len(df.columns))]
    return {p.stem:clean(df)}

def numeric(df,col):
    if col not in df: raise ValueError(f"Missing column: {col}")
    return pd.to_numeric(df[col],errors="coerce").replace([np.inf,-np.inf],np.nan)

def paired(df,x,y):
    a = pd.DataFrame({"x":numeric(df,x),"y":numeric(df,y)}).dropna()
    if a.empty: raise ValueError(f"No finite pairs for {x} / {y}")
    return a

def statistics(df):
    out=[]
    for col in df.columns:
        s=numeric(df,col).dropna()
        if len(s):
            out.append({"Column":col,"Count":len(s),"Missing/non-numeric":len(df)-len(s),"Mean":s.mean(),
                       "Std (sample)":s.std(),"Min":s.min(),"Median":s.median(),"Max":s.max(),"RMS":np.sqrt(np.mean(s**2))})
    return pd.DataFrame(out)

def residuals(df,x,ys,target):
    if not math.isfinite(target) or target<=0: raise ValueError("Residual target must be positive")
    out=[]
    for y in ys:
        a=paired(df,x,y)
        if (a.y<0).any(): raise ValueError(f"Negative residual in {y}")
        initial,final=a.y.iloc[[0,-1]]
        out.append({"Series":y,"Samples":len(a),"Initial":initial,"Final":final,
                    "Reduction (decades)":math.log10(initial/final) if initial>0 and final>0 else np.nan,
                    "Final <= target":bool(final<=target)})
    return pd.DataFrame(out)

def mesh_independence(df,x,y):
    a=paired(df,x,y).sort_values("x")
    if len(a)<2 or (a.x<=0).any() or a.x.duplicated().any():
        raise ValueError("Need at least two distinct positive mesh counts")
    prev=a.y.shift()
    pct=(100*(a.y-prev).abs()/prev.abs()).where(prev!=0)
    return pd.DataFrame({"Cells/elements":a.x,"Quantity":a.y,"Successive absolute change":(a.y-prev).abs(),
                         "Successive change (%)":pct}).reset_index(drop=True)

def validation(df,ref,sim):
    a=paired(df,ref,sim)
    err=a.y-a.x
    result=pd.DataFrame({"Reference":a.x,"Simulation":a.y,"Signed error":err,"Absolute error":err.abs(),
                         "Absolute error (%)":(100*err.abs()/a.x.abs()).where(a.x!=0)})
    summary=pd.DataFrame([{"Pairs":len(a),"Bias":err.mean(),"MAE":err.abs().mean(),
                           "RMSE":np.sqrt(np.mean(err**2)),"MAPE (%)":result["Absolute error (%)"].mean(),
                           "Nonzero reference count":int((a.x!=0).sum())}])
    return result,summary

def compare(datasets,x,y):
    rows=[]
    for name,df in datasets.items():
        try: a=paired(df,x,y)
        except ValueError: continue
        rows.append({"Case":name,"Pairs":len(a),"Mean":a.y.mean(),"Minimum":a.y.min(),"Maximum":a.y.max(),
                     "First":a.y.iloc[0],"Last":a.y.iloc[-1]})
    return pd.DataFrame(rows)

def calculate(values):
    v={k:float(z) for k,z in values.items() if str(z).strip()}
    if not all(math.isfinite(z) for z in v.values()): raise ValueError("Inputs must be finite")
    positive={"Q","A","L","rho","mu","k","cp"}
    for k in positive & v.keys():
        if v[k]<=0: raise ValueError(f"{k} must be positive")
    if "V" in v and v["V"]<0: raise ValueError("V must be nonnegative")
    for k in ("Ts","Tb"):
        if k in v and v[k]<-273.15: raise ValueError("Temperature below absolute zero")
    out=[]
    def add(name,unit,keys,fn):
        if set(keys)<=v.keys(): out.append((name,fn(),unit))
    if {"Ts","Tb"}<=v.keys(): v["dT"]=v["Ts"]-v["Tb"]
    add("Temperature difference","K",["dT"],lambda:v["dT"])
    add("Thermal resistance (signed)","K/W",["dT","Q"],lambda:v["dT"]/v["Q"])
    add("Heat flux","W/m²",["Q","A"],lambda:v["Q"]/v["A"])
    if {"Q","A","dT"}<=v.keys() and v["dT"]>0:
        v["h"]=v["Q"]/(v["A"]*v["dT"]); out.append(("Effective convection coefficient",v["h"],"W/(m² K)"))
    add("Reynolds number","1",["rho","V","L","mu"],lambda:v["rho"]*v["V"]*v["L"]/v["mu"])
    add("Prandtl number","1",["cp","mu","k"],lambda:v["cp"]*v["mu"]/v["k"])
    add("Nusselt number","1",["h","L","k"],lambda:v["h"]*v["L"]/v["k"])
    add("Thermal diffusivity","m²/s",["k","rho","cp"],lambda:v["k"]/(v["rho"]*v["cp"]))
    add("Péclet number","1",["rho","V","L","cp","k"],lambda:v["rho"]*v["V"]*v["L"]*v["cp"]/v["k"])
    add("Pressure drop (in − out)","Pa",["Pin","Pout"],lambda:v["Pin"]-v["Pout"])
    add("Dynamic pressure","Pa",["rho","V"],lambda:.5*v["rho"]*v["V"]**2)
    if not out: raise ValueError("Enter a complete set of inputs for at least one calculation")
    return pd.DataFrame(out,columns=["Quantity","Value","Unit"])

def safe_export(df,path):
    p=Path(path)
    # Prevent imported text from becoming active formulas in spreadsheet applications.
    def safe(x):
        return "'"+x if isinstance(x,str) and x.lstrip().startswith(("=","+","-","@")) else x
    df=df.copy()
    df.columns=[safe(str(c)) for c in df.columns]
    for c in df.columns: df[c]=df[c].map(safe)
    if p.suffix.lower()==".xlsx": df.to_excel(p,index=False,engine="openpyxl")
    elif p.suffix.lower()==".csv": df.to_csv(p,index=False,encoding="utf-8-sig")
    else: raise ValueError("Choose .csv or .xlsx")

def save_session(path,datasets,settings):
    data={"version":VERSION,"settings":settings,"datasets":[{"name":n,"data":json.loads(d.to_json(orient="split",date_format="iso",double_precision=15))} for n,d in datasets.items()]}
    txt=json.dumps(data,ensure_ascii=False,allow_nan=False)
    if len(txt.encode("utf-8"))>MAX_BYTES: raise ValueError("Session exceeds 50 MiB")
    p=Path(path); tmp=p.with_name(p.name+".tmp")
    tmp.write_text(txt,encoding="utf-8"); tmp.replace(p)

def load_session(path):
    p=Path(path)
    if p.stat().st_size>MAX_BYTES: raise ValueError("Session exceeds 50 MiB")
    obj=json.loads(p.read_text(encoding="utf-8"))
    if obj.get("version")!=VERSION or not isinstance(obj.get("datasets"),list): raise ValueError("Unsupported session")
    datasets={}
    for entry in obj["datasets"]:
        name=entry["name"]; data=entry["data"]
        if not isinstance(name,str) or name in datasets: raise ValueError("Invalid or duplicate dataset name")
        datasets[name]=clean(pd.DataFrame(data["data"],columns=data["columns"]))
    settings=obj.get("settings",{})
    if not isinstance(settings,dict): raise ValueError("Invalid settings")
    return datasets,settings

def samples():
    it=np.arange(1,101)
    return {
        "DEMO residuals (synthetic)":pd.DataFrame({"Iteration":it,"Continuity":10**(-it/25),"Energy":10**(-it/15)}),
        "DEMO mesh (synthetic)":pd.DataFrame({"Elements":[20000,50000,100000,180000],"Temperature (K)":[301.2,298.3,297.6,297.5]}),
        "DEMO benchmark (synthetic)":pd.DataFrame({"Reference (K)":[300,305,310],"Simulation (K)":[301,304,309]}),
        "DEMO Case A (synthetic)":pd.DataFrame({"Velocity (m/s)":[2,3,4],"Temperature (K)":[310,305,301]}),
        "DEMO Case B (synthetic)":pd.DataFrame({"Velocity (m/s)":[2,3,4],"Temperature (K)":[308,303,299]})}
