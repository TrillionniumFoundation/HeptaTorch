"""Finite scalar conversion contracts; literal inputs, not a Tensor implementation."""
from ITEM_COMMON import *
import warnings
STYLES=("builtin","bound","unbound")
DTYPES=("int64","bool","float32","float64","complex64","complex128")
def scalar_contracts(cpp,numbers,cast,overflows):
    def whole(raw,signature):
        at=raw.index(signature);a=raw.index(b"{",at);depth=1;i=a+1
        while depth:
            if raw[i:i+1]==b"{":depth+=1
            elif raw[i:i+1]==b"}":depth-=1
            i+=1
        return raw[at:i]
    integral=whole(cpp,b"static PyObject * THPVariable_integral_scalar(")
    dispatch=whole(cpp,b"static T dispatch_to(")
    pack=whole(numbers,b"inline PyObject* THPUtils_packDoubleAsInt(")
    require(b"maybe_warn_requires_grad" not in integral and b"dispatch_to<double>" in integral
      and b"dispatch_to<int64_t>" in integral and b"THPUtils_packDoubleAsInt" in integral,"full original split conversion")
    require(b"self.sym_numel() == 1" in dispatch and b"TORCH_CHECK_VALUE" in dispatch
      and b"only one element tensors can be converted to Python scalars" in dispatch,"original cardinality error")
    require(b"PyLong_FromDouble(value)" in pack,"original unbounded float conversion")
    require(b"value cannot be converted to type " in cast and b" without overflow" in cast
      and b"checked_convert" in cast,"original checked conversion")
    require(b"f.imag() != 0" in overflows and b"f != f" in overflows,"original complex and NaN guards")
    return dict(integral=pin(integral),dispatch=pin(dispatch),pack_double_as_int=pin(pack),
      floating_uses_double_and_python_long=True,nonfloating_uses_checked_int64=True,
      numel_error_type="ValueError",numel_error_text="only one element tensors can be converted to Python scalars",
      complex_overflow_type="RuntimeError",complex_overflow_text="value cannot be converted to type int64_t without overflow",
      requires_grad_warning=False)
def original_test_boundary(creation,nb):
    def select(raw,class_name,names):
        tree=ast.parse(raw);cls=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==class_name]
        require(len(cls)==1,"original test class");chosen={}
        for n in cls[0].body:
            if isinstance(n,ast.FunctionDef) and n.name in names:
                lines=raw.splitlines(keepends=True);start=min([n.lineno]+[x.lineno for x in n.decorator_list])
                whole=b"".join(lines[start-1:n.end_lineno])
                chosen[n.name]=dict(whole=pin(whole),AST=hashlib.sha256(ast.dump(n,include_attributes=False).encode()).hexdigest(),
                  original_whole_test_executed=False)
        require(set(chosen)==set(names),"complete original methods retained")
        return chosen
    # The mixed cast method needs float/complex, and offset cast needs slicing.
    return dict(
      mixed_scalar_tests=select(creation,"TestTensorCreation",("test_simple_scalar_cast","test_offset_scalar_cast")),
      compiled_protocol_tests=select(nb,"NbIntTests",("test_tensor_int_dtype","test_tensor_float_dtype","test_tensor_complex_raises","test_tensor_dunder_int")),
      actual_cases="explicit finite C++-contract matrix, using unchanged original TestCase assertions",
      no_claim_of_original_mixed_or_Dynamo_test_pass=True)
def cases():
    rows=[]
    def add(name,dtype,values,shape=(),requires_grad=False):
        fmt={"bool":"?","int64":"q","float32":"f","float64":"d","complex64":"ff","complex128":"dd"}[dtype]
        parts=[]
        for value in values:
            args=(value.real,value.imag) if dtype.startswith("complex") else (value,)
            parts.append(struct.pack("<"+fmt,*args))
        require(math.prod(shape)==len(values),"complete literal fixture")
        rows.append(dict(name=name,dtype=dtype,shape=list(shape),requires_grad=requires_grad,raw=b"".join(parts).hex()))
    for i,v in enumerate((-(1<<63),-123,-1,0,1,123,(1<<63)-1)):
        add("int64-"+str(i),"int64",[v])
    for v in (False,True):add("bool-"+str(int(v)),"bool",[v])
    for dt in ("float32","float64"):
        finite=(0.0,-0.0,1.5,-2.9,0.999999,-0.999999,float(1<<63),-float(1<<63),1e20,-1e20)
        for i,v in enumerate(finite):add(dt+"-finite-"+str(i),dt,[v])
        maximum=struct.unpack("<f",bytes.fromhex("ffff7f7f"))[0] if dt=="float32" else sys.float_info.max
        minimum=struct.unpack("<f",bytes.fromhex("01000000"))[0] if dt=="float32" else float.fromhex("0x0.0000000000001p-1022")
        for tag,v in (("max",maximum),("minusmax",-maximum),("subnormal",minimum),("nan",float("nan")),("posinf",float("inf")),("neginf",-float("inf"))):
            add(dt+"-"+tag,dt,[v])
    for dt in ("complex64","complex128"):
        upper=float(1<<63)
        lower=-upper
        below=upper-(1<<39) if dt=="complex64" else math.nextafter(upper,0.0)
        vals=(complex(0,0),complex(1.5,0),complex(-2.9,-0.0),complex(0,1),complex(1,-1),
              complex(float("nan"),0),complex(float("inf"),0),complex(0,float("nan")),complex(0,float("inf")),
              complex(lower,0),complex(upper,0),complex(below,0))
        for i,v in enumerate(vals):add(dt+"-"+str(i),dt,[v])
    for dt in DTYPES:
        one=(3+0j) if dt.startswith("complex") else True if dt=="bool" else 3
        for shape in ((1,),(1,1),(1,1,1,1)):
            add(dt+"-one-rank"+str(len(shape)),dt,[one],shape)
        add(dt+"-empty",dt,[],(0,))
        add(dt+"-many",dt,[one,one],(2,))
    add("float32-tracked","float32",[3.75],requires_grad=True)
    require(len(rows)==len({r["name"] for r in rows}) and all(len(r["shape"])<=4 for r in rows),"unique finite ordinary cases")
    return rows
def value_record(v):
    require(type(v) is int,"exact builtin int result")
    return dict(kind="value",type="builtins.int",decimal=str(v))
def invoke(v,style,tensor_type):
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            result=int(v) if style=="builtin" else v.__int__() if style=="bound" else tensor_type.__int__(v)
            row=value_record(result)
        except Exception as e:row=dict(kind="error",type=type(e).__module__+"."+type(e).__qualname__,text=str(e))
        row["warnings"]=[dict(type=w.category.__module__+"."+w.category.__qualname__,text=str(w.message)) for w in seen]
    return row
def compare(case,actual,expected):
    if expected["kind"]=="value" and actual["kind"]=="value":
        case.assertEqual(int(actual["decimal"]),int(expected["decimal"]))
    case.assertEqual(actual,expected)
