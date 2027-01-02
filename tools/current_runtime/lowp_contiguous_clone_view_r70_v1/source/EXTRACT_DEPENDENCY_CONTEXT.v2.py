import hashlib,json,re,resource,signal
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
p=Path("/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/source/package/source82/tools/current_runtime/source")
b=(p/"runtime.hepta").read_bytes()
assert hashlib.sha256(b).hexdigest()=="c7e29b87f2341185639bb8fd4fc63b63b583802e186b39c05c87baa3f11f36fd"
ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",b,re.M))
fs={m[1].decode():b[m.start():(ms[i+1].start() if i+1<len(ms) else len(b))] for i,m in enumerate(ms)}
calls={n:sorted(set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',body))) for n,body in fs.items()}
defs={}
units={}
for u in sorted((p/"units").glob("*.hepta")):
 raw=u.read_text();entries=re.findall(r"^fn ([A-Za-z0-9_]+)\([^\n]* entry\(",raw,re.M)
 exts=re.findall(r"^fn ([A-Za-z0-9_]+)\([^\n]* external\(\)",raw,re.M)
 for n in entries:
  if u.name not in ("rng03.hepta","owners.hepta"):
   assert n not in defs,n
   defs[n]=u.name
 units[u.name]={"defined":len(entries),"external":len(exts),"declarations":len(entries)+len(exts),"calls":sorted(set(defs.get(x,"?") for n in entries for x in calls.get(n,[])))}
names=["native_half_cast_fill_audit_r47_v1","normalization_cast_maybe_direct_r46_v1","normalization_cast_backward_r46_v1","halfclone2806_clone_structure","normalization_cast_graph_r46_v1","half_view_direct_backward_selected_r47_v1","rankn_previous_valid","dptr","getw","typedview2765_view_valid"]
rootnames=["halfclone2806_clone_structure","normalization_cast_graph_r46_v1","half_view_direct_backward_selected_r47_v1"]
seen=set()
def visit(n,path):
 assert n not in path,("recursion",path,n)
 if n in seen:return
 seen.add(n)
 for c in calls.get(n,[]):visit(c,path+[n])
for n in rootnames:visit(n,[])
report={"names":[{"name":n,"unit":defs[n],"unit_counts":{k:units[defs[n]][k]for k in["defined","external","declarations"]},"calls":calls[n]}for n in names],"closure":{"count":len(seen),"names":sorted(seen),"target_intersection":sorted(set(names[:3])&seen)},"units":{n:{k:v[k]for k in["defined","external","declarations"]}for n,v in units.items()}}
out=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1/DEPENDENCY_CONTEXT.v2.json")
raw=(json.dumps(report,indent=2,sort_keys=True)+"\n").encode();out.write_bytes(raw);assert out.read_bytes()==raw
print(json.dumps({"path":str(out),"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"names":report["names"],"closure_count":len(seen),"targets":report["closure"]["target_intersection"]}))
