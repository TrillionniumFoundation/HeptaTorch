"""Independent AST scope, whole-byte reversibility and actual encoder checks; no native calls."""
import ast,hashlib,sys,types
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def astsig(x):return ast.dump(x,include_attributes=False)
def key(n):
 if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):return n.name
 if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):return "@"+n.targets[0].id
 return None
def body_bytes(raw,node):
 lines=raw.decode().splitlines(keepends=True);return "".join(lines[node.lineno-1:node.end_lineno]).encode()
def class_scope(a,b,changed,added,slots=False):
 old={key(n):n for n in a.body if key(n)is not None};new={key(n):n for n in b.body if key(n)is not None}
 assert set(new)-set(old)==set(added),(a.name,set(new)-set(old),added)
 assert set(old)<=set(new)
 for k,n in old.items():
  if k not in changed and not(slots and k=="@__slots__"):assert astsig(n)==astsig(new[k]),(a.name,k)
 if slots:
  v=list(ast.literal_eval(old["@__slots__"].value))
  assert ast.literal_eval(new["@__slots__"].value)==tuple(v[:3]+["_graph_variable_finalizer"]+v[3:])
def verify(before,after,spec):
 assert set(before)==set(after)=={"canonical_client14","client14"}
 changed=[]
 for g in before:
  assert set(before[g])==set(after[g])==set(spec["before"][g])==set(spec["after"][g])
  for n,b in before[g].items():
   a=after[g][n];assert pin(b)==spec["before"][g][n]and pin(a)==spec["after"][g][n]
   if b!=a:changed.append((g,n))
 assert sorted(changed)==[("canonical_client14","heptatorch/_native.py"),("canonical_client14","heptatorch/_tensor.py")]
 for n,es in spec["edits"].items():
  original=before["canonical_client14"][n].decode();current=after["canonical_client14"][n].decode()
  for e in reversed(es):
   assert current.count(e["after"])==1
   current=current.replace(e["after"],e["before"],1)
  assert current==original
  for e in es:
   assert current.count(e["before"])==1
   current=current.replace(e["before"],e["after"],1)
  assert current==after["canonical_client14"][n].decode()
 original=before["canonical_client14"]["heptatorch/_tensor.py"];final=after["canonical_client14"]["heptatorch/_tensor.py"]
 a=ast.parse(original);b=ast.parse(final)
 old={key(n):n for n in a.body if key(n)is not None};new={key(n):n for n in b.body if key(n)is not None}
 allowed_changed={"_NativeGradNode","TransposeBackward0","PermuteBackward0","AsStridedBackward0","TensorSession","Tensor"}
 assert set(old)<=set(new)
 for k,n in old.items():
  if k not in allowed_changed:assert astsig(n)==astsig(new[k]),("unchanged top",k)
 assert body_bytes(original,old["_native_grad_node"])==body_bytes(final,new["_native_grad_node"])
 class_scope(old["TensorSession"],new["TensorSession"],{"__init__","_wrap"},{"_clear_native_graph_owners","_sync_native_graph_owners","_attach_native_tensor_finalizer"})
 class_scope(old["Tensor"],new["Tensor"],{"__init__","grad_fn","release"},set(),True)
 def projection(t):
  out=[]
  for n in t.body:
   if key(n)is not None:continue
   if isinstance(n,ast.ImportFrom)and n.module=="_native":
    n=ast.ImportFrom(module=n.module,names=[x for x in n.names if x.name!="encode_packet"],level=n.level)
   elif isinstance(n,ast.Assign)and any(isinstance(x,ast.Subscript)and isinstance(x.value,ast.Name)and x.value.id=="_OWNED_GRAD_NODE_TYPES"for x in n.targets):continue
   out.append(astsig(n))
  return out
 assert projection(a)==projection(b)
 n="heptatorch/_native.py";ob=before["canonical_client14"][n];ab=after["canonical_client14"][n]
 assert ob.count(b"inspect |= query in (2, 4, 5, 6, 8)")==1
 assert ab==ob.replace(b"inspect |= query in (2, 4, 5, 6, 8)",b"inspect |= query in (2, 4, 5, 6, 7, 8)",1)
 modules=[]
 for i,raw in enumerate((ob,ab)):
  name="_r47_graph_encoder_"+str(i);m=types.ModuleType(name);m.__file__=name;sys.modules[name]=m;exec(compile(raw,name,"exec"),m.__dict__);modules.append(m)
 checks=[]
 for query in range(9):
  for action in(0,1,2,3,4,5,6):
   command=(96,0x101000001,query,action,0)
   x=modules[0].encode_packet([command]);y=modules[1].encode_packet([command])
   if query==7:
    assert x[:8]==b"HTORCH03"and y[:8]==b"HTINSP01"and x[8:24]==y[8:24]and x[24:32]==bytes(8)and y[24:32]==b"\1"+bytes(7)and x[32:]==y[32:]
   else:assert x==y
   checks.append({"query":query,"action":action,"same":x==y,"before":pin(x),"after":pin(y)})
 for g in after:
  for n,raw in after[g].items():
   if n.endswith(".py"):compile(raw,n,"exec")
 assert "_native_owned_grad_node"in new and "_OwnedGraphNativeSession"in new
 assert not[n for n in sys.modules if n in("torch","numpy")or n.startswith(("torch.","numpy."))]
 return dict(status="PASS_STATIC_CANONICAL_GRAPH_INTERFACE_AND_ENCODER",changed_files=changed,whole28_forward_inverse=True,matching14_identical=True,all_HIA_source_unchanged=True,original_legacy_decoder_byte_identical=True,all_other_Tensor_methods_unchanged=True,all_other_Session_methods_unchanged=True,encoder_cases=checks,native_executed=False,Torch_executed=False)
