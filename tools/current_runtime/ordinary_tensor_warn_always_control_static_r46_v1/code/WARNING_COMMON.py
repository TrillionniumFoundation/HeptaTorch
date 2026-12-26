"""Finite warning-control observations; explicit CPU F32 literal inputs."""
from ITEM_COMMON import *
import warnings,threading,collections,datetime
SCENARIOS=("default_first","always_first","error_first","always_error_first","ignore_first","api_threads")
SITES=("scalar","T_scalar","T_other","mT_scalar")
def scenario_steps(name):
    out=[]
    def add(id,operation,**fields):out.append(dict(id=id,operation=operation,**fields))
    if name=="api_threads":
        add("initial-state","get")
        for value in (True,False,True,False):
            add("set-%d"%len(out),"set",value=value);add("get-%d"%len(out),"get")
        for label in ("none","int0","int1","intminus1","float","str","bytes","list","dict","tuple","complex","numpy_bool","numpy_int64","numpy_float32","tensor","truth_probe","int_subclass","str_subclass","deque","datetime"):
            add("invalid-"+label,"invalid",label=label)
        for label in ("set_keyword","set_missing","set_extra","get_extra","get_keyword"):add("arity-"+label,"arity",label=label)
        add("set-main-false","set",value=False)
        add("worker-sets-true","thread_set_get",value=True)
        add("main-sees-true","get")
        add("main-sets-false","set",value=False)
        add("worker-sees-false","thread_get")
        return out
    if name=="default_first":phases=[(False,"always",2),(True,"always",2),(False,"always",1)]
    elif name=="always_first":phases=[(True,"always",2),(False,"always",2),(True,"always",1),(False,"always",1)]
    elif name=="error_first":phases=[(False,"error",1),(False,"always",1),(True,"error",1),(False,"always",1)]
    elif name=="always_error_first":phases=[(True,"error",1),(False,"always",2)]
    elif name=="ignore_first":phases=[(False,"ignore",1),(False,"always",1),(True,"always",1),(False,"always",1)]
    else:raise ValueError("fixed scenario")
    add("initial-state","get")
    for p,(flag,filter_name,count) in enumerate(phases):
        add("p%d-set"%p,"set",value=flag);add("p%d-get"%p,"get")
        for n in range(count):
            for site in SITES:add("p%d-r%d-%s"%(p,n,site),"site",site=site,filter=filter_name)
    for id,site in (("matrix-transpose-no-warning","T_matrix"),("other-rank-shares-T-other-site","T_rank3"),("mT-vector-original-error","mT_vector"),("requires-grad-false-no-warning","scalar_nograd"),("global-no-grad-no-warning","scalar_no_grad_context"),("multi-element-warning-before-error","scalar_multi")):
        add(id,"site",site=site,filter="always")
    add("full-original-math-pow-test","original_math_pow")
    return out
def value_record(v,api):
    if v is None:return dict(type="NoneType",value=None)
    if type(v) is bool:return dict(type="bool",value=v)
    if type(v) is int:return dict(type="int",value=str(v))
    if type(v) is float:return dict(type="float",hex=v.hex())
    if isinstance(v,api.Tensor):return api.tensor_record(v)
    if type(v) is list:return dict(type="list",value=[value_record(x,api) for x in v])
    raise ValueError("unexpected warning observation type")
def invalid_argument(label,api,np,counter):
    class TruthProbe:
        def __bool__(self):counter.append("bool");raise AssertionError("must not convert truth")
        def __len__(self):counter.append("len");raise AssertionError("must not convert length")
    class IntegerChild(int):pass
    class StringChild(str):pass
    values=dict(none=None,int0=0,int1=1,intminus1=-1,float=1.0,str="True",bytes=b"True",list=[],dict={},tuple=(),complex=1j,
      numpy_bool=np.bool_(True),numpy_int64=np.int64(1),numpy_float32=np.float32(1),truth_probe=TruthProbe(),
      int_subclass=IntegerChild(1),str_subclass=StringChild("a"),deque=collections.deque(),datetime=datetime.datetime(2000,1,1))
    if label=="tensor":return api.tensor(1.0)
    return values[label]
def perform(step,api,np,original_test):
    op=step["operation"]
    if op=="get":return api.is_warn_always_enabled()
    if op=="set":return api.set_warn_always(step["value"])
    if op=="invalid":
        counter=[];value=invalid_argument(step["label"],api,np,counter)
        try:return api.set_warn_always(value)
        finally:require(counter==[],"strict bool does not execute user truth conversion")
    if op=="arity":
        label=step["label"]
        if label=="set_keyword":return api.set_warn_always(b=True)
        if label=="set_missing":return api.set_warn_always()
        if label=="set_extra":return api.set_warn_always(True,False)
        if label=="get_extra":return api.is_warn_always_enabled(False)
        if label=="get_keyword":return api.is_warn_always_enabled(b=True)
    if op in ("thread_set_get","thread_get"):
        values=[];errors=[]
        def task():
            try:
                if op=="thread_set_get":values.append(api.set_warn_always(step["value"]))
                values.append(api.is_warn_always_enabled())
            except Exception as exc:errors.append(exc)
        thread=threading.Thread(target=task);thread.start();thread.join(10)
        require(not thread.is_alive(),"bounded ordered worker")
        if errors:raise errors[0]
        return values
    if op=="original_math_pow":original_test();return None
    if op=="site":
        site=step["site"]
        if site=="scalar":return float(api.tensor(2.0,requires_grad=True))
        if site=="scalar_nograd":return float(api.tensor(2.0))
        if site=="scalar_no_grad_context":
            x=api.tensor(2.0,requires_grad=True)
            with api.no_grad():return float(x)
        if site=="scalar_multi":return float(api.tensor([2.0,3.0],requires_grad=True))
        if site=="T_scalar":return api.tensor(2.0).T
        if site=="T_other":return api.tensor([2.0,3.0]).T
        if site=="T_rank3":return api.tensor([[[2.0,3.0]]]).T
        if site=="T_matrix":return api.tensor([[2.0,3.0]]).T
        if site=="mT_scalar":return api.tensor(2.0).mT
        if site=="mT_vector":return api.tensor([2.0,3.0]).mT
    raise ValueError("complete operation dispatch")
def observation(step,api,np,original_test):
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter(step.get("filter","always"))
        try:result=dict(status="RETURN",result=value_record(perform(step,api,np,original_test),api))
        except Exception as exc:result=dict(status="EXCEPTION",exception=dict(type=type(exc).__name__,text=str(exc)))
    result["warnings"]=[dict(category=w.category.__name__,text=str(w.message)) for w in caught]
    return result
def selected_original(raw,path,common_raw,common_path,api,cu):
    tree=ast.parse(raw);methods=[n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=="test_tensor_with_grad_to_scalar_warning"]
    require(len(methods)==1 and methods[0].decorator_list==[],"one complete undecorated original warning method")
    method=methods[0]
    require(len([n for n in ast.walk(method) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr in ("assertEqual","assertTrue","assertIn")])==3,"all three original assertions")
    contexts=[n for n in ast.parse(common_raw).body if isinstance(n,ast.FunctionDef) and n.name=="set_warn_always_context"]
    require(len(contexts)==1,"complete original warning context")
    cls=ast.ClassDef(name="OriginalWarningTest",bases=[ast.Name(id="TestCase",ctx=ast.Load())],keywords=[],body=[copy.deepcopy(method)],decorator_list=[])
    import contextlib
    ns=dict(torch=api,TestCase=cu.TestCase,warnings=warnings,math=math,contextmanager=contextlib.contextmanager)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(contexts[0])],type_ignores=[])),common_path,"exec"),ns)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[cls],type_ignores=[])),path,"exec"),ns)
    instance=ns["OriginalWarningTest"]("test_tensor_with_grad_to_scalar_warning")
    require(type(instance).assertEqual is cu.TestCase.assertEqual and type(instance).assertTrue is cu.TestCase.assertTrue and type(instance).assertIn is cu.TestCase.assertIn,"actual original assertion methods")
    def run():
        instance.setUp()
        try:instance.test_tensor_with_grad_to_scalar_warning()
        finally:instance.tearDown();require(instance.doCleanups(),"original cleanup")
    return run,dict(method=ast.get_source_segment(raw.decode(),method),method_ast_sha256=hashlib.sha256(ast.dump(method,include_attributes=False).encode()).hexdigest(),assertions=3,decorators=[],context=ast.get_source_segment(common_raw.decode(),contexts[0]))
