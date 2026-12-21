"""Deterministic, offline engineering narrative generation from actual results.

No model downloads, external calls, recalculation of engineering results or
invented citations. Distinct completed runs are retained; identical calculation retries are deduplicated.
Live material selection keeps the latest snapshot per property. Tables are snapshots, not live widgets.
"""
import math
import hashlib
import json
import pandas as pd
from src.ui.release_report_tools import snapshot_attachments

def number(v):
    try:
        n=float(v)
        if math.isfinite(n):return f"{n:.6g}"
    except (ValueError,TypeError):pass
    return "not available"

def finite(v):
    try:return math.isfinite(float(v))
    except (ValueError,TypeError):return False

def clean(v):
    if isinstance(v,(list,tuple)):return ", ".join(map(clean,v))
    return " ".join(str(v).split())

def quantity(df,key):
    rows=df[df["Quantity"]==key]
    return rows.iloc[0]["Value"] if len(rows) else None

def phrase(df, key, unit=""):
    v=quantity(df,key)
    return number(v)+(f" {unit}" if unit and finite(v) else "")

CFD_EQUATIONS={
    "Temperature difference":"ΔT = Ts − Tb",
    "Thermal resistance (signed)":"R = ΔT / Q",
    "Heat flux":"q = Q / A",
    "Effective convection coefficient":"h = Q / (A ΔT)",
    "Reynolds number":"Re = ρVL / μ",
    "Prandtl number":"Pr = μCp / k",
    "Nusselt number":"Nu = hL / k",
    "Thermal diffusivity":"α = k / (ρCp)",
    "Péclet number":"Pe = ρVL Cp / k",
    "Pressure drop (in − out)":"Δp = Pin − Pout",
    "Dynamic pressure":"p = ρV² / 2",
}
def describe(kind,df,c):
    """Return method, equations, finding, discussion, limitation."""
    if kind.startswith("Heat transfer"):
        method=c["method"];q=float(df.iloc[0]["Heat transfer (W)"])
        delta=float(c["inputs"]["T1"])-float(c["inputs"]["T2"])
        direction="from T1 toward T2" if q>0 else "from T2 toward T1" if q<0 else "zero (zero net transfer)"
        return (
            {"Conduction":"A steady one-dimensional plane-wall conduction model was applied.",
             "Convection":"Newton's law of cooling was evaluated using a prescribed convection coefficient.",
             "Radiation":"Net radiative exchange was evaluated using absolute temperatures and the specified emissivity."}[method],
            c["equation"],f"{method} yielded a signed heat transfer rate of {number(q)} W.",
            f"The specified temperature difference was {number(delta)} K. The calculated heat flow is {direction}. "
            +({"Conduction":"The rate scales with conductivity and area and inversely with wall thickness.",
              "Convection":"The rate depends on the prescribed coefficient, area and temperature difference.",
              "Radiation":"The fourth-power temperature dependence makes absolute temperature essential."}[method]),
            "The idealized model does not resolve spatial temperature variation beyond its assumptions, contact resistance, complex geometry or coupled heat transfer.")
    if kind=="Heat sink analysis":
        q=quantity(df,"total_heat"); eta=phrase(df,"fin_efficiency","%");res=phrase(df,"thermal_resistance","K/W")
        return ("A rectangular plate-fin model with corrected fin length and uniform convection coefficient was used. Geometry was converted from millimetres to SI units.",
            "Ac = w t; P = 2(w + t); Lc = L + Ac/P; m = √(hP/(kAc)); η = tanh(mLc)/(mLc); Qtotal = N η h P Lc ΔT + h Ab ΔT; R = 1/(h ηoverall Atotal).",
            f"The predicted total heat transfer was {number(q)} W, with fin efficiency {eta} and thermal resistance {res}.",
            ("The positive rate represents heat removal from the base." if float(q)>0 else "The negative rate represents heat entering the base." if float(q)<0 else "Equal base and ambient temperatures produce no net heat transfer.")
            +f" Overall surface efficiency was {phrase(df,'overall_efficiency','%')}. Fin effectiveness was {phrase(df,'fin_effectiveness')}. The temperature profile describes the analytical fin model, not a simulated CFD contour.",
            "Uniform h, constant material properties and idealized fin geometry are assumed; contact resistance, flow maldistribution and radiation are not resolved.")
    if kind.startswith("Dimensionless"):
        row=df.iloc[0];name=clean(row["Parameter"]);v=float(row["Value"]);interp=clean(row.get("Interpretation",""))
        desc=c.get("description","A dimensionless ratio was evaluated.")
        discussion=desc
        if name=="Reynolds Number":discussion+=f" The calculated regime is {interp.lower()} using the application's conventional internal pipe-flow thresholds; other geometries require different criteria."
        elif name=="Biot Number":discussion+=f" The model reports: {interp}. A lumped-capacitance approximation still requires appropriate geometry and assumptions."
        elif name in ("Prandtl Number","Peclet Number"):discussion+=" A value above unity indicates the numerator effect exceeds the denominator effect as defined by this ratio." if v>1 else " A value below unity indicates the denominator effect dominates." if v<1 else " The two effects are comparable at unity."
        return ("The selected dimensionless group was calculated from the supplied inputs without unit conversion beyond the displayed SI conventions.",c["equation"],f"{name} was {number(v)} (dimensionless).",discussion,"A dimensionless group alone does not establish a heat-transfer correlation, flow solution or design validity.")
    if kind=="Material property comparison":
        col=df.columns[-1];v=pd.to_numeric(df[col],errors="coerce");lo=v.idxmin();hi=v.idxmax()
        return (f"Available numeric values for {col} were compared using the selected material scope and scale. Missing/invalid values and unsuitable logarithmic values were excluded.",
            "",f"Among {len(df)} plotted materials, {clean(df.loc[hi,'Material'])} had the highest {col} ({number(v.loc[hi])}); {clean(df.loc[lo,'Material'])} had the lowest ({number(v.loc[lo])}).",
            f"The displayed range was {number(v.loc[lo])} to {number(v.loc[hi])}. This comparison ranks the selected property only, rather than overall engineering suitability.",
            "Reference and custom properties can depend on grade, temperature, source and processing. No independent verification or material selection recommendation is implied.")
    if kind=="CFD statistics":
        row=df.iloc[0]
        return ("Finite numeric values were summarized column by column, omitting missing and nonnumeric entries.",
            "Mean = Σx/n; sample standard deviation uses n − 1; RMS = √(Σx²/n).",
            f"Descriptive statistics were obtained for {len(df)} numeric columns.",
            f"For example, {clean(row['Column'])} contained {row['Count']} finite values with mean {number(row['Mean'])}, minimum {number(row['Min'])} and maximum {number(row['Max'])}; the table reports all available columns.",
            "Descriptive statistics do not establish sample independence, convergence or physical validity.")
    if kind=="CFD Mesh independence":
        last=df.iloc[-1]; prev=df.iloc[-2]; p=last["Successive change (%)"]
        return ("Mesh counts were sorted in ascending order and successive changes in the monitored quantity were calculated.","Successive change (%) = 100 |φi − φprev| / |φprev|.",
            f"The finest two meshes ({number(prev['Cells/elements'])} and {number(last['Cells/elements'])} cells/elements) gave a successive change of {number(p)}%." if finite(p) else f"The finest two meshes ({number(prev['Cells/elements'])} and {number(last['Cells/elements'])} cells/elements) have an undefined percentage change because the preceding monitored value is zero or unavailable.",
            f"The monitored quantity on the finest mesh was {number(last['Quantity'])}. The last change measures observed sensitivity, not proof of mesh independence.",
            "A justified acceptance tolerance, refinement ratios, discretization-order assessment and physical convergence are needed for a formal grid-convergence study.")
    if kind=="CFD Residual history":
        passed=int(df["Final <= target"].sum())
        return ("Initial and final finite residuals were extracted for each selected series and compared with the supplied target.","Reduction in decades = log10(initial/final), for positive endpoints.",
            f"{passed} of {len(df)} residual series met the final target of {number(c.get('target'))}.",
            ("All selected final residuals met the target." if passed==len(df) else "At least one final residual exceeded the target.")+" The table records endpoint residuals and available reductions; the graph shows their histories.",
            "Residual thresholds alone do not establish convergence, conservation, steady-state behavior or physical accuracy.")
    if kind=="CFD Benchmark validation":
        row=df.iloc[0];mape=row["MAPE (%)"]
        return ("Finite paired reference and numerical values were compared, using signed and absolute differences; zero references were excluded from percentage errors.",
            "e = simulation − reference; MAE = mean(|e|); RMSE = √mean(e²); MAPE = mean(100 |e/reference|) for nonzero references.",
            f"Across {int(row['Pairs'])} pairs, MAE was {number(row['MAE'])}, RMSE was {number(row['RMSE'])} and MAPE was {number(mape)}"+("%." if finite(mape) else "."),
            f"The mean signed bias was {number(row['Bias'])}. These metrics quantify agreement in the supplied data; no acceptance threshold or verified benchmark provenance was assumed.",
            "Validation requires a credible independent reference, compatible conditions, uncertainty estimates and predefined acceptance criteria.")
    if kind=="CFD Multi-case comparison":
        hi=df.loc[df["Mean"].idxmax()];lo=df.loc[df["Mean"].idxmin()]
        return ("Finite paired observations were selected for each suitable case and the monitored quantity summarized by case.","Mean = Σy/n.",
            f"{len(df)} cases were compared. {clean(hi['Case'])} had the highest mean ({number(hi['Mean'])}); {clean(lo['Case'])} had the lowest ({number(lo['Mean'])}).",
            "The means summarize the supplied samples, not necessarily equal operating conditions or matched coordinates. First and last values follow the input order.",
            "A fair comparison requires consistent units, boundary conditions, sampling and solution quality.")
    if kind=="CFD XY plot":
        y=pd.to_numeric(df.iloc[:,1],errors="coerce")
        return ("Finite pairs of the selected X and Y columns were plotted with the requested visualization.","",
            f"The plot contains {len(df)} finite pairs; {clean(c['y'])} spans {number(y.min())} to {number(y.max())}.",
            f"The first and last Y observations were {number(y.iloc[0])} and {number(y.iloc[-1])}; these are in data order, not necessarily increasing X. The plot describes the supplied data, not a fitted model.",
            "Units and physical interpretation depend on the source dataset. No extrapolation or causal relationship is established.")
    if kind=="CFD thermal and flow calculations":
        equations="; ".join(CFD_EQUATIONS[k] for k in df["Quantity"] if k in CFD_EQUATIONS)+"."
        first=df.iloc[0];last=df.iloc[-1]
        return ("Applicable SI thermal and flow relationships were evaluated only where the required input set was complete.",equations,
            f"{len(df)} quantities were evaluated, including {clean(first['Quantity']).lower()} of {number(first['Value'])} {clean(first['Unit'])}.",
            f"The reported {clean(last['Quantity']).lower()} was {number(last['Value'])} {clean(last['Unit'])}. All computed quantities and units are listed in the table.",
            "Derived scalar quantities do not constitute a CFD simulation or validate the assumed input conditions.")
    raise ValueError("Unrecognized analysis kind: "+kind)

class AutoReport:
    def __init__(self):self.runs={}
    def clear(self):self.runs.clear()
    def capture(self,frame,kind,figure=None,context=None,key=None):
        if frame.empty:return
        c=dict(context or {})
        method,equations,finding,discussion,limitations=describe(kind,frame,c)
        signature=hashlib.sha256(pd.util.hash_pandas_object(frame,index=True).values.tobytes()+json.dumps([list(map(str,frame.columns)),c],sort_keys=True,default=str).encode()).hexdigest()
        base=key or kind
        if kind=="Material property comparison":run_key=base+" | "+str(c.get("property",""))
        else:run_key=base+" | "+signature
        if run_key in self.runs and kind!="Material property comparison":
            run=self.runs[run_key]
            if run.get("graph_warning") and figure is not None:
                from src.ui.publication_plot import capture_graph
                run["graph_warning"]=capture_graph(figure,run["label"]+" — numerical results | plot",run["results"])
            return run_key
        prior=sum(r["kind"]==kind for r in self.runs.values())
        label=(kind+" — "+str(c.get("property","selected property"))) if kind=="Material property comparison" else kind if prior==0 else f"{kind} (case {prior+1})"
        # Avoid repeated benchmark summary fields in every result row.
        tables=[]
        if kind=="CFD Benchmark validation":
            cols=["Pairs","Bias","MAE","RMSE","MAPE (%)","Nonzero reference count"]
            tables+=snapshot_attachments(frame[cols].head(1),label+" — error metrics")
            frame=frame.drop(columns=cols)
        count=len(frame)
        if count>80:
            frame=pd.concat([frame.head(40),frame.tail(40)])
            discussion+=f" The report table shows the first and last 40 of {count} rows; use Export results for the complete numerical dataset."
        graph_warnings=[]
        tables+=snapshot_attachments(frame,label+" — numerical results",figure,graph_warnings=graph_warnings)
        if count>80:
            for a in tables:
                if a["kind"]=="table" and len(a["rows"])==81:
                    for i,r in enumerate(a["rows"][41:],count-39):r[0]=str(i)
        inputs={**c.get("inputs",{})}
        for k,v in c.items():
            if k not in ("inputs","method","equation","description") and v not in ("",None):inputs[k.replace("_"," ").capitalize()]=v
        input_table={"kind":"table","caption":label+" — inputs and analysis scope","rows":[["Parameter","Value"]]+[[clean(k),clean(v)] for k,v in inputs.items()]} if inputs else None
        self.runs[run_key]=dict(kind=kind,label=label,method=method,equations=equations,finding=finding,discussion=discussion,limitations=limitations,inputs=input_table,results=tables,synthetic="synthetic" in clean(inputs).lower(),references=(),graph_warning=" ".join(graph_warnings))
        return run_key
    def document(self):
        if not self.runs:return "",[]
        runs=list(self.runs.values());items=[];body=[];provenance=[]
        def heading(s):body.append("# "+s)
        def para(s):body.append(s)
        def attach(a):
            if a is not None:body.append(f"[[TF_ATTACHMENT:{len(items)}]]");items.append(a)
        heading("Abstract")
        # Abstract is bounded even for a large multi-case study; all findings remain in Results.
        representatives=list({r["kind"]:r for r in runs}.values())
        def family(r):
            k=r["kind"]
            return ("Heat transfer" if k.startswith("Heat transfer") else
                    "Heat sinks" if k=="Heat sink analysis" else
                    "Dimensionless analysis" if k.startswith("Dimensionless") else
                    "Material properties" if k.startswith("Material") else "CFD post-processing")
        groups={}
        for r in runs:groups.setdefault(family(r),[]).append(r)
        notable=[group[-1] for group in groups.values()]
        # Prefer quantitative CFD analysis over automatically generated descriptive statistics.
        for i,r in enumerate(notable):
            if family(r)=="CFD post-processing":
                notable[i]=next((x for x in reversed(groups["CFD post-processing"]) if x["kind"]!="CFD statistics"),r)
        para(f"This study documents {len(runs)} completed analyses using offline analytical calculations and numerical post-processing as applicable. "+" ".join(dict.fromkeys(r["finding"] for r in notable))+(" The remaining outcomes are detailed in the results." if len(runs)>len(notable) else "")+" The conclusions are limited to the specified conditions and available data.")
        heading("Keywords");para("; ".join(groups))
        heading("Introduction")
        topics=[]
        if any(r["kind"].startswith("Heat transfer") for r in runs):topics.append("Heat transfer is evaluated to quantify energy exchange across prescribed temperature boundaries.")
        if any(r["kind"]=="Heat sink analysis" for r in runs):topics.append("The plate-fin analysis examines the influence of geometry, convection and material conductivity on thermal performance.")
        if any(r["kind"].startswith("Dimensionless") for r in runs):topics.append("Dimensionless ratios characterize the relative importance of transport mechanisms under the supplied conditions.")
        if any(r["kind"].startswith("Material") for r in runs):topics.append("Material property comparisons identify differences in specified thermophysical properties within the selected dataset.")
        if any(r["kind"].startswith("CFD") for r in runs):topics.append("Numerical post-processing examines imported or demonstration data and derived quantities without solving the governing CFD equations.")
        para(" ".join(topics)+" The present report records the completed calculations and the evidence needed to interpret their outcomes.")
        heading("Objectives")
        para("Quantify the selected engineering outcomes using the supplied conditions and document the associated evidence: "+"; ".join(dict.fromkeys(r["kind"].lower() for r in runs))+". Assess the applicable model and data limitations.")
        heading("Methodology and governing equations")
        for r in runs:
            para(r["label"]+": "+r["method"])
            if r["equations"]:
                for eq in r["equations"].replace(". Ac =","; Ac =").replace(". Efficiency percentages","; Efficiency percentages").split("; "):
                    if "=" in eq and "cross-section" not in eq and "base area minus" not in eq and "fin count" not in eq:para("Equation: "+eq.rstrip("."))
                    else:para(eq)
            attach(r["inputs"])
        heading("Results and discussion")
        for r in runs:
            para(r["label"]+": "+r["finding"]+" "+r["discussion"])
            if r.get("graph_warning"):para(r["graph_warning"])
            if r["synthetic"]:para("Data provenance: synthetic demonstration data, not experimental evidence.")
            for a in r["results"]:
                if a["kind"]=="table" and a["caption"].startswith("Material record provenance"):
                    provenance.extend(a["rows"][1:])
                else:attach(a)
        heading("Conclusion")
        summary=[]
        heat=[r for r in runs if r["kind"].startswith("Heat transfer")]
        if heat:
            pos=sum("from T1 toward T2" in r["discussion"] for r in heat)
            neg=sum("from T2 toward T1" in r["discussion"] for r in heat)
            zero=sum("zero net transfer" in r["discussion"] for r in heat)
            summary.append(f"Across the {len(heat)} heat-transfer cases, the model indicated {pos} positive, {neg} negative and {zero} zero net heat-flow outcomes under the specified sign convention.")
        if any(r["kind"]=="Heat sink analysis" for r in runs):
            summary.append("The fin model establishes a conditional estimate of thermal performance for the specified geometry and convection coefficient.")
        if any(r["kind"].startswith("Dimensionless") for r in runs):
            summary.append("The evaluated dimensionless groups characterize their respective transport mechanisms; thresholds must be interpreted for the intended geometry.")
        if any(r["kind"].startswith("Material") for r in runs):
            summary.append("The selected property rankings support comparative screening rather than final material qualification.")
        if any(r["kind"].startswith("CFD") for r in runs):
            summary.append("The numerical post-processing establishes the reported data trends and metrics, not independent proof of convergence or physical validity.")
        para(" ".join(summary)+" The evidence and limitations should be considered together before any design decision.")
        heading("Limitations")
        for limitation in dict.fromkeys(r["limitations"] for r in runs):para(limitation)
        heading("Data and method provenance")
        para("[1] ThermoForge Engineering Analysis Studio — analytical and post-processing implementation used to generate these results (software provenance, not an independent validation source).")
        has_demo=any(r["synthetic"] for r in runs)
        if has_demo:para("[2] ThermoForge bundled demonstration datasets — synthetic numerical examples, not experimental evidence.")
        if provenance:
            heading("Appendix — Material record provenance")
            para("Source labels below are reproduced from the database, not asserted as independently verified publications.")
            unique=list(dict.fromkeys(tuple(row) for row in provenance))
            records=[]; sources={}
            for name,category,details in unique:
                source,_,notes=details.removeprefix("Source: ").partition("; Notes: ")
                ref="Not supplied"
                if source.strip() and source!="Not supplied":
                    if source not in sources:sources[source]=len(sources)+2+int(has_demo)
                    ref=f"[{sources[source]}]"
                records.append([name,category,ref,notes or "Not supplied"])
            attach({"kind":"table","caption":"Material record provenance (source labels as supplied)","rows":[["Material / grade","Category / reference temperature","Source","Notes"]]+records})
            if sources:
                heading("Material source index (unverified database labels)")
                for source,i in sources.items():para(f"[{i}] {source}")
        # No bibliographic reference is generated from an unverified dataset label.
        # Users may supply independently checked citations in the optional editor.
        return "\n\n".join(body),items
