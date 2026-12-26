"""Length protocol eager-body selection and original-contract boundaries."""
from ITEM_COMMON import *
import inspect,textwrap
METHODS=("test_len_3d","test_len_empty","test_len_large_batch","test_len_different_dtypes")
def dump(node):
    kwargs=dict(include_attributes=False)
    if "show_empty" in inspect.signature(ast.dump).parameters:kwargs["show_empty"]=True
    return ast.dump(node,**kwargs)
def length_contract(raw,path):
    tree=ast.parse(raw)
    cls=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="Tensor"]
    require(len(cls)==1,"one original Tensor class")
    methods=[x for x in cls[0].body if isinstance(x,ast.FunctionDef) and x.name=="__len__"]
    require(len(methods)==1,"one complete original length contract")
    n=methods[0];lines=raw.splitlines(keepends=True);whole=b"".join(lines[n.lineno-1:n.end_lineno])
    errors=[x for x in ast.walk(n) if isinstance(x,ast.Raise)]
    require(len(errors)==1 and isinstance(errors[0].exc,ast.Call) and isinstance(errors[0].exc.func,ast.Name)
       and errors[0].exc.func.id=="TypeError" and len(errors[0].exc.args)==1 and
       isinstance(errors[0].exc.args[0],ast.Constant),"original scalar error")
    require(errors[0].exc.args[0].value=="len() of a 0-d tensor","original full text")
    return dict(whole_method=pin(whole),method_ast_sha256=hashlib.sha256(dump(n).encode()).hexdigest(),
                error_type="builtins.TypeError",error_text=errors[0].exc.args[0].value,
                tracing_and_torch_function_paths_not_qualified=True)
def selected_length_class(raw,path,torch,TestCase):
    tree=ast.parse(raw);classes=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="TestTensorLen"]
    require(len(classes)==1,"complete original TestTensorLen")
    original=classes[0];by={x.name:x for x in original.body if isinstance(x,ast.FunctionDef)}
    require(all(x in by for x in METHODS),"all selected original eager bodies")
    new=copy.deepcopy(original);new.body=[];facts={}
    lines=raw.splitlines(keepends=True)
    for name in METHODS:
        n=by[name];first=min([n.lineno]+[x.lineno for x in n.decorator_list])
        require(len(n.decorator_list)==1 and isinstance(n.decorator_list[0],ast.Name)
           and n.decorator_list[0].id=="make_dynamo_test","exact original decorator")
        require(len(n.body)==4 and isinstance(n.body[0],ast.Assign),"one factory and three assertions")
        require(all(isinstance(x,ast.Expr) and isinstance(x.value,ast.Call) and
           isinstance(x.value.func,ast.Attribute) and x.value.func.attr=="assertEqual" for x in n.body[1:]),
           "three complete original comparisons")
        node=copy.deepcopy(n);node.decorator_list=[]
        require([dump(x) for x in node.body]==[dump(x) for x in n.body],"whole eager body unchanged")
        facts[name]=dict(whole_decorated_method=pin(b"".join(lines[first-1:n.end_lineno])),
            body_ast_sha256=hashlib.sha256(dump(ast.Module(body=n.body,type_ignores=[])).encode()).hexdigest(),
            original_decorators=[dump(x) for x in n.decorator_list],original_comparisons=3,
            execution="unchanged eager body only; decorator compiled pass and Dynamo setUp/tearDown not executed")
        new.body.append(node)
    new.bases=[ast.Name(id="TestCase",ctx=ast.Load())];new.keywords=[];new.decorator_list=[]
    ns=dict(torch=torch,TestCase=TestCase)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[new],type_ignores=[])),path,"exec"),ns)
    return ns["TestTensorLen"],facts
def normalized_factory(kind,args,kwargs,float32):
    def norm(v):
        if v is float32:return {"dtype":"torch.float32"}
        if type(v) in (int,float,str,bool) or v is None:return v
        if type(v) in (tuple,list):return [norm(x) for x in v]
        raise ValueError("unlisted original factory metadata")
    return dict(kind=kind,args=norm(args),kwargs={k:norm(v) for k,v in kwargs.items()})
