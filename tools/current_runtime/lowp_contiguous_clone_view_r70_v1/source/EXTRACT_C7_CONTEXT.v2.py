import hashlib,json,re,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
root=Path("/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/source")
old=Path("/home/qq/HeptaTorch-work/precision-sum-view-backward-repair-r69-v1/complete113-on-C8-v1/package/source82/tools/current_runtime/source/runtime.hepta")
runtime=root/"package/source82/tools/current_runtime/source/runtime.hepta"
out=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1")
out.mkdir(exist_ok=True)
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def funcs(b):
 ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\(",b,re.M))
 return {m[1].decode():b[m.start():(ms[i+1].start() if i+1<len(ms) else len(b))] for i,m in enumerate(ms)}
ob=old.read_bytes();nb=runtime.read_bytes()
assert pin(ob)["sha256"]=="3c6fc5a6d3bdb4f2b84001abe7526a6e613fcca776e8fe55324f370ab4d1113b"
assert pin(nb)=={"bytes":16412213,"sha256":"c7e29b87f2341185639bb8fd4fc63b63b583802e186b39c05c87baa3f11f36fd","git_blob_sha":pin(nb)["git_blob_sha"]}
of=funcs(ob);nf=funcs(nb)
names=["native_half_cast_fill_audit_r47_v1","normalization_cast_maybe_direct_r46_v1","normalization_cast_backward_r46_v1"]
dependencies=["halfclone2806_clone_structure","normalization_cast_graph_r46_v1","half_view_direct_backward_selected_r47_v1","rankn_previous_valid","dptr","getw"]
rows=[]
for n in names+dependencies:
 assert of[n]==nf[n],n
 rows.append({"name":n,"before_3c":of[n].decode(),"before_c7":nf[n].decode(),"pin":pin(nf[n]),"same_bytes":True})
units=[]
for p in sorted((root/"package/source82/tools/current_runtime/source/units").glob("*.hepta")):
 b=p.read_bytes(); names2=re.findall(rb"^fn ([A-Za-z0-9_]+)\(",b,re.M)
 target=[n for n in names+dependencies if n.encode() in names2]
 if target: units.append({"path":str(p),"relative":str(p.relative_to(root/"package")),"pin":pin(b),"declared":len(names2),"targets":target,"first_lines":b.decode().splitlines()[:6]})
files=[{"path":str(p.relative_to(root/"package")),"bytes":p.stat().st_size} for p in sorted((root/"package").rglob("*")) if p.is_file()]
report={"schema":"heptatorch.lowp-contiguous.clone-view.c7-source-context.v1","runtime_old":pin(ob),"runtime_new":pin(nb),"functions":rows,"units":units,"file_inventory":files,"source_only":True,"native_execution":False}
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
p=out/"C7_COMPLETE_ORIGINAL_CONTEXT.v2.json";p.write_bytes(raw);assert p.read_bytes()==raw
print(json.dumps({"path":str(p),"pin":pin(raw),"targets":names,"equal":True,"units":units,"files":len(files),"entry":pin((root/"ENTRY.py").read_bytes()),"profile_paths":[str(root/"package"/x["path"]) for x in files if x["path"].endswith("PROFILE.json")]}))
