"""Independent AST and complete outside-method byte checks; no execution of Tensor."""
import ast,hashlib
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def method(raw):
    tree=ast.parse(raw)
    cls=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=="Tensor"]
    if len(cls)!=1: raise ValueError("one Tensor class")
    ns=[n for n in cls[0].body if isinstance(n,ast.FunctionDef) and n.name=="item"]
    if len(ns)!=1: raise ValueError("one item method")
    n=ns[0]; rows=raw.splitlines(keepends=True)
    return n,b"".join(rows[:n.lineno-1]),b"".join(rows[n.lineno-1:n.end_lineno]),b"".join(rows[n.end_lineno:])
def dump(n): return ast.dump(n,include_attributes=False)
def verify(before,after):
    b,bp,bm,bs=method(before); a,ap,am,ass=method(after)
    if bp!=ap or bs!=ass: raise ValueError("outside complete method changed")
    if dump(b.args)!=dump(a.args) or b.decorator_list or a.decorator_list: raise ValueError("item ABI changed")
    if len(b.body)!=1 or len(a.body)!=1 or not isinstance(b.body[0],ast.With) or not isinstance(a.body[0],ast.With): raise ValueError("original gate")
    bw,aw=b.body[0],a.body[0]
    if [dump(x) for x in bw.items]!=[dump(x) for x in aw.items]: raise ValueError("gate changed")
    if len(bw.body)!=4 or len(aw.body)!=5: raise ValueError("exact statement counts")
    if [dump(x) for x in bw.body[1:]]!=[dump(x) for x in aw.body[2:]]: raise ValueError("values, unpack and return changed")
    want=ast.parse('count = self.numel()\nif count != 1:\n    raise RuntimeError(f"a Tensor with {count} elements cannot be converted to Scalar")').body
    if [dump(x) for x in aw.body[:2]]!=[dump(x) for x in want]: raise ValueError("exact count and error")
    original=ast.parse('if self.numel() != 1:\n    raise ValueError("item() requires exactly one Tensor element")').body
    if dump(bw.body[0])!=dump(original[0]): raise ValueError("exact original refusal")
    for node in (b,a):
        calls=[n for n in ast.walk(node) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="numel"]
        if len(calls)!=1: raise ValueError("exactly one numel observation")
    if not (bm.endswith(b"\n") and am.endswith(b"\n")): raise ValueError("complete LF boundary")
    return dict(status="PASS_COMPLETE_ITEM_CLIENT_ONLY_CHANGE",before=pin(before),after=pin(after),
      method_before=pin(bm),method_after=pin(am),one_numel_call=True,original_gate_values_decode_return_unchanged=True,
      HIA_changed=False,compiler_source_cold_native_executed=False)
