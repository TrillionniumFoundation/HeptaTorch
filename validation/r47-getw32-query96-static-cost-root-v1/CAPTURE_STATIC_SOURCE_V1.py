import ast,hashlib,json,pathlib,re,resource,signal
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
base=pathlib.Path("/home/qq/HeptaTorch-work/r47-getw32-complete-source-numeric-v1/proposal-v2/candidate")
out=pathlib.Path("/home/qq/HeptaTorch-work/r47-getw32-query96-root-v1");out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
p=base/"source82/tools/current_runtime/source/runtime.hepta";raw=p.read_bytes()
assert pin(raw)==dict(bytes=15627348,sha256="9a7ad540cbfd7c338be8249ae9663ccb3968e232568f787d0c5b594eee05e54a")
starts=list(re.finditer(rb"(?m)^fn ([A-Za-z0-9_]+)\(",raw));defs={m.group(1).decode():raw[m.start():(starts[i+1].start()if i+1<len(starts)else len(raw))]for i,m in enumerate(starts)}
functions={}
for n in["native_f32_owned_graph_query_r46_v1","publicinspect_view_v1","getw","object_address","so_data_base"]:
 b=defs[n];functions[n]=dict(whole_utf8=b.decode(),**pin(b),calls=sorted(set(x.decode()for x in re.findall(rb'"function":"([^"]+)"',b))))
clients={}
for group,count,sha in[("client14",188828,"9722accc53865f835376aac31c68de63c697aa6fb1d352484c91447b3fd179e8"),("canonical-client14",136713,"54b6e14f1e32ecb61549d64a252353d3356375b970b03bc9b9224de0c56a75ae")]:
 p=base/group/"heptatorch/_tensor.py";b=p.read_bytes();assert pin(b)==dict(bytes=count,sha256=sha)
 t=ast.parse(b);ls=b.splitlines(keepends=True);rows={}
 for cls in t.body:
  if not isinstance(cls,ast.ClassDef):continue
  for f in cls.body:
   if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))and(("graph"in f.name and"owned"in f.name)or(cls.name=="_OwnedGraphNativeSession"and f.name=="request")):
    data=b"".join(ls[f.lineno-1:f.end_lineno]);rows[cls.name+"."+f.name]=dict(whole_utf8=data.decode(),**pin(data),line=f.lineno)
 clients[group]=dict(source=dict(path=str(p),**pin(b)),methods=rows)
R=dict(scope="READ_ONLY_STATIC_QUERY96_SOURCE_EXTRACTION_NOT_PERFORMANCE",runtime=dict(path=str(base/"source82/tools/current_runtime/source/runtime.hepta"),**pin(raw)),function_count=len(defs),functions=functions,clients=clients)
data=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();rp=out/"STATIC_EXTRACTION.json"
with rp.open("xb")as f:f.write(data)
assert rp.read_bytes()==data
print(json.dumps(dict(report=dict(path=str(rp),**pin(data)),function_summary={n:dict(bytes=e["bytes"],sha256=e["sha256"],calls=e["calls"])for n,e in functions.items()},client_methods={g:e["methods"]for g,e in clients.items()}),sort_keys=True),flush=True)
q=functions["native_f32_owned_graph_query_r46_v1"]["whole_utf8"].splitlines()
hits=[i for i,s in enumerate(q)if "action"in s or "subtype"in s or "subkind"in s or("value"in s and re.search(r':\s*2\}',s))]
seen=set()
for i in hits:
 for j in range(max(0,i-2),min(len(q),i+4)):
  if j not in seen:seen.add(j);print(str(j+1)+": "+q[j])
 if len(seen)>110:break
