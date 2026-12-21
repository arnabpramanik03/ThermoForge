"""Read-only capture of actual thermal backend calls; never alters calculations."""
import contextvars, functools, inspect, math, ast, textwrap
from datetime import datetime
from collections.abc import Mapping
ACTIVE=contextvars.ContextVar('thermoforge_report_capture',default=None)

def printable(v):
    if isinstance(v,float):return format(v,'.8g') if math.isfinite(v) else str(v)
    if isinstance(v,(str,int,bool)) or v is None:return str(v)
    if isinstance(v,Mapping):return '; '.join(f'{k}: {printable(x)}' for k,x in list(v.items())[:30])
    if isinstance(v,(tuple,list)):return '; '.join(printable(x) for x in v[:30])+(' …' if len(v)>30 else '')
    if hasattr(v,'shape'):return f'Array shape {v.shape} (see graph/export)'
    return str(v)[:500]

def expressions(fn):
    try:
        tree=ast.parse(textwrap.dedent(inspect.getsource(fn)))
        results=[]
        for n in ast.walk(tree):
            if isinstance(n,(ast.Assign,ast.AnnAssign,ast.Return)):
                v=getattr(n,'value',None)
                if v is not None and any(isinstance(x,(ast.BinOp,ast.UnaryOp,ast.Call)) for x in ast.walk(v)):
                    results.append(ast.unparse(n))
        return results[:12]
    except Exception:return []

def wrap_backend(fn):
    if getattr(fn,'_tf_rc2_wrapped',False):return fn
    eq=expressions(fn)
    @functools.wraps(fn)
    def call(*args,**kwargs):
        state=ACTIVE.get()
        result=fn(*args,**kwargs)
        if state is not None:
            state['total']+=1
            if len(state['calls'])<20:
                try:
                    bound=inspect.signature(fn).bind(*args,**kwargs);bound.apply_defaults()
                    def raw(v):
                        if isinstance(v,(str,int,float,bool)) or v is None:return v
                        if isinstance(v,Mapping):return {str(k):raw(x) for k,x in v.items() if isinstance(x,(str,int,float,bool)) or x is None}
                        return None  # arrays are represented by captured graphs, not prose
                    state['calls'].append({'name':fn.__module__+'.'+fn.__name__,'inputs':{k:printable(v) for k,v in bound.arguments.items()},'result':printable(result),'expressions':eq,
                        'raw_inputs':{k:raw(v) for k,v in bound.arguments.items()},'raw_result':raw(result)})
                except Exception:pass
        return result
    call._tf_rc2_wrapped=True
    return call

def wrap_method(fn):
    @functools.wraps(fn)
    def call(self,*args,**kwargs):
        if ACTIVE.get() is not None:return fn(self,*args,**kwargs)
        self._tf_rc2_snapshot=None
        self._tf_scientific_key=None
        state={'method':fn.__name__,'calls':[],'total':0,'time':datetime.now().isoformat(timespec='seconds')}
        token=ACTIVE.set(state)
        try:
            result=fn(self,*args,**kwargs)
            if state['calls']:
                self._tf_rc2_snapshot=state
                try:
                    from src.ui.scientific_bridge import on_thermal_completed
                    on_thermal_completed(self,state)
                except Exception as exc:
                    # Keep successful calculations even if the report subsystem fails.
                    w=self.window()
                    if hasattr(w,'statusBar'):w.statusBar().showMessage('Automatic report capture failed: '+str(exc),12000)
            return result
        finally:ACTIVE.reset(token)
    return call

def prepare_class(cls):
    import sys
    module=sys.modules[cls.__module__]
    count=0
    for key,value in list(vars(module).items()):
        if inspect.isfunction(value) and value.__module__.startswith('src.thermal.'):
            setattr(module,key,wrap_backend(value));count+=1
        elif inspect.ismodule(value) and value.__name__.startswith('src.thermal.'):
            for n,f in list(vars(value).items()):
                if inspect.isfunction(f) and f.__module__==value.__name__ and not n.startswith('_'):
                    setattr(value,n,wrap_backend(f));count+=1
    methods=[]
    for name,value in list(vars(cls).items()):
        low=name.lower()
        if inspect.isfunction(value) and not name.startswith('__') and ('calculat' in low or 'compute' in low or low in ('solve','run_analysis','run_calculation')):
            setattr(cls,name,wrap_method(value));methods.append(name)
    if not count or not methods:
        raise RuntimeError(f'RC2 cannot locate thermal calculation hooks for {cls.__name__}: {count} functions, {methods}')
    return methods

def build_body(module,state):
    if not state or not state.get('calls'):raise ValueError('Run a supported calculation first. No completed thermal backend call was captured.')
    lines=['# Objective',f'Document the {module} calculation captured by ThermoForge.','# Method and input parameters',f'Captured: {state["time"]}. Callback: {state["method"]}.']
    for n,c in enumerate(state['calls'],1):
        lines.append(f'Call {n}: {c["name"]}')
        lines.extend(f'{k} = {v}' for k,v in c['inputs'].items())
    lines+=['# Governing equations and implementation','Expressions below are extracted from the backend source; alternatives may be present. Refer to the original module for units, assumptions and model applicability.']
    for c in state['calls']:
        if c['expressions']:lines.extend(c['expressions'])
    lines+=['# Calculated results']
    for i,c in enumerate(state['calls'],1):lines.append(f'Call {i}: {c["result"]}')
    if state['total']>len(state['calls']):lines.append(f'Captured first {len(state["calls"])} of {state["total"]} backend calls (e.g. sweeps); use original data exports for full results.')
    lines+=['# Conclusion','Results are computational outputs for the supplied inputs. Check units, assumptions, and engineering validity before use. No experimental validation is implied.']
    return '\n'.join(lines)
