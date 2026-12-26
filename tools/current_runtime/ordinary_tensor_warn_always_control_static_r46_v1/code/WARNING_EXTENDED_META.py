"""Additional shared float/complex switch sequences; original six scenarios remain unchanged."""
import contextlib,io
from WARNING_COMMON import *
EXTENDED_SCENARIOS=("shared_scalar_switch","always_body_error_first")
def get_steps(name):
    if name in SCENARIOS:return scenario_steps(name)
    out=[]
    def add(id,operation,**fields):out.append(dict(id=id,operation=operation,**fields))
    add("initial-state","get")
    if name=="shared_scalar_switch":
        phases=((True,("complex","float","complex","float"),"always"),(False,("complex","float","complex"),"always"),(True,("float","complex"),"always"),(False,("float","complex"),"always"),(True,("float","complex"),"error"))
        for p,(flag,sites,filter_name) in enumerate(phases):
            add("p%d-set"%p,"set",value=flag);add("p%d-get"%p,"get")
            for i,site in enumerate(sites):add("p%d-%d-%s"%(p,i,site),"extended_site",site=site,filter=filter_name)
        add("no-grad-complex","extended_site",site="complex_no_grad_context",filter="always")
        add("requires-false-complex","extended_site",site="complex_nograd",filter="always")
    elif name=="always_body_error_first":
        add("always-on","set",value=True)
        for site in ("complex_multi","float_multi"):add("always-error-"+site,"extended_site",site=site,filter="error")
        add("always-off","set",value=False)
        for i,site in enumerate(("float","complex","float","complex")):add("default-%d-%s"%(i,site),"extended_site",site=site,filter="always")
        add("always-reenable","set",value=True)
        for site in ("complex_multi","float_multi"):add("always-capture-"+site,"extended_site",site=site,filter="always")
        add("restore-false","set",value=False)
    else:raise ValueError("fixed shared scenario")
    add("full-original-math-pow-test","original_math_pow")
    return out
def get_observation(step,api,np,original_test,scenario):
    if scenario in SCENARIOS:return observation(step,api,np,original_test)
    stderr=io.StringIO()
    with contextlib.redirect_stderr(stderr),warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter(step.get("filter","always"))
        try:
            if step["operation"]=="extended_site":
                site=step["site"];data=[2.0,3.0] if site.endswith("_multi") else 2.0
                x=api.tensor(data,requires_grad=not site.endswith("_nograd"))
                f=complex if site.startswith("complex") else float
                if site.endswith("_no_grad_context"):
                    with api.no_grad():value=f(x)
                else:value=f(x)
            else:value=perform(step,api,np,original_test)
            result=dict(status="RETURN",result=dict(type="complex",real_hex=value.real.hex(),imag_hex=value.imag.hex()) if type(value) is complex else value_record(value,api))
        except Exception as exc:result=dict(status="EXCEPTION",exception=dict(type=type(exc).__name__,text=str(exc)))
    result["warnings"]=[dict(category=w.category.__name__,text=str(w.message)) for w in caught]
    result["stderr"]=stderr.getvalue()
    result["last_warning"]=warning_last_state()
    return result

def warning_last_state():
    import sys
    names=("last_exc","last_type","last_value","last_traceback")
    state={"present":{n:hasattr(sys,n) for n in names}}
    e=getattr(sys,"last_exc",None)
    if isinstance(e,BaseException):
        state.update(exception_type=type(e).__name__,text=str(e),
            traceback_none=e.__traceback__ is None,context_none=e.__context__ is None,
            cause_none=e.__cause__ is None,suppress_context=e.__suppress_context__,
            sys_last_type_same=getattr(sys,"last_type",None) is type(e),
            sys_last_value_same=getattr(sys,"last_value",None) is e,
            sys_last_traceback_none=getattr(sys,"last_traceback",None) is None)
    return state
