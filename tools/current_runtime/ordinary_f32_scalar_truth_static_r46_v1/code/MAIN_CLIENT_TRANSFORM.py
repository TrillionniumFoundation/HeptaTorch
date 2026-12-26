"""Exact client-only projection onto main 1ffb541f; requires the query8 native increment.
No native, Torch or source admission is executed by this module.
"""
import ast,copy,hashlib
BASE_COMMIT="1ffb541fa7e8103beace1a5fee7267d299a4b3b9"
TENSOR_SHA256="5519dcded278f3644a9bf54d3fb3f9239c9400688138b5a39446faf2c13764b4"
def apply(T,clients):
 out=dict(clients);raw=out["heptatorch/_tensor.py"]
 assert len(raw)==67185 and hashlib.sha256(raw).hexdigest()==TENSOR_SHA256
 assert b"def _clear_native_graph_owners("not in raw
 e=T.CLIENT_EDITS[0];a=e["before"].encode();b=e["after"].encode()
 old=b'                try:\n                    with self._session.native._lock:\n                        NativeSession._abort(self._session.native)\n                finally:\n                    self._session._clear_native_graph_owners()\n'
 new=b'                with self._session.native._lock:\n                    NativeSession._abort(self._session.native)\n'
 assert b.count(old)==1;b=b.replace(old,new)
 assert raw.count(a)==1;out["heptatorch/_tensor.py"]=raw.replace(a,b)
 p="heptatorch/_native.py";x=b"inspect |= query in (2, 4, 5, 6)";y=b"inspect |= query in (2, 4, 5, 6, 8)"
 assert clients[p].count(x)==1;out[p]=clients[p].replace(x,y)
 def methods(t):
  c=next(n for n in ast.parse(t).body if isinstance(n,ast.ClassDef)and n.name=="Tensor")
  return [(n.name,ast.dump(n,include_attributes=False))for n in c.body if isinstance(n,ast.FunctionDef)]
 aa=methods(raw);bb=methods(out["heptatorch/_tensor.py"])
 assert [(n,v)for n,v in aa if n!="__bool__"]==[(n,v)for n,v in bb if n not in("__bool__","is_nonzero","_is_nonzero_f32_native")]
 assert len([1 for n,v in aa if n=="requires_grad"])==3
 for s in out.values():compile(s,"main-client","exec")
 patches=[dict(file="heptatorch/_tensor.py",before=a.decode(),after=b.decode(),offset=raw.index(a)),dict(file=p,before=x.decode(),after=y.decode(),offset=clients[p].index(x))]
 rev=dict(out)
 for z in reversed(patches):
  k=z["file"];at=z["offset"];a=z["before"].encode();b=z["after"].encode();assert rev[k][at:at+len(b)]==b;rev[k]=rev[k][:at]+a+rev[k][at+len(b):]
 assert rev==clients
 return out,dict(base_commit=BASE_COMMIT,patches=patches,requires_grad_getter_setter_deleter_unchanged=True,main_graph_owners_api_absent=True,native_query8_required=True,main_native_runtime_qualification=None)
