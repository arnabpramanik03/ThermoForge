"""Qt integration for offline scientific reporting; imported on demand only."""
import math
import hashlib
import json
from src.ui.scientific_engine import AutoReport, number, finite
import pandas as pd

HEAT = {
    "conduction": ("Conduction", "Q = kA(T₁ − T₂)/L", {"k":"Thermal conductivity (W/m·K)", "area":"Area (m²)", "thickness":"Wall thickness (m)", "t1":"T1", "t2":"T2"}),
    "convection": ("Convection", "Q = hA(T₁ − T₂)", {"h":"Convection coefficient (W/m²·K)", "area":"Area (m²)", "surface_temp":"T1", "fluid_temp":"T2"}),
    "radiation": ("Radiation", "Q = εσA(T₁⁴ − T₂⁴); σ = 5.670374419 × 10⁻⁸ W/(m²·K⁴)", {"emissivity":"Emissivity (1)", "area":"Area (m²)", "surface_temp":"T1", "surroundings_temp":"T2"}),
}
FIN_INPUTS = {"k":"Conductivity (W/m·K)","h":"Convection coefficient (W/m²·K)","length":"Fin length (m)","width":"Fin width (m)","thickness":"Fin thickness (m)","number_of_fins":"Number of fins (1)","base_area":"Base area (m²)","base_temperature":"Base temperature (K)","ambient_temperature":"Ambient temperature (K)"}
FIN_RESULTS = {"fin_parameter":("Fin parameter","1/m"),"fin_efficiency":("Fin efficiency","%"),"fin_effectiveness":("Fin effectiveness","1"),"overall_efficiency":("Overall surface efficiency","%"),"single_fin_heat":("Single-fin heat transfer","W"),"base_heat":("Exposed base heat transfer","W"),"total_heat":("Total heat transfer","W"),"thermal_resistance":("Convective thermal resistance","K/W")}
DIM = {
 "reynolds_number":("Reynolds Number","Re = ρVL/μ",{"rho":"Density (kg/m³)","velocity":"Velocity (m/s)","length":"Characteristic length (m)","mu":"Dynamic viscosity (Pa·s)"},"The ratio of inertial to viscous effects."),
 "prandtl_number":("Prandtl Number","Pr = μCp/k",{"mu":"Dynamic viscosity (Pa·s)","cp":"Specific heat (J/kg·K)","k":"Conductivity (W/m·K)"},"The ratio of momentum to thermal diffusivity."),
 "nusselt_number":("Nusselt Number","Nu = hL/k",{"h":"Convection coefficient (W/m²·K)","length":"Characteristic length (m)","k":"Fluid conductivity (W/m·K)"},"The ratio of convective to conductive heat transfer across the characteristic length."),
 "biot_number":("Biot Number","Bi = hL/kₛ",{"h":"Convection coefficient (W/m²·K)","length":"Characteristic length (m)","k_solid":"Solid conductivity (W/m·K)"},"The relative internal conduction resistance compared with external convection."),
 "grashof_number":("Grashof Number","Gr = gβ|ΔT|L³/ν²",{"beta":"Expansion coefficient (1/K)","delta_t":"Temperature difference (K)","length":"Characteristic length (m)","nu":"Kinematic viscosity (m²/s)"},"The magnitude of buoyancy relative to viscous effects; the implementation uses |ΔT|."),
 "rayleigh_number":("Rayleigh Number","Ra = Gr Pr",{"gr":"Grashof number (1)","pr":"Prandtl number (1)"},"The combined buoyancy and thermal transport group."),
 "stanton_number":("Stanton Number","St = h/(ρVCp)",{"h":"Convection coefficient (W/m²·K)","rho":"Density (kg/m³)","velocity":"Velocity (m/s)","cp":"Specific heat (J/kg·K)"},"The ratio of transferred heat to the characteristic thermal capacity flow."),
 "peclet_number":("Peclet Number","Pe = Re Pr",{"re":"Reynolds number (1)","pr":"Prandtl number (1)"},"The ratio of advective to diffusive thermal transport."),
}
CFD_INPUTS={"Q":"Heat rate (W)","A":"Area (m²)","Ts":"Surface temperature (°C)","Tb":"Bulk temperature (°C)","L":"Characteristic length (m)","rho":"Density (kg/m³)","V":"Velocity (m/s)","mu":"Dynamic viscosity (Pa·s)","k":"Conductivity (W/m·K)","cp":"Specific heat (J/kg·K)","Pin":"Inlet pressure (Pa)","Pout":"Outlet pressure (Pa)"}
MATERIAL_COLUMNS={
 "conductivity":"Conductivity (W/m·K)","density":"Density (kg/m³)","specific_heat":"Specific heat (J/kg·K)",
 "thermal_diffusivity":"Diffusivity (m²/s)","dynamic_viscosity":"Viscosity (Pa·s)","thermal_expansion":"Expansion (1/K)","melting_point":"Melting point (K)"
}

def session(window):
    if not hasattr(window,"_tf_scientific_report"):
        window._tf_scientific_report=AutoReport()
    return window._tf_scientific_report

def window_for(page):
    w=page.window()
    return w if hasattr(w,"rc2_pages") else None

def notice(page, exc):
    # An automatic reporting failure must not invalidate a real calculation.
    w=window_for(page)
    if w is not None:
        w.statusBar().showMessage("Analysis retained; automatic report capture failed: "+str(exc), 12000)

def refresh_cached(window,key=None):
    # Do not instantiate the report page while another module is executing.
    registry=window.rc2_pages
    cached=getattr(registry,"cache",None)
    report=cached.get(6) if cached is not None else None
    if report is not None: sync_report(report,window)
    run=getattr(window,"_tf_scientific_report",None)
    warning=run.runs.get(key,{}).get("graph_warning") if run is not None else None
    if warning and hasattr(window,"statusBar"):
        window.statusBar().showMessage(warning,12000)

def figure_of(page):
    fig=getattr(page,"figure",None)
    if fig is not None and any(ax.has_data() for ax in fig.axes):return fig
    return None

def thermal_record(page,state):
    w=window_for(page)
    if w is None:return None
    # All actual inputs and results come from the existing backend wrapper.
    calls={c["name"].rsplit(".",1)[-1]:c for c in state["calls"] if "raw_result" in c}
    for name,(method,equation,keys) in HEAT.items():
        if name in calls:
            if not page.status.text().startswith("Calculation successful"):return None
            c=calls[name]; inputs={label:c["raw_inputs"][key] for key,label in keys.items()}
            inputs["Temperature unit"]="K"
            q=c["raw_result"]
            key=session(w).capture(pd.DataFrame([{"Method":method,"Heat transfer (W)":q}]),
             "Heat transfer — "+method,context={"method":method,"equation":equation,"inputs":inputs})
            refresh_cached(w,key);return key
    if "heat_sink_analysis" in calls:
        if not page.status.text().startswith("Calculation completed successfully"):return None
        c=calls["heat_sink_analysis"]; data=c["raw_result"]
        inputs={label:c["raw_inputs"][key] for key,label in FIN_INPUTS.items()}
        # Key remains the model's exact returned quantity; table labels are
        # humanized after capture, never used to recompute results.
        frame=pd.DataFrame([{"Quantity":k,"Value":data[k],"Unit":unit} for k,(_,unit) in FIN_RESULTS.items() if k in data])
        eng=session(w)
        key=eng.capture(frame,"Heat sink analysis",figure_of(page),{"inputs":inputs})
        if key:
            run=eng.runs[key]
            for a in run["results"]:
                if a["kind"]=="table":
                    for row in a["rows"][1:]:
                        if len(row)>1 and row[1] in FIN_RESULTS:row[1]=FIN_RESULTS[row[1]][0]
            if "Ac = cross-section" not in run["equations"]:run["equations"] += " Ac = cross-section; Ab = base area minus NAc; N = fin count; Atotal = N P Lc + Ab. Efficiency percentages are 100 times the corresponding fractions."
        refresh_cached(w,key);return key
    for name,(label,eq,keys,desc) in DIM.items():
        if name in calls:
            if page.result.text().strip() in ("—","-","") or "failed" in page.interpretation.text().lower():return None
            c=calls[name]; v=c["raw_result"]
            inputs={label:c["raw_inputs"][key] for key,label in keys.items()}
            if name=="reynolds_number":
                interp=str(calls.get("flow_regime",{}).get("raw_result","See current result"))
            elif name=="biot_number":
                interp=str(calls.get("biot_interpretation",{}).get("raw_result","See current result"))
            else:interp=desc
            frame=pd.DataFrame([{"Parameter":label,"Value":v,"Unit":"1","Interpretation":interp}])
            key=session(w).capture(frame,"Dimensionless — "+label,figure_of(page) if name=="reynolds_number" else None,
                               {"equation":eq,"description":desc,"inputs":inputs})
            refresh_cached(w,key);return key
    return None

def on_thermal_completed(page,state):
    try:
        page._tf_scientific_key=thermal_record(page,state)
    except Exception as exc:notice(page,exc)

def material_record(page,explicit=False):
    w=window_for(page)
    if w is None:return None
    chosen=page.get_comparison_materials()
    if not chosen and explicit:
        one=page.get_selected_material()
        chosen=[one] if isinstance(one,dict) else []
    if not chosen:return None
    if not explicit and page.graph_mode.currentText()!="Selected Materials":return None
    prop=page.graph_property.currentData()
    label=MATERIAL_COLUMNS[prop]
    # Retain all selected source data in narrow, readable tables rather than
    # dumping IDs and all fields into one wide row.
    cols=list(MATERIAL_COLUMNS)
    def value(m,k):
        v=m.get(k)
        return number(v) if finite(v) else "Not available"
    def table(caption,header,rows):return {"kind":"table","caption":caption,"rows":[header]+rows}
    names=[str(m["name"]) for m in chosen]
    qualifying=[(str(m["name"]),float(m[prop])) for m in chosen if finite(m.get(prop))]
    # Only rank physically eligible values as represented by the chart; other
    # source values remain in the raw property table with explicit provenance.
    signed=prop=="thermal_expansion"
    qualifying=[(n,v) for n,v in qualifying if (signed or v>0)]
    if page.graph_scale.currentText()=="Logarithmic":qualifying=[(n,v) for n,v in qualifying if v>0]
    if qualifying:
        lo=min(qualifying,key=lambda p:p[1]);hi=max(qualifying,key=lambda p:p[1])
        finding=f"Among {len(qualifying)} eligible selected records, {hi[0]} had the highest {label} ({number(hi[1])}) and {lo[0]} had the lowest ({number(lo[1])})."
    else:finding=f"{len(chosen)} selected material records were documented; no values qualified for comparison of {label}."
    context={"selected":names,"property":prop,"scale":page.graph_scale.currentText(),"records":chosen,"mode":page.graph_mode.currentText()}
    signature=hashlib.sha256(json.dumps(context,default=str,sort_keys=True).encode()).hexdigest()
    eng=session(w); key="Material | "+prop
    if key in eng.runs and eng.runs[key].get("signature")==signature and not eng.runs[key].get("graph_warning"):
        refresh_cached(w,key);return key
    results=[]
    for group in (cols[:3],cols[3:]):
        results.append(table("Selected material properties",["Material"]+[MATERIAL_COLUMNS[k] for k in group],
                        [[str(m["name"])]+[value(m,k) for k in group] for m in chosen]))
    results.append(table("Material record provenance (as supplied, not independently verified)",
        ["Material / grade","Category / reference temperature","Source and notes"],
        [[str(m["name"])+(" / "+str(m["material_grade"]) if m.get("material_grade") else ""),
          str(m.get("category",""))+(" / "+str(m["reference_temperature"])+" K" if finite(m.get("reference_temperature")) else ""),
          "Source: "+str(m.get("source") or "Not supplied")+"; Notes: "+str(m.get("notes") or "Not supplied")] for m in chosen]))
    plotted={m["id"] for m in getattr(page,"plotted_materials",[])}
    selected={m["id"] for m in chosen}
    graph_warning=""
    if plotted and plotted<=selected and page.graph_mode.currentText()=="Selected Materials":
        fig=figure_of(page)
        if fig is not None:
            from src.ui.publication_plot import capture_graph
            graph_warning=capture_graph(fig,label+" — actual selected-material chart",results)
    eng.runs[key]={"kind":"Material property comparison","label":"Material comparison — "+label,
        "method":"Selected SQLite records were preserved with their available thermophysical properties. Ranking uses finite eligible values for the specified property and scale.",
        "equations":"","finding":finding,"discussion":"The property ranking does not establish overall material suitability. Missing entries were not estimated. A graph is included only where the displayed selected-material graph corresponds to these records.",
        "limitations":"Material properties may depend on grade, temperature, processing and source. Representative database values are not certified design allowables.",
        "inputs":table("Material selection and scope",["Parameter","Value"],[["Selected records",str(len(chosen))],["Property",label],["Scale",page.graph_scale.currentText()]]),
        "results":results,"synthetic":False,"references":(),"signature":signature,"graph_warning":graph_warning}
    refresh_cached(w,key);return key

def on_material_completed(page):
    try:material_record(page)
    except Exception as exc:notice(page,exc)

def cfd_record(page,kind,frame,context,figure=None):
    w=window_for(page)
    if w is None or frame.empty:return None
    key=session(w).capture(frame,kind,figure,context)
    refresh_cached(w,key)
    return key

def on_cfd_analysis(page):
    try:
        mode=page.mode.currentText()
        dataset=page.active.currentText()
        context={"dataset":dataset,"x":page.x.currentText(),"y":page.y.currentText(),
                 "analysis settings":page.report_source,"plot type":page.kind.currentText() if mode in ("XY plot","Multi-case comparison") else ("Scatter" if mode=="Benchmark validation" else "Line"),
                 "log x":page.logx.isChecked(),"log y":page.logy.isChecked(),"plot title":page.plot_title.text(),"x label override":page.xlabel.text(),"y label override":page.ylabel.text(),"color":page.color.currentText(),"grid":page.grid.isChecked(),"legend":page.legend.isChecked()}
        if mode=="Residual history":
            context["target"]=page.target.value();context["series"]=[i.text() for i in page.series.selectedItems()]
        if mode=="Multi-case comparison":
            context["cases"]=[i.text() for i in page.cases.selectedItems()]
        page._tf_analysis_key=cfd_record(page,"CFD "+mode,page.result,context,figure_of(page))
    except Exception as exc:notice(page,exc)
def on_cfd_calc(page,values):
    try:page._tf_calc_key=cfd_record(page,"CFD thermal and flow calculations",page.calc_result,{"inputs":{CFD_INPUTS[k]:v for k,v in values.items() if str(v).strip()}})
    except Exception as exc:notice(page,exc)
def on_cfd_stats(page,frame):
    try:cfd_record(page,"CFD statistics",frame,{"dataset":page.active.currentText()})
    except Exception as exc:notice(page,exc)

def auto_title(engine):
    distinct=list(dict.fromkeys(r["label"] for r in engine.runs.values()))
    if len(distinct)==1:return distinct[0]+" — engineering analysis"
    return "Integrated engineering analysis and numerical results"

def sync_report(report,window,force=False):
    engine=getattr(window,"_tf_scientific_report",None)
    if engine is None or not engine.runs:return False
    body,items=engine.document()
    previous=getattr(report,"_tf_last_body","")
    old_items=getattr(report,"_tf_last_items",[])
    if not force and (report.editor.toPlainText()!=previous or report.attachments!=old_items):
        report.status.setText(f"{len(engine.runs)} automatic analyses captured | Edited draft preserved. Use Refresh automatic draft to replace it.")
        return False
    title=auto_title(engine)
    old_title=getattr(report,"_tf_auto_title","")
    current=report.fields["Title"].text()
    if not current.strip() or current==old_title:
        report.fields["Title"].setText(title)
        report._tf_auto_title=title
    report.editor.setPlainText(body)
    report.attachments=list(items)
    report._tf_last_body=body
    report._tf_last_items=list(items)
    report.status.setText(f"{len(engine.runs)} automatic analyses | {len(items)} tables/figures | Ready to export")
    if report.isVisible() and report.tabs.currentWidget() is report.preview:report.refresh()
    return True

def manual_refresh(report):
    from PySide6.QtWidgets import QMessageBox
    w=window_for(report)
    if w is None:return
    eng=getattr(w,"_tf_scientific_report",None)
    if not eng or not eng.runs:
        QMessageBox.information(report,"Automatic report","Complete an analysis first.");return
    dirty=report.editor.toPlainText()!=getattr(report,"_tf_last_body","") or report.attachments!=getattr(report,"_tf_last_items",[])
    if dirty and QMessageBox.question(report,"Replace edited draft?","Save your current session first if you want to keep manual edits and attachments. Replace this draft with all captured analyses?")!=QMessageBox.StandardButton.Yes:return
    sync_report(report,w,force=True)
    report.refresh()

def new_report(report):
    from PySide6.QtWidgets import QMessageBox
    if QMessageBox.question(report,"New report","Clear the current report and captured analyses? Save the current session first if needed.")!=QMessageBox.StandardButton.Yes:return
    w=window_for(report)
    if w is not None:session(w).clear()
    report.editor.clear();report.attachments=[]
    report._tf_last_body="";report._tf_last_items=[];report._tf_auto_title=""
    report.fields["Title"].clear()
    report.preview.clear();report.update_status()
