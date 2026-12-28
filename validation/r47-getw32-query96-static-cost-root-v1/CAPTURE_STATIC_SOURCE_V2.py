import ast,hashlib,json,pathlib,re,resource,signal
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
base=pathlib.Path("/home/qq/HeptaTorch-work/r47-getw32-complete-source-numeric-v1/proposal-v2/candidate")
out=pathlib.Path("/home/qq/HeptaTorch-work/r47-getw32-query96-root-v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
prior=(out/"STATIC_EXTRACTION.json").read_bytes();assert pin(prior)==dict(bytes=123128,sha256="0ae2c30f7c7a8417d18f861a969fdee9fe80c0261f05bc26b8b435103b0b221d")
R=json.loads(prior);raw=(base/"source82/tools/current_runtime/source/runtime.hepta").read_bytes();assert pin(raw)=={k:R["runtime"][k]for k in("bytes","sha256")}
starts=list(re.finditer(rb"(?m)^fn ([A-Za-z0-9_]+)\(",raw));defs={m.group(1).decode():raw[m.start():(starts[i+1].start()if i+1<len(starts)else len(raw))]for i,m in enumerate(starts)}
extra={}
for n in["native_f32_graph_external_owner_r46_v1","publicinspect_lookup_v1","so_slot_lookup","so_uget"]:
 b=defs[n];extra[n]=dict(whole_utf8=b.decode(),**pin(b),calls=sorted(set(x.decode()for x in re.findall(rb'"function":"([^"]+)"',b))))
C={}
for group in["client14","canonical-client14"]:
 b=(base/group/"heptatorch/_tensor.py").read_bytes();assert pin(b)=={k:R["clients"][group]["source"][k]for k in("bytes","sha256")}
 ls=b.splitlines(keepends=True);t=ast.parse(b);rows={}
 for cls in t.body:
  if not isinstance(cls,ast.ClassDef):continue
  for f in cls.body:
   if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))and("graph"in f.name or cls.name=="_OwnedGraphNativeSession"):
    v=b"".join(ls[f.lineno-1:f.end_lineno]);rows[cls.name+"."+f.name]=dict(whole_utf8=v.decode(),**pin(v),line=f.lineno)
 C[group]=rows
V=dict(scope=R["scope"],prior=dict(path=str(out/"STATIC_EXTRACTION.json"),**pin(prior)),runtime=R["runtime"],functions=extra,client_methods=C)
data=(json.dumps(V,sort_keys=True,indent=2)+"\n").encode();p=out/"STATIC_EXTRACTION_V2.json"
with p.open("xb")as f:f.write(data)
assert p.read_bytes()==data
print(json.dumps(dict(report=dict(path=str(p),**pin(data)),functions=extra,client_method_names={g:{n:dict(bytes=e["bytes"],line=e["line"])for n,e in rows.items()}for g,rows in C.items()},canonical_selected={n:e for n,e in C["canonical-client14"].items()if n.endswith(".exchange")or("sync"in n and"graph"in n)}),sort_keys=True))
print("\nQUERY96_ACTION2_PREFIX\n"+"\n".join(R["functions"]["native_f32_owned_graph_query_r46_v1"]["whole_utf8"].splitlines()[:80]))
