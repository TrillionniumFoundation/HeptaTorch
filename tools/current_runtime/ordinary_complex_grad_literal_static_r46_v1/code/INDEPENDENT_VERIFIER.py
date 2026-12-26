"""Independent full-source/AST validator for the one literal admission tuple."""
import ast,copy,hashlib
def require(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(n):return ast.dump(n,include_attributes=False)
def verify(before,after):
    b=ast.parse(before);a=ast.parse(after)
    bf=[n for n in b.body if isinstance(n,ast.FunctionDef) and n.name=="_literal"]
    af=[n for n in a.body if isinstance(n,ast.FunctionDef) and n.name=="_literal"]
    require(len(bf)==len(af)==1,"one real public literal encoder")
    old=bf[0];new=af[0];require(len(old.body)==len(new.body),"same whole function")
    choices=[]
    for n in old.body:
        if isinstance(n,ast.If) and isinstance(n.test,ast.BoolOp) and isinstance(n.test.op,ast.And):
            t=n.test
            if len(t.values)==2 and isinstance(t.values[0],ast.Name) and t.values[0].id=="requires_grad":choices.append(n)
    require(len(choices)==1,"one requires-grad admission guard")
    guard=choices[0];predicate=guard.test.values[1]
    require(isinstance(predicate,ast.Compare) and isinstance(predicate.left,ast.Name) and predicate.left.id=="dtype" and len(predicate.ops)==1 and isinstance(predicate.ops[0],ast.NotIn),"original dtype rejection predicate")
    values=predicate.comparators
    require(len(values)==1 and isinstance(values[0],ast.Tuple) and [v.id for v in values[0].elts if isinstance(v,ast.Name)]==["float32","float64"] and len(values[0].elts)==2,"original two floating dtype objects")
    expected=copy.deepcopy(b);ef=next(n for n in expected.body if isinstance(n,ast.FunctionDef) and n.name=="_literal")
    eg=ef.body[old.body.index(guard)].test.values[1].comparators[0]
    eg.elts.extend([ast.Name(id="complex64",ctx=ast.Load()),ast.Name(id="complex128",ctx=ast.Load())])
    require(dump(expected)==dump(a),"whole module differs only by two allowed dtype names")
    bl=before.splitlines(keepends=True);al=after.splitlines(keepends=True);index=guard.lineno-1
    require(len(bl)==len(al) and all(x==y for i,(x,y) in enumerate(zip(bl,al)) if i!=index),"all other source bytes exact")
    require(bl[index]==b"    if requires_grad and dtype not in (float32, float64):\n" and al[index]==b"    if requires_grad and dtype not in (float32, float64, complex64, complex128):\n","exact single tuple insertion")
    wb=b"".join(bl[old.lineno-1:old.end_lineno]);wa=b"".join(al[new.lineno-1:new.end_lineno])
    return dict(changed_function="_literal",whole_before=pin(wb),whole_after=pin(wa),additional_dtype_names=["complex64","complex128"],all_other_source_bytes_identical=True,all_byte_extent_payload_offset_protocol_and_errors_unchanged=True,scalar_warning_gate_and_dispatch_unchanged=True,requires_grad_method_and_command90_unchanged=True,native_operations_added=0,HIA_unchanged=True)
