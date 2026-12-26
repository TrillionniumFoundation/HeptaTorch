"""Independent structural warning contract and complete whole-file reverse projection."""
import ast,copy,hashlib,json
def need(ok,text):
    if not ok:raise ValueError(text)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(n):return ast.dump(n,include_attributes=False)
def segment(raw,node):
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
def parsed(raw):
    t=ast.parse(raw);functions={n.name:n for n in t.body if isinstance(n,ast.FunctionDef)}
    need(len(functions)==sum(isinstance(n,ast.FunctionDef) for n in t.body),"unique top functions")
    return t,functions
def verify(bt,at,bi,ai,contract):
    B,b=parsed(bt);A,a=parsed(at)
    added={"set_warn_always","is_warn_always_enabled"}
    need(set(a)==set(b)|added and not set(b)&added,"exact two new public functions")
    changed={"_warn_transpose_once","_warn_scalar_requires_grad_once"}
    preserved=[]
    for name in b:
        if name not in changed:
            need(segment(bt,b[name])==segment(at,a[name]),"entire prior function "+name);preserved.append(name)
    bc=[n for n in B.body if isinstance(n,ast.ClassDef)];ac=[n for n in A.body if isinstance(n,ast.ClassDef)]
    need(len(bc)==len(ac) and all(segment(bt,x)==segment(at,y) for x,y in zip(bc,ac)),"every original class and numerical method whole bytes")
    old=b["_warn_scalar_requires_grad_once"];new=copy.deepcopy(a["_warn_scalar_requires_grad_once"])
    need(len(new.body)==len(old.body)+1 and isinstance(new.body[0],ast.Global),"one scalar gate extension")
    expected=ast.parse("if is_warn_always_enabled():\n    return True\n").body[0]
    need(dump(new.body[1])==dump(expected),"always bypass leaves original once bit untouched")
    del new.body[1];need(dump(new)==dump(old),"entire original scalar default gate unchanged")
    tr=a["_warn_transpose_once"]
    expected=ast.parse("def _warn_transpose_once(key, message):\n    if not is_warn_always_enabled():\n        with _TRANSPOSE_WARNING_LOCK:\n            if key in _TRANSPOSE_WARNED:\n                return\n            _TRANSPOSE_WARNED.add(key)\n    warnings.warn(message, UserWarning, stacklevel=3)\n").body[0]
    need(dump(tr)==dump(expected),"transpose keys, flag bypass, once consumption and unlocked dispatch")
    old_warn=[n for n in ast.walk(b["_warn_transpose_once"]) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="warn"]
    new_warn=[n for n in ast.walk(tr) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="warn"]
    need(len(old_warn)==len(new_warn)==1 and dump(old_warn[0])==dump(new_warn[0]),"same complete warning arguments")
    setter=a["set_warn_always"];getter=a["is_warn_always_enabled"]
    need(len(setter.args.posonlyargs)==1 and setter.args.posonlyargs[0].arg=="b" and setter.args.args==[] and setter.args.defaults==[] and setter.args.vararg is setter.args.kwarg is None,"strict positional public setter")
    need(getter.args.posonlyargs==getter.args.args==getter.args.defaults==[] and getter.args.vararg is getter.args.kwarg is None,"zero argument getter")
    sb=setter.body[1:] if isinstance(setter.body[0],ast.Expr) and isinstance(setter.body[0].value,ast.Constant) and type(setter.body[0].value.value) is str else setter.body
    need(len(sb)==3 and dump(sb[0])==dump(ast.parse("global _WARN_ALWAYS").body[0]),"one process-global assignment")
    need(isinstance(sb[1],ast.If) and dump(sb[1].test)==dump(ast.parse("type(b) is not bool",mode="eval").body) and not sb[1].orelse,"strict PyBool-only acceptance")
    needed_error=ast.parse("""cls = type(b)
name = type.__dict__["__name__"].__get__(cls)
flags = type.__dict__["__flags__"].__get__(cls)
if flags & (1 << 8) or not flags & (1 << 9):
    module = type.__dict__["__module__"].__get__(cls)
    if module != "builtins":
        name = module + "." + name
raise RuntimeError("setWarnOnlyOnce expects a bool, but got " + name)
""").body
    need([dump(x) for x in sb[1].body]==[dump(x) for x in needed_error],"original error spelling and no user truth conversion")
    need(dump(sb[2])==dump(ast.parse("with _WARN_ALWAYS_LOCK:\n    _WARN_ALWAYS = b\n").body[0]),"validated flag update under lock")
    gb=getter.body[1:] if isinstance(getter.body[0],ast.Expr) and isinstance(getter.body[0].value,ast.Constant) and type(getter.body[0].value.value) is str else getter.body
    need(len(gb)==1 and dump(gb[0])==dump(ast.parse("with _WARN_ALWAYS_LOCK:\n    return _WARN_ALWAYS\n").body[0]),"same process-global getter")
    globals_=[n for n in A.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ("_WARN_ALWAYS","_WARN_ALWAYS_LOCK") for t in n.targets)]
    need([dump(n) for n in globals_]==[dump(n) for n in ast.parse("_WARN_ALWAYS = False\n_WARN_ALWAYS_LOCK = threading.Lock()\n").body],"default False and separate control lock")
    def stripped(t,after):
        out=[]
        for node in t.body:
            if isinstance(node,ast.FunctionDef) and node.name in changed|added:continue
            if after and node in globals_:continue
            out.append(dump(node))
        return out
    need(stripped(B,False)==stripped(A,True),"all other module statements, imports and once states unchanged")
    start=at.index(b"_WARN_ALWAYS = False\n");end=at.index(b"_TRANSPOSE_WARNED = set()\n")
    need(start<end,"single control region before old states")
    reconstructed=at[:start]+at[end:]
    for name in changed:
        oldraw=segment(bt,b[name]);newraw=segment(at,a[name])
        need(reconstructed.count(newraw)==1,"complete unique helper inverse")
        reconstructed=reconstructed.replace(newraw,oldraw,1)
    need(reconstructed==bt,"whole Tensor file inverse including all formatting")
    export=b'from ._tensor import set_warn_always, is_warn_always_enabled\n__all__ += ["set_warn_always", "is_warn_always_enabled"]\n'
    need(ai==bi+export,"only two original-module exports appended")
    for path,f in contract["files"].items():
        need(pin(f["content"].encode())=={k:f[k] for k in ("bytes","sha256")},"whole fixed primary source "+path)
    need('PyBool_Check(arg)' in contract["files"]["torch/csrc/Module.cpp"]["content"] and 'setWarnOnlyOnce expects a bool, ' in contract["files"]["torch/csrc/Module.cpp"]["content"],"fixed bool and error contract")
    need('static constinit std::atomic<bool> warn_always{false}' in contract["files"]["c10/util/Exception.cpp"]["content"],"fixed global initial state")
    return dict(status="PASS_INDEPENDENT_GLOBAL_WARNING_CONTROL",whole_tensor_inverse=True,whole_init_inverse=True,
        changed_prior_functions=sorted(changed),added_functions=sorted(added),preserved_top_functions=preserved,preserved_classes=[n.name for n in bc],
        scalar_dispatcher_and_all_numerical_methods_unchanged=True,default_once_preserved_for_scalar=True,
        transpose_error_consumes_once=True,always_does_not_touch_once=True,
        initial_flag=False,process_global_not_thread_local=True,HIA_unchanged=True,source_cold_not_executed=True)
