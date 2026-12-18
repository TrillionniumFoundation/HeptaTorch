import gzip,hashlib,json,os,re,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(path,want):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete source")
 b=p.read_bytes();z=p.lstat();need(pin(b)==want and len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"whole stable source");return b
current_path="/tmp/HeptaTorch-joint-training3471-H-v1/source-v1/aggregate.hepta"
old_path="/tmp/HeptaTorch-class-index-ce-native-H-v4/paired/build/composed/aggregate.hepta"
current_pin=dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
old_pin=dict(bytes=11225915,sha256="1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c")
current_raw=read(current_path,current_pin);old_raw=read(old_path,old_pin)
F=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",re.M|re.S)
def functions(raw,count):
 matches=list(F.finditer(raw));result={m[1].decode():m[0] for m in matches};need(len(result)==len(matches)==count,"whole unique source census");return result
current=functions(current_raw,3471);old=functions(old_raw,3432)
todo=["private_tensor"];selected={};calls={}
while todo:
 name=todo.pop()
 if name in selected:continue
 need(name in current,"no unresolved source dependency: "+name)
 body=current[name];selected[name]=body
 callees=sorted(set(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body)))
 calls[name]=callees;todo.extend(callees)
need(len(selected)==124,"whole private-tensor transitive closure without stopped leaves")
added=sorted(set(selected)-set(old));changed=sorted(n for n in selected if n in old and selected[n]!=old[n]);same=sorted(n for n in selected if n in old and selected[n]==old[n])
need(added==["owned_rankn_adam_any","owned_rankn_adam_basic","owned_rankn_adam_counts","owned_rankn_adam_geometry","owned_rankn_adam_leaf","owned_rankn_adam_plain","owned_rankn_adam_previous_private_tensor"] and changed==["private_tensor"] and len(same)==116,"complete difference domain")
alias=selected["owned_rankn_adam_previous_private_tensor"]
before=b"fn owned_rankn_adam_previous_private_tensor("
after=b"fn private_tensor("
need(alias.count(before)==1 and alias.replace(before,after,1)==old["private_tensor"],"whole original private entry preserved under exact declaration rename")
report=dict(schema="heptatorch.class-index-ce.joint3471.complete-private-source-closure.v1",status="PASS_COMPLETE_SOURCE_CLOSURE_CAPTURE_ONLY",source=current_pin,source_path=current_path,predecessor_source=old_pin,predecessor_path=old_path,root="private_tensor",no_stopped_leaves=True,missing=[],calls=calls,current_bodies={n:b.decode() for n,b in sorted(selected.items())},predecessor_bodies={n:old[n].decode() for n in sorted(selected) if n in old},added=added,changed=changed,unchanged=same,whole_private_predecessor_declaration_inverse=True,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
need(read(current_path,current_pin)==current_raw and read(old_path,old_pin)==old_raw,"both complete sources reread")
out=Path("/tmp/HeptaTorch-ce-joint3471-private-source-closure-v1");out.mkdir(parents=True,exist_ok=False)
raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();compressed=gzip.compress(raw,compresslevel=9,mtime=0)
need(gzip.decompress(compressed)==raw,"whole lossless transport")
for name,b in (("complete-private-closure.json",raw),("complete-private-closure.json.gz",compressed)):
 with (out/name).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
summary=dict(status=report["status"],complete_current_functions=len(selected),complete_predecessor_functions=len(report["predecessor_bodies"]),unchanged=len(same),added=len(added),changed=changed,report=pin(raw),gzip=pin(compressed),native_executed=False,Torch_executed=False)
with (out/"summary.json").open("x") as f:json.dump(summary,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(summary,sort_keys=True),flush=True)
