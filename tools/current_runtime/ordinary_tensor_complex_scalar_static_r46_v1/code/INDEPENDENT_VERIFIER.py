"""Independent whole-client complex insertion verifier; no Tensor construction."""
import ast,copy,hashlib
EXPECTED = "    def __complex__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.requires_grad and is_grad_enabled():\n                _warn_scalar_requires_grad_once()\n            if metadata.numel != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            return complex(self.item())\n"
def verify(before,after):
    def extract(raw):
        tree=ast.parse(raw)
        cls=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="Tensor"]
        assert len(cls)==1,"one public Tensor class"
        return tree,cls[0]
    bt,bc=extract(before);at,ac=extract(after)
    assert not any(isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)) and x.name=="__complex__" for x in bc.body),"previously absent"
    ns=[x for x in ac.body if isinstance(x,ast.FunctionDef) and x.name=="__complex__"]
    assert len(ns)==1,"one complex slot"
    n=ns[0];lines=after.splitlines(keepends=True)
    start=sum(map(len,lines[:n.lineno-1]));end=sum(map(len,lines[:n.end_lineno]))
    whole=after[start:end]
    assert whole==EXPECTED.encode(),"complete independent method contract"
    assert start>0 and after[start-1:start]==b"\n","one insertion separator"
    assert after[:start-1]+after[end:]==before,"all parent bytes retained"
    tree=copy.deepcopy(at);c=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="Tensor"][0]
    c.body=[x for x in c.body if not(isinstance(x,ast.FunctionDef) and x.name=="__complex__")]
    assert ast.dump(tree,include_attributes=False)==ast.dump(bt,include_attributes=False),"all original AST equal"
    helpers=[x for x in bt.body if isinstance(x,ast.FunctionDef) and x.name=="_warn_scalar_requires_grad_once"]
    assert len(helpers)==1,"one existing shared helper"
    helper=helpers[0];blines=before.splitlines(keepends=True)
    helper_bytes=b"".join(blines[helper.lineno-1:helper.end_lineno])
    state_lines=[x for x in bt.body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="_SCALAR_REQUIRES_GRAD_WARNED" for t in x.targets)]
    assert len(state_lines)==1,"one shared once state"
    assert b"_SCALAR_REQUIRES_GRAD_WARNED" not in whole,"no second state"
    assert len(n.args.args)==1 and n.args.args[0].arg=="self" and not n.decorator_list,"unchanged protocol ABI"
    calls=[x for x in ast.walk(n) if isinstance(x,ast.Call)]
    assert sum(isinstance(x.func,ast.Attribute) and x.func.attr=="metadata" for x in calls)==1,"one metadata observation"
    assert sum(isinstance(x.func,ast.Attribute) and x.func.attr=="item" for x in calls)==1,"one existing scalar read"
    assert sum(isinstance(x.func,ast.Name) and x.func.id=="_warn_scalar_requires_grad_once" for x in calls)==1,"same shared helper"
    w=n.body[1]
    assert isinstance(w,ast.With) and [type(x).__name__ for x in w.body]==["Assign","If","If","Return"],"warning precedes count"
    assert w.body[1].body[0].value.func.id=="_warn_scalar_requires_grad_once" and isinstance(w.body[2].body[0],ast.Raise),"warning then ValueError"
    return dict(new_method_bytes=len(whole),new_method_sha256=hashlib.sha256(whole).hexdigest(),
      all_original_bytes_equal=True,all_original_AST_equal=True,original_shared_helper=hashlib.sha256(helper_bytes).hexdigest(),
      shared_once_state_unchanged=True,warning_before_numel=True,one_metadata_and_item=True,
      result="builtins.complex via original scalar read",numel_error="ValueError",
      source_cold_native_qualification_not_implied=True)
