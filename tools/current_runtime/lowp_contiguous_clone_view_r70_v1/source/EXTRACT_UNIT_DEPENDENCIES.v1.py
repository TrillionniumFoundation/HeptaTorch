import hashlib,json,re,resource,signal,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=Path("/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/source/package")
br=(root/"tools/current_runtime/build.py").read_bytes();assert hashlib.sha256(br).hexdigest()=="64e525f4977b0f942df1c47b09044d4b998f1e35df0c7c964f53dd63c4db8b3d"
B=types.ModuleType("original");B.__file__=str(root/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
source=root/"source82/tools/current_runtime/source";m=json.loads((source/"manifest.json").read_bytes());parsed={}
providers={}
for u in m["units"]:
 q=B.parse_source((source/u["path"]).read_bytes(),unit=True);parsed[u["name"]]=q
 for n in q["exports"]:providers[n]=u["name"]
deps={n:sorted(set(providers[x]for x in q["imports"]))for n,q in parsed.items()}
selected=["normalization_cast_low_r46_v1","scan3920v1_03","scan3920v1_11","normalization_cast_high_r46_v1"]
def closure(n):
 out=set();todo=list(deps[n])
 while todo:
  k=todo.pop()
  if k not in out:out.add(k);todo+=deps[k]
 return sorted(out)
r={"dependencies":deps,"selected":[{"unit":n,"transitive":closure(n)}for n in selected]}
raw=(json.dumps(r,indent=2,sort_keys=True)+"\n").encode();o=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/UNIT_DEPENDENCIES.json");o.write_bytes(raw);assert o.read_bytes()==raw
print(json.dumps({"path":str(o),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"selected":r["selected"]}))
