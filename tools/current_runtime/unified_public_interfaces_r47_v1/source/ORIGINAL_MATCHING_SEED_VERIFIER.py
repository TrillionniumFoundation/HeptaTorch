"""Independent whole-file and method verifier for native seed-error formatting."""
import ast,hashlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def method(raw):
 text=raw.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
 cls=[n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="Tensor"];assert len(cls)==1
 nodes=[n for n in cls[0].body if isinstance(n,ast.FunctionDef)and n.name=="backward"];assert len(nodes)==1
 n=nodes[0];start=sum(len(x.encode())for x in lines[:n.lineno-1]);end=sum(len(x.encode())for x in lines[:n.end_lineno])
 assert not n.decorator_list
 return raw[start:end],start,end,tree
def verify(before,after,spec):
 old,a,b,ta=method(before);new,c,d,tb=method(after)
 assert pin(old)=={k:spec["before"][k]for k in("bytes","sha256")}and old==spec["before"]["whole_utf8"].encode()
 assert pin(new)=={k:spec["after"][k]for k in("bytes","sha256")}and new==spec["after"]["whole_utf8"].encode()
 assert a==c and before[:a]==after[:c]and before[b:]==after[d:]
 left=old
 for edit in spec["exact_edits"]:
  x=edit["before"].encode();y=edit["after"].encode();assert left.count(x)==1;left=left.replace(x,y,1)
 assert left==new
 for edit in reversed(spec["exact_edits"]):
  x=edit["before"].encode();y=edit["after"].encode();assert left.count(y)==1;left=left.replace(y,x,1)
 assert left==old
 for tr in(ta,tb):
  cl=next(n for n in tr.body if isinstance(n,ast.ClassDef)and n.name=="Tensor")
  cl.body=[n for n in cl.body if not(isinstance(n,ast.FunctionDef)and n.name=="backward")]
 assert ast.dump(ta,include_attributes=False)==ast.dump(tb,include_attributes=False)
 assert new.count(b"self._session.native.command(58 if partial else 57, handle, seed, retain)")==1
 assert b"if error.status == 2 and seed and not partial:"in new
 assert b"output_metadata.dtype is float64 and len(output_metadata.shape) > 4"in new
 assert new.index(b"gradient_metadata.shape != output_metadata.shape")<new.index(b"elif gradient_metadata.dtype in (complex32, complex64, complex128)")
 assert new.index(b"warnings.warn(warning_message, UserWarning, stacklevel=2)",new.index(b"if native_error is not None:"))<new.index(b"raise RuntimeError(seed_failure_message) from None")
 assert new.count(b"raise RuntimeError(seed_failure_message) from None")==1
 return dict(status="PASS_EXACT_METHOD_AND_WHOLE_FILE_INVERSE",whole_before=pin(before),whole_after=pin(after),method_before=pin(old),method_after=pin(new),all_other_source_bytes_equal=True,native_executed=False)
