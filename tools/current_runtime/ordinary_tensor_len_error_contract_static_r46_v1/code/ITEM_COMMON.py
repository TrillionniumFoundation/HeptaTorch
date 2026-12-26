"""Finite original item corpus and full-byte test inputs; never a Tensor implementation."""
import ast,copy,hashlib,json,math,pathlib,struct,sys,types
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v): return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def require(x,m):
    if not x: raise ValueError(m)
def read(e):
    p=pathlib.Path(e["path"]);s=p.lstat()
    require(p.is_file() and not p.is_symlink() and s.st_nlink==1,"one regular bound input "+str(p))
    b=p.read_bytes();require(pin(b)=={k:e[k] for k in ("bytes","sha256")},"complete input "+str(p))
    return b
def put(out,name,v):
    p=pathlib.Path(out)/name;p.parent.mkdir(parents=True,exist_ok=True)
    b=v if isinstance(v,bytes) else enc(v)
    with p.open("xb") as f:f.write(b)
    require(p.read_bytes()==b,"output readback")
    return dict(path=str(p),**pin(b))
def load_module(name,path):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(pathlib.Path(path).read_bytes(),str(path),"exec"),m.__dict__);return m
def selected_class(raw,path,torch,TestCase):
    tree=ast.parse(raw);cls=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="TestCommon"]
    require(len(cls)==1,"original TestCommon")
    chosen={n.name:n for n in cls[0].body if isinstance(n,ast.FunctionDef) and n.name in ("test_errors","test_variant_consistency_eager")}
    require(set(chosen)=={"test_errors","test_variant_consistency_eager"},"both complete original methods")
    new=copy.deepcopy(cls[0]);new.body=[]
    facts={}
    for name in ("test_errors","test_variant_consistency_eager"):
        old=chosen[name];node=copy.deepcopy(old)
        facts[name]=dict(body_ast_sha256=hashlib.sha256(ast.dump(ast.Module(body=old.body,type_ignores=[]),include_attributes=False).encode()).hexdigest(),
          decorators=[ast.dump(x,include_attributes=False) for x in old.decorator_list],
          first_line=min([old.lineno]+[x.lineno for x in old.decorator_list]),last_line=old.end_lineno)
        node.decorator_list=[]
        require([ast.dump(x,include_attributes=False) for x in node.body]==[ast.dump(x,include_attributes=False) for x in old.body],"original body unchanged")
        new.body.append(node)
    new.decorator_list=[];new.bases=[ast.Name(id="TestCase",ctx=ast.Load())];new.keywords=[]
    mod=ast.fix_missing_locations(ast.Module(body=[new],type_ignores=[]))
    def unavailable_clone(*a,**k): raise RuntimeError("original item has no inplace variant; clone branch cannot execute")
    ns=dict(torch=torch,TestCase=TestCase,clone_input_helper=unavailable_clone)
    exec(compile(mod,str(path),"exec"),ns)
    return ns["TestCommon"],facts
def original_item_op(raw,path,torch,np,core,cu):
    from functools import partial
    from torch.testing._internal.common_dtype import all_types_and_complex_and,custom_types
    from torch.testing._utils import wrapper_set_seed
    tree=ast.parse(raw)
    selected=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ("sample_inputs_item","error_inputs_item")]
    require(len(selected)==2,"two original generators")
    ns=dict(torch=torch,np=np,partial=partial,make_tensor=torch.testing.make_tensor,SampleInput=core.SampleInput,
       ErrorInput=core.ErrorInput,L=core.L,M=core.M,S=core.S,OpInfo=core.OpInfo,DecorateInfo=core.DecorateInfo,
       all_types_and_complex_and=all_types_and_complex_and,custom_types=custom_types,wrapper_set_seed=wrapper_set_seed,
       unittest=__import__("unittest"))
    exec(compile(ast.Module(body=selected,type_ignores=[]),str(path),"exec"),ns)
    candidates=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="OpInfo"
       and n.args and isinstance(n.args[0],ast.Constant) and n.args[0].value=="item"]
    require(len(candidates)==1,"original item OpInfo")
    op=eval(compile(ast.Expression(candidates[0]),str(path),"eval"),ns)
    require(op.name=="item" and op.method_variant is None and op.inplace_variant is None and op.operator_variant is None
       and op.inplace_operator_variant is None and op.aliases==() and op.supports_autograd is False,"original item variants")
    require(torch.float32 in op.supported_dtypes("cpu") and not op.supported_backward_dtypes("cpu"),"original F32 and no autograd")
    for method in ("test_errors","test_variant_consistency_eager"):
        active=[x for x in op.decorators if isinstance(x,core.DecorateInfo) and x.is_active("TestCommon",method,"cpu",torch.float32,{})]
        require(not active,"no selected original skip or tolerance change")
    return op
def atom(v):
    require(type(v) is float,"ordinary F32 item returns Python float")
    return dict(type="float",hex=v.hex(),repr=repr(v))
def error(e):
    import traceback
    return dict(type=type(e).__module__+"."+type(e).__qualname__,text=str(e),traceback=traceback.format_exc())
def frames(raw,magic):
    at=0;rows=[]
    while at<len(raw):
        require(raw[at:at+8]==magic and at+16<=len(raw),"complete owned frame")
        n=struct.unpack_from("<Q",raw,at+8)[0];body=raw[at+16:at+16+n]
        require(32<=n<=1048576 and len(body)==n,"bounded complete owned body")
        rows.append(body);at+=16+n
    require(at==len(raw),"no frame tail");return rows
def commands(body):
    magic,n,end,version=struct.unpack_from("<8s3Q",body)
    require(magic in (b"HTORCH03",b"HTINSP01") and end==len(body),"original public command body")
    return [list(struct.unpack_from("<8Q",body,32+64*i)) for i in range(n)]
def verify_population(rows):
    require(len(rows["errors"])==4 and [r["shape"] for r in rows["errors"]]==[[10],[5],[5,5],[5,10,20]],"four original errors in order")
    require(len(rows["positive"])==4 and [r["shape"] for r in rows["positive"]]==[[],[],[1],[1]],"four original positive yields without deduplication")
    for r in rows["errors"]+rows["positive"]+[rows["empty"]]:
        require(r["dtype"]=="torch.float32" and r["requires_grad"] is False and len(r["shape"])<=3
           and len(bytes.fromhex(r["raw"]))==math.prod(r["shape"])*4,"complete actual original F32 input")
        require(r["args"]==[] and r["kwargs"]=={},"original no-argument item calls")
    require(rows["empty"]["shape"]==[0],"separate Scalar.cpp empty contract")

def original_error_assertion_base(raw,path,expecttest,native_devices):
    """Select the whole upstream assertion method; preserve its real super chain."""
    import unittest
    tree=ast.parse(raw)
    classes=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="TestCase"]
    require(len(classes)==1,"one original framework class")
    original=classes[0]
    method=[x for x in original.body if isinstance(x,ast.FunctionDef) and x.name=="assertRaisesRegex"]
    flag=[x for x in original.body if isinstance(x,ast.Assign) and len(x.targets)==1
          and isinstance(x.targets[0],ast.Name) and x.targets[0].id=="_ignore_not_implemented_error"]
    require(len(method)==len(flag)==1 and isinstance(flag[0].value,ast.Constant) and flag[0].value.value is False,
            "original skip-on-NotImplemented flag is False")
    require(expecttest.TestCase.__bases__==(unittest.TestCase,) and expecttest.ACCEPT is None,
            "real unchanged expecttest superclass")
    require(expecttest.TestCase.assertRaisesRegex is unittest.TestCase.assertRaisesRegex and
            expecttest.TestCase.assertFalse is unittest.TestCase.assertFalse,"unchanged real superclass assertions")
    selected=copy.deepcopy(original)
    selected.body=[copy.deepcopy(flag[0]),copy.deepcopy(method[0])]
    selected.decorator_list=[];selected.keywords=[]
    selected.bases=[ast.Attribute(value=ast.Name(id="expecttest",ctx=ast.Load()),attr="TestCase",ctx=ast.Load())]
    ns=dict(expecttest=expecttest,NATIVE_DEVICES=tuple(native_devices))
    exec(compile(ast.fix_missing_locations(ast.Module(body=[selected],type_ignores=[])),path,"exec"),ns)
    cls=ns["TestCase"]
    require(not hasattr(cls,"device_type") and cls._ignore_not_implemented_error is False,
            "selected CPU class has neither device override nor skip policy")
    lines=raw.splitlines(keepends=True);m=method[0]
    whole=b"".join(lines[m.lineno-1:m.end_lineno])
    facts=dict(whole_method=pin(whole),method_ast_sha256=hashlib.sha256(ast.dump(m,include_attributes=False).encode()).hexdigest(),
               native_devices=list(native_devices),device_type_attribute_present=False,
               ignore_not_implemented_error=False,base_chain=["expecttest.TestCase","unittest.TestCase"],
               assertion_implementation="whole original TestCase.assertRaisesRegex; original super implementation",
               numerical_assertions_replaced=False)
    return cls,facts

def original_sample_identity(raw,path):
    tree=ast.parse(raw)
    cls=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="SampleInput"]
    require(len(cls)==1,"whole original SampleInput")
    init=[x for x in cls[0].body if isinstance(x,ast.FunctionDef) and x.name=="__init__"]
    require(len(init)==1,"original SampleInput initializer")
    a=[x for x in init[0].body if isinstance(x,ast.Assign) and len(x.targets)==1
       and isinstance(x.targets[0],ast.Attribute) and x.targets[0].attr=="output_process_fn_grad"]
    require(len(a)==1 and isinstance(a[0].value,ast.IfExp) and isinstance(a[0].value.orelse,ast.Lambda),"original default process")
    node=copy.deepcopy(a[0].value.orelse)
    require(len(node.args.args)==1 and isinstance(node.body,ast.Name) and node.body.id==node.args.args[0].arg,"exact original identity metadata")
    return eval(compile(ast.Expression(node),path,"eval"))
