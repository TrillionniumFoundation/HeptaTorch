"""Independent complete-client insertion verifier; never constructs a Tensor."""
import ast,copy,hashlib
EXPECTED = "    def __int__(self):\n        with self._session._gate:\n            if self.numel() != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            value = self.item()\n            if isinstance(value, complex):\n                # Complex tensors use checked int64 conversion in the native API.\n                if (value.imag != 0 or not math.isfinite(value.real)\n                        or not -(1 << 63) <= value.real < (1 << 63)):\n                    raise RuntimeError(\"value cannot be converted to type int64_t without overflow\")\n                return int(value.real)\n            # Floating tensors use Python's unbounded integer conversion.\n            return int(value)\n"
def verify(before,after):
    def extract(raw):
        tree=ast.parse(raw)
        cls=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="Tensor"]
        assert len(cls)==1,"one public Tensor class"
        return tree,cls[0]
    bt,bc=extract(before);at,ac=extract(after)
    assert not any(isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name=="__int__" for x in bc.body),"previously absent"
    ns=[x for x in ac.body if isinstance(x,ast.FunctionDef) and x.name=="__int__"]
    assert len(ns)==1,"one new integral slot"
    n=ns[0];lines=after.splitlines(keepends=True)
    start=sum(map(len,lines[:n.lineno-1]));end=sum(map(len,lines[:n.end_lineno]))
    whole=after[start:end];expected=EXPECTED.encode()
    assert whole==expected,"complete exact independent method contract"
    assert start>0 and after[start-1:start]==b"\n","one insertion separator"
    assert after[:start-1]+after[end:]==before,"every original byte remains"
    copytree=copy.deepcopy(at);klass=[x for x in copytree.body if isinstance(x,ast.ClassDef) and x.name=="Tensor"][0]
    klass.body=[x for x in klass.body if not(isinstance(x,ast.FunctionDef) and x.name=="__int__")]
    assert ast.dump(copytree,include_attributes=False)==ast.dump(bt,include_attributes=False),"all original AST unchanged"
    assert len(n.args.args)==1 and n.args.args[0].arg=="self" and not n.decorator_list,"protocol ABI"
    calls=[x for x in ast.walk(n) if isinstance(x,ast.Call)]
    assert sum(isinstance(x.func,ast.Attribute) and x.func.attr=="numel" for x in calls)==1,"one count observation"
    assert sum(isinstance(x.func,ast.Attribute) and x.func.attr=="item" for x in calls)==1,"one unchanged literal scalar read"
    assert not any(isinstance(x.func,ast.Attribute) and x.func.attr in ("warn","command","request","from_bytes") for x in calls),"no warning or new native path"
    return dict(new_method_bytes=len(whole),new_method_sha256=hashlib.sha256(whole).hexdigest(),
      all_original_bytes_equal=True,all_original_AST_equal=True,one_numel_and_item=True,
      count_error="ValueError",complex_checked_int64=True,floating_unbounded_python_long=True,
      original_source_cold_native_not_implied=True)
