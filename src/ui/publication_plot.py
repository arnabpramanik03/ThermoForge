"""Synchronous report rendering of the real figure, without cloning GUI state."""
import io
from contextlib import ExitStack

def publication_png(figure):
    import numpy as np
    from matplotlib.colors import to_rgba
    from matplotlib.text import Text
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    ink='#17202a'
    def contrast(c):
        try:r,g,b,a=to_rgba(c)
        except (ValueError,TypeError):return c
        if not a:return c
        lum=.2126*r+.7152*g+.0722*b
        if lum>.48:
            ratio=.48/lum
            return (r*ratio,g*ratio,b*ratio,a)
        return (r,g,b,a)
    def array_colors(a):
        return np.array([contrast(x) for x in a]) if len(a) else a
    # The capture runs synchronously on the application's GUI thread. Draw
    # callbacks are blocked so interactive cursors do not observe temporary
    # colors. All style changes are unwound even if rendering raises.
    canvas=figure.canvas
    if canvas is None:raise ValueError('Figure has no canvas')
    with ExitStack() as stack:
        stack.enter_context(canvas.callbacks.blocked())
        stack.callback(figure.set_canvas,canvas)
        def set_prop(obj,prop,value,old=None,original_attr=None):
            get=getattr(obj,'get_'+prop); setter=getattr(obj,'set_'+prop)
            was=get() if old is None else old
            if original_attr and hasattr(obj,original_attr):was=getattr(obj,original_attr)
            if isinstance(was,np.ndarray):was=was.copy()
            stack.callback(setter,was)
            setter(value)
        def line_colors(line):
            set_prop(line,'color',contrast(line.get_color()))
            set_prop(line,'markerfacecolor',contrast(line.get_markerfacecolor()),original_attr='_markerfacecolor')
            set_prop(line,'markeredgecolor',contrast(line.get_markeredgecolor()),original_attr='_markeredgecolor')
        def patch_colors(p):
            set_prop(p,'facecolor',contrast(p.get_facecolor()),original_attr='_original_facecolor')
            set_prop(p,'edgecolor',contrast(p.get_edgecolor()),original_attr='_original_edgecolor')
        def coll_colors(coll):
            if coll.get_array() is None:
                set_prop(coll,'facecolor',array_colors(coll.get_facecolors()),original_attr='_original_facecolor')
                set_prop(coll,'edgecolor',array_colors(coll.get_edgecolors()),original_attr='_original_edgecolor')
        # savefig may run the live layout engine; hold precomputed positions
        # instead. No layout recomputation on the UI figure is requested.
        engine=figure.get_layout_engine()
        if engine is not None:
            stack.callback(figure.set_layout_engine,engine)
            figure.set_layout_engine('none')
        set_prop(figure,'facecolor','white')
        set_prop(figure,'edgecolor','white')
        for ax in figure.axes:
            set_prop(ax,'facecolor','white')
            for spine in ax.spines.values():set_prop(spine,'edgecolor','#667085')
            # Avoid tick_params(), which changes persistent tick defaults.
            # Resolve the active tick set, then change individual artists.
            for axis in (ax.xaxis,ax.yaxis):
                for tick in axis.get_major_ticks()+axis.get_minor_ticks():
                    for line in (tick.tick1line,tick.tick2line):
                        set_prop(line,'color',ink)
                        set_prop(line,'markeredgecolor',ink,original_attr='_markeredgecolor')
                    set_prop(tick.gridline,'color','#d0d5dd')
                    set_prop(tick.gridline,'alpha',.65)
            for line in ax.lines:line_colors(line)
            for patch in ax.patches:patch_colors(patch)
            for coll in ax.collections:coll_colors(coll)
            leg=ax.get_legend()
            if leg:
                set_prop(leg.get_frame(),'facecolor','white',original_attr='_original_facecolor')
                set_prop(leg.get_frame(),'edgecolor','#aab2bd',original_attr='_original_edgecolor')
                for line in leg.get_lines():line_colors(line)
                for handle in getattr(leg,'legend_handles',[]):
                    if hasattr(handle,'get_facecolor') and hasattr(handle,'set_facecolor'):
                        if hasattr(handle,'get_array'):coll_colors(handle)
                        else:patch_colors(handle)
        for t in figure.findobj(Text):
            set_prop(t,'color',ink)
            box=t.get_bbox_patch()
            if box:
                set_prop(box,'facecolor','white',original_attr='_original_facecolor')
                set_prop(box,'edgecolor','#aab2bd',original_attr='_original_edgecolor')
        buf=io.BytesIO()
        dpi=min(300,max(72,3400/max(figure.get_size_inches())))
        # Matplotlib's savefig context temporarily switches to Agg and
        # restores the canvas. The explicit callback above also restores it.
        figure.savefig(buf,format='png',backend='agg',dpi=dpi,bbox_inches='tight',
                       facecolor='white',transparent=False)
        return buf.getvalue()

def capture_graph(figure, caption, attachments):
    """Append a genuine image on success; return an explicit warning on failure."""
    import base64
    try:
        data=publication_png(figure)
        attachments.append({'kind':'image','caption':caption,'data':base64.b64encode(data).decode('ascii')})
    except Exception as exc:
        return 'Graph capture failed; numerical results retained, graph omitted ('+type(exc).__name__+': '+str(exc)+').'
    return ''
