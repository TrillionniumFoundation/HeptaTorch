import cProfile,hashlib,json,marshal,pstats,re,resource,signal,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(d):
 b=Path(d["path"]).read_bytes();need(pin(b)=={k:d[k]for k in("bytes","sha256")},"whole input");return b
def module(name,d):
 b=read(d);m=types.ModuleType(name);m.__file__=d["path"];exec(compile(b,d["path"],"exec"),m.__dict__);return m,b
q=json.loads(sys.argv[1]);b=read(q["proof"]["compressed"]);z=zlib.decompressobj();raw=z.decompress(b,q["proof"]["decoded"]["bytes"]+1)
need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==q["proof"]["decoded"],"bounded complete original Owner proof")
F=json.loads(raw);rows=dict(F["visited_functions"]);functions={}
for alias,r in rows.items():
 need(pin(r["whole_utf8"].encode())==r["pin"]and alias==r["context"]+"__"+r["name"],"whole visited original helper")
 edges={c["name"]:c["context"]for c in r["calls"]}
 text=re.sub(r"^fn "+re.escape(r["name"])+r"\(","fn "+alias+"(",r["whole_utf8"],count=1)
 text=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+edges[m[1]]+"__"+m[1]+'"',text);functions[alias]=text
for alias,r in F["primitive_projection"]["complete_proof"]["functions"].items():
 need(pin(r["whole_original_utf8"].encode())==r["original"]and pin(r["whole_aliased_utf8"].encode())==r["aliased"],"whole original primitive relation")
 calls=[]
 for target in re.findall(r'"function":"([^"]+)"',r["whole_aliased_utf8"]):
  name=r["callee_inverse"][target];context=target[:-(len(name)+2)];calls.append(dict(name=name,context=context))
 original=dict(context=r["context"],name=r["name"],pin=r["original"],whole_utf8=r["whole_original_utf8"],calls=calls)
 if alias in rows:need(rows[alias]==original and functions[alias]==r["whole_aliased_utf8"],"same exact complete relation")
 rows[alias]=original;functions[alias]=r["whole_aliased_utf8"]
V,vr=module("PROFILE_VM",q["vm"]);L,lr=module("PROFILE_CACHE",q["cache"]);P,pr=module("PROFILE_PRIMITIVE",q["projection"])
L.install(V,vr,"bounded single-helper profile");engine=P.Engine(V,vr,functions,rows)
pre={n:marshal.dumps(c)for n,c in L.code_map(V).items()}
boundary=P.boundary(V,vr,functions,rows)
reference=types.ModuleType("_fixed_original_owner_vm");exec(compile(vr,V.__file__,"exec"),reference.__dict__)
A=L.code_map(V);B=L.code_map(reference)
def typed(v):
 t=type(v)
 if v is None:return{"kind":"none"}
 if v is Ellipsis:return{"kind":"ellipsis"}
 if t is bool:return{"kind":"bool","value":v}
 if t is int:return{"kind":"int","decimal":str(v)}
 if t is float:return{"kind":"float","hex":v.hex()}
 if t is str:return{"kind":"str","value":v}
 if t is bytes:return{"kind":"bytes","hex":v.hex()}
 if t is tuple:return{"kind":"tuple","items":[typed(x)for x in v]}
 if t is frozenset:return{"kind":"frozenset","items":sorted([typed(x)for x in v],key=lambda x:json.dumps(x,sort_keys=True))}
 if t is types.CodeType:
  fields=("co_argcount","co_posonlyargcount","co_kwonlyargcount","co_nlocals","co_stacksize","co_flags","co_code","co_consts","co_names","co_varnames","co_filename","co_name","co_qualname","co_firstlineno","co_linetable","co_exceptiontable","co_freevars","co_cellvars")
  return{"kind":"code","fields":{n:typed(getattr(v,n))for n in fields}}
 raise TypeError("unsupported complete code field type "+t.__name__)
rows=[]
for n,c in A.items():
 x=marshal.dumps(c);y=marshal.dumps(B[n]);cx=typed(c);cy=typed(B[n])
 rawx=(json.dumps(cx,sort_keys=True,indent=2)+"\n").encode();rawy=(json.dumps(cy,sort_keys=True,indent=2)+"\n").encode()
 rows.append(dict(name=n,python_code_equal=c==B[n],marshal_equal=x==y,marshal_a=pin(x),marshal_b=pin(y),all_typed_fields_equal=cx==cy,typed_a=pin(rawx),typed_b=pin(rawy),same_raw_vm=pin(vr),original_object_unchanged=pre[n]==x,differing_fields=[k for k in cx["fields"]if cx["fields"][k]!=cy["fields"][k]]))
print(json.dumps(dict(schema="r47.fp8-code-identity-marshal-diagnostic.v1",status="DIAGNOSTIC_ONLY",all_original_executable_objects_unchanged=all(x["original_object_unchanged"]for x in rows),all_full_typed_code_fields_equal=all(x["all_typed_fields_equal"]for x in rows),rows=rows,primitive_boundaries=len(boundary["results"]),primitive_negatives=len(boundary["negative_controls"]),models_executed=False,source_gate_executed=False,native_executed=False),sort_keys=True),flush=True)
