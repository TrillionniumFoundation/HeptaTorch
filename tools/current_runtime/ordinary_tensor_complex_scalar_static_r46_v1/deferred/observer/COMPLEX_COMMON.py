"""Finite complex-scalar contracts and original method selection; no Tensor model."""
from ITEM_COMMON import *
from INT_COMMON import cases,DTYPES,STYLES
import warnings,contextlib
WARNING=("Converting a tensor with requires_grad=True to a scalar may lead to unexpected behavior.\n"
         "Consider using tensor.detach() first.")
COUNT_ERROR="only one element tensors can be converted to Python scalars"
def ast312_dump(node):
    if isinstance(node,ast.AST):
        fields=[]
        for name,value in ast.iter_fields(node):
            if value is None and getattr(type(node),name,object()) is None:continue
            fields.append(name+"="+ast312_dump(value))
        return type(node).__name__+"("+", ".join(fields)+")"
    if isinstance(node,list):return "["+", ".join(ast312_dump(x) for x in node)+"]"
    return repr(node)
def whole_function(raw,signature):
    at=raw.index(signature);i=raw.index(b"{",at)+1;depth=1
    while depth:
        if raw[i:i+1]==b"{":depth+=1
        elif raw[i:i+1]==b"}":depth-=1
        i+=1
    return raw[at:i]
def scalar_contracts(cpp):
    complex_slot=whole_function(cpp,b"static PyObject * THPVariable_complex_scalar(")
    float_slot=whole_function(cpp,b"static PyObject * THPVariable_float_scalar(")
    dispatch=whole_function(cpp,b"static T dispatch_to(")
    warning=whole_function(cpp,b"static void maybe_warn_requires_grad(")
    require(b"maybe_warn_requires_grad(self_)" in complex_slot and b"dispatch_to<c10::complex<double>>(self_)" in complex_slot,"whole C++ complex dispatch")
    require(b"maybe_warn_requires_grad(self_)" in float_slot,"same original float warning")
    require(complex_slot.index(b"maybe_warn_requires_grad")<complex_slot.index(b"dispatch_to<"),"original order")
    require(b"at::GradMode::is_enabled() && self.requires_grad()" in warning and b"TORCH_WARN_ONCE" in warning,"original guarded shared once")
    require(b"self.sym_numel() == 1" in dispatch and b"TORCH_CHECK_VALUE" in dispatch and COUNT_ERROR.encode() in dispatch,"original count error")
    return dict(complex_slot=pin(complex_slot),float_slot=pin(float_slot),dispatch=pin(dispatch),shared_warning=pin(warning),
      numel_error_type="builtins.ValueError",numel_error_text=COUNT_ERROR,warning_type="builtins.UserWarning",warning_text=WARNING,
      warning_before_count=True,one_once_state_shared_with_float=True,accepts_all_six_available_dtypes=True,
      tracer_and_torch_function_not_implemented_by_this_candidate=True)
def original_method(raw):
    tree=ast.parse(raw);cls=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="TestTensorCreation"]
    require(len(cls)==1,"one fixed original test class")
    ns=[x for x in cls[0].body if isinstance(x,ast.FunctionDef) and x.name=="test_simple_scalar_cast"]
    require(len(ns)==1 and not ns[0].decorator_list,"whole original unmodified mixed method")
    n=ns[0];lines=raw.splitlines(keepends=True);whole=b"".join(lines[n.lineno-1:n.end_lineno])
    require(pin(whole)==dict(bytes=894,sha256="6e155f57681f1151a9f724bb890a6ae84cf92ab9b8e637a017c295af807acf36"),"fixed whole original method")
    return n,whole
def original_test_contract(raw):
    n,b=original_method(raw)
    return dict(method=pin(b),ast312_sha256=hashlib.sha256(ast312_dump(n).encode()).hexdigest(),
      class_name="TestTensorCreation",method_name="test_simple_scalar_cast",expected_assertEqual=7,expected_assertRaises=11,
      expected_factory_calls=8,whole_method_unchanged=True,
      factory_bridge="only original input construction; actual captured bytes imported through public TensorSession.from_bytes",
      no_slicing_or_Dynamo_test_claim=True)
def mixed_class(raw,path,proxy,TestCase):
    n,b=original_method(raw)
    c=ast.ClassDef(name="TestTensorCreation",bases=[ast.Name(id="TestCase",ctx=ast.Load())],keywords=[],body=[copy.deepcopy(n)],decorator_list=[])
    if "type_params" in ast.ClassDef._fields:c.type_params=[]
    ns=dict(torch=proxy,TestCase=TestCase)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[c],type_ignores=[])),path,"exec"),ns)
    return ns["TestTensorCreation"],n
def literal_arguments(v):
    if v is None:return {"type":"None"}
    if type(v) is bool:return {"type":"bool","value":v}
    if type(v) is int:return {"type":"int","decimal":str(v)}
    if type(v) is float:return {"type":"float","binary64":struct.pack("<d",v).hex()}
    if type(v) is complex:return {"type":"complex","binary128":struct.pack("<dd",v.real,v.imag).hex()}
    if type(v) is str:return {"type":"str","value":v}
    if isinstance(v,(tuple,list)):return {"type":type(v).__name__,"items":[literal_arguments(x) for x in v]}
    if isinstance(v,dict):return {"type":"dict","items":[[k,literal_arguments(x)] for k,x in sorted(v.items())]}
    raise TypeError("unlisted original input metadata")
def scalar_record(v):
    if type(v) is complex:return dict(kind="value",type="builtins.complex",binary128=struct.pack("<dd",v.real,v.imag).hex())
    if type(v) is float:return dict(kind="value",type="builtins.float",binary64=struct.pack("<d",v).hex())
    if type(v) is int:return dict(kind="value",type="builtins.int",decimal=str(v))
    raise TypeError("expected actual builtin scalar")
def invoke(v,style,tensor_type,protocol="complex",warning_filter="always"):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter(warning_filter)
        try:
            method="__"+protocol+"__"
            if style=="builtin":result={"complex":complex,"float":float,"int":int}[protocol](v)
            elif style=="bound":result=getattr(v,method)()
            else:result=getattr(tensor_type,method)(v)
            row=scalar_record(result)
        except Exception as e:row=dict(kind="error",type=type(e).__module__+"."+type(e).__qualname__,text=str(e))
        row["warnings"]=[dict(type=w.category.__module__+"."+w.category.__qualname__,text=str(w.message)) for w in seen]
    return row
def compare(case,actual,expected):
    if actual["kind"]==expected["kind"]=="value":
        def unpack(r):
            if r["type"]=="builtins.complex":return complex(*struct.unpack("<dd",bytes.fromhex(r["binary128"])))
            if r["type"]=="builtins.float":return struct.unpack("<d",bytes.fromhex(r["binary64"]))[0]
            return int(r["decimal"])
        case.assertEqual(unpack(actual),unpack(expected),equal_nan=True)
    case.assertEqual(actual,expected)
def warning_population():
    return [
      dict(name="tracked_scalar",dtype="float32",shape=[],requires_grad=True,raw=struct.pack("<f",3.75).hex()),
      dict(name="tracked_many",dtype="float32",shape=[2],requires_grad=True,raw=struct.pack("<2f",1.5,2.5).hex())]
def warning_scenarios():
    def s(protocol,name="tracked_scalar",style="builtin",filter="always",no_grad=False):
        return dict(protocol=protocol,name=name,style=style,filter=filter,no_grad=no_grad)
    return {
      "complex_first":[s("complex"),s("float"),s("complex",style="bound"),s("int")],
      "float_first":[s("float"),s("complex"),s("complex",style="unbound")],
      "complex_error_first":[s("complex","tracked_many",filter="error"),s("float"),s("complex","tracked_many"),s("complex")],
      "no_grad":[s("complex",no_grad=True),s("float",no_grad=True),s("complex"),s("float")]}
def expected_warning_rows(scenario):
    rows=[]
    for i,spec in enumerate(warning_scenarios()[scenario]):
        warns=[]
        first=(scenario in ("complex_first","float_first") and i==0) or (scenario=="no_grad" and i==2)
        if first:warns=[dict(type="builtins.UserWarning",text=WARNING)]
        if scenario=="complex_error_first" and i==0:row=dict(kind="error",type="builtins.UserWarning",text=WARNING,warnings=[])
        elif spec["name"]=="tracked_many":row=dict(kind="error",type="builtins.ValueError",text=COUNT_ERROR,warnings=[])
        else:
            value={"complex":complex(3.75),"float":3.75,"int":3}[spec["protocol"]]
            row=scalar_record(value);row["warnings"]=warns
        rows.append(row)
    return rows

# Same exact reference-only origin projection used by the accepted float comparer.
CPP_WARNING_SUFFIX=" (Triggered internally at /__w/pytorch/pytorch/torch/csrc/autograd/generated/python_variable_methods.cpp:820.)"
def reference_record(event):
    value=copy.deepcopy(event)
    for warning in value["warnings"]:
        if warning["type"]=="builtins.UserWarning":
            require(warning["text"]==WARNING+CPP_WARNING_SUFFIX,"exact original warning origin")
            warning["text"]=WARNING
    if value.get("kind")=="error" and value.get("type")=="builtins.UserWarning":
        require(value["text"]==WARNING+CPP_WARNING_SUFFIX,"exact original warning exception origin")
        value["text"]=WARNING
    return value

# Actual deferred-warning observation; fresh process per first-warning scenario.
def deferred_population():
    return warning_population()+[
      dict(name="tracked_imaginary",dtype="complex64",shape=[],requires_grad=True,
           raw=struct.pack("<2f",1.25,2.5).hex())]
def deferred_scenarios():
    def call(protocol,name="tracked_scalar",mode="capture",no_grad=False):
        return dict(protocol=protocol,name=name,mode=mode,no_grad=no_grad,style="builtin")
    out={}
    for kind in ("complex_count","float_count","float_overflow"):
        protocol="complex" if kind=="complex_count" else "float"
        name="tracked_imaginary" if kind=="float_overflow" else "tracked_many"
        for mode in ("none","ordinary","ignore","capture","error"):
            out[kind+"_"+mode]=[call(protocol,name,mode),call("float" if protocol=="complex" else "complex"),
              call(protocol,name,"error"),call(protocol)]
    for protocol in ("complex","float"):
        out[protocol+"_success_error"]=[call(protocol,mode="error"),call("float" if protocol=="complex" else "complex"),call(protocol)]
        out[protocol+"_no_grad"]=[call(protocol,no_grad=True),call("float" if protocol=="complex" else "complex",no_grad=True),
          call(protocol),call("float" if protocol=="complex" else "complex")]
    return out
def invoke_deferred(v,spec,tensor_type):
    import io,sys
    stream=io.StringIO()
    mode=spec["mode"]
    with contextlib.redirect_stderr(stream),warnings.catch_warnings(record=mode=="capture") as seen:
        if mode!="none":warnings.simplefilter({"ordinary":"always","capture":"always"}.get(mode,mode))
        try:
            result={"complex":complex,"float":float}[spec["protocol"]](v)
            row=scalar_record(result)
        except Exception as e:
            row=dict(kind="error",type=type(e).__module__+"."+type(e).__qualname__,text=str(e),
              context=None if e.__context__ is None else dict(type=type(e.__context__).__module__+"."+type(e.__context__).__qualname__,text=str(e.__context__)))
        row["warnings"]=[dict(type=x.category.__module__+"."+x.category.__qualname__,text=str(x.message)) for x in (seen or [])]
    row["stderr"]=stream.getvalue()
    last=getattr(sys,"last_exc",None)
    row["last_warning_exception"]=(None if last is None else dict(type=type(last).__module__+"."+type(last).__qualname__,
      text=str(last),traceback_is_none=last.__traceback__ is None,
      cause=None if last.__cause__ is None else dict(type=type(last.__cause__).__module__+"."+type(last.__cause__).__qualname__,text=str(last.__cause__)),
      suppress_context=last.__suppress_context__,
      context=None if last.__context__ is None else dict(type=type(last.__context__).__module__+"."+type(last.__context__).__qualname__,text=str(last.__context__)),
      sys_last_aliases=getattr(sys,"last_value",None) is last and getattr(sys,"last_type",None) is type(last) and getattr(sys,"last_traceback",False) is None))
    return row
def deferred_reference_record(event):
    value=reference_record(event)
    for key in ("last_warning_exception",):
        e=value.get(key)
        if e is not None and e["type"]=="builtins.UserWarning":
            require(e["text"]==WARNING+CPP_WARNING_SUFFIX,"exact PyErr_Print warning origin")
            e["text"]=WARNING
    if CPP_WARNING_SUFFIX in value["stderr"]:
        require(value["stderr"].count(CPP_WARNING_SUFFIX)==1 and WARNING+CPP_WARNING_SUFFIX in value["stderr"],"one exact printed warning origin")
        value["stderr"]=value["stderr"].replace(WARNING+CPP_WARNING_SUFFIX,WARNING,1)
    return value
