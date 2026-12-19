"""Derive only source/projection identities while keeping original projection code and budgets."""
from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys
ROOT=Path("/tmp/HeptaTorch-scan3924-native-H-v2")
OLD=Path("/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/projection-package")
GEN=Path("/tmp/HeptaTorch-scanad3924-common-graph-H-v2/generated")
PARENT=Path("/tmp/HeptaTorch-storage-growth3845-paired-native-H-v1/actual/source/aggregate.hepta")
BASE=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis")
CANONICAL=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/canonical800.hepta")
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def gid(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
INPUTS={}
def read(p,want=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"ordinary input");b=p.read_bytes();need(ident(s)==ident(p.lstat())and len(b)==s.st_size,"stable input")
 if want is not None:need(pin(b)==want,"whole pin "+str(p))
 row=dict(**pin(b),identity=ident(s));need(str(p)not in INPUTS or INPUTS[str(p)]==row,"unchanged input");INPUTS[str(p)]=row;return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"whole output readback")
def mod(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked interpreter");os.umask(0o022);ROOT.mkdir(exist_ok=False)
 lockraw=read(OLD/"source-lock.json",dict(bytes=2889,sha256="b46e3ea51ea0bf5eebda5e64417db0beadd608b3401f47caa67df7786d2b7974"));lock=json.loads(lockraw)
 need({p.name for p in OLD.iterdir()}=={r["path"]for r in lock["files"]}|{"source-lock.json"},"closed original package")
 files={r["path"]:read(OLD/r["path"],{k:r[k]for k in("bytes","sha256")})for r in lock["files"]}
 policy=json.loads(files["policy.json"]);parent=read(PARENT,{k:policy["source"][k]for k in("bytes","sha256")})
 source_index_raw=read(GEN.parent/"source/source-index.json",dict(bytes=1385,sha256="eee8668c71263bb4e8d4b24eae0a29191e91ec1e2e5daaa09b78a06eabf96943"))
 source_index=json.loads(source_index_raw)
 for name,want in source_index["files"].items():read(GEN.parent/"source"/name,want)
 report_raw=read(GEN/"report.json");report=json.loads(report_raw)
 need(report["status"]=="PASS_COMPLETE_PUBLIC_GRAPH_SOURCE_ONLY"and report["complete_parent_inverse"]and report["complete_private_math_inverse"]and report["functions"]==3924 and report["common_function_bodies"]==78 and report["complete_fork_inverses"]==40 and report["changed_private_math_functions"]==["cumprodad3845_lane"],"complete current3924-v2 source gate")
 need(report["private_math"]==dict(bytes=61645,sha256="30ff7e040474850f52f2df84e7ac45c5cacf970786de6366957bfae3375bedcb")and report["all_inputs_unchanged"]and not report["native_runtime_executed"],"complete explicit18 math successor and source-only evidence")
 full=read(GEN/"aggregate.hepta",report["source"])
 BPATH=BASE/"package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1"
 read(BPATH/"build_portable.py",policy["original_builder"]);B=mod(BPATH/"build_portable.py","scan3924_original_builder");P=mod(OLD/"basis-project.py","scan3924_original_graph")
 owners=read(BPATH/"owners.hepta",policy["owners"]);rng=read(BPATH/"rng03.hepta",policy["rng03"])
 def projected(raw):
  modules,definitions,edges,roots,reached=P.graph(B,raw,owners,rng)
  return raw[:raw.index(b"fn ")]+b"".join(b for n,b in modules["core"]["definitions"].items()if("core",n)in reached)
 old=projected(parent);new=projected(full);need(pin(old)=={k:policy["original_projection"][k]for k in("bytes","sha256")},"complete original projection")
 changed=json.loads(files["policy.json"]);changed["source"]={**pin(full),"functions":3924};changed["original_projection"]={**pin(new),"functions":B.parse_source(new)["functions"]}
 need(all(changed[k]==policy[k]for k in policy if k not in("source","original_projection")),"all projection requirements and budgets unchanged")
 body=js(changed);out=ROOT/"projection-package"
 newlock=json.loads(lockraw);row=next(r for r in newlock["files"]if r["path"]=="policy.json");oldrow=dict(row);row.update(**pin(body),git_blob=gid(body))
 recovered=json.loads(js(newlock));next(r for r in recovered["files"]if r["path"]=="policy.json").update(oldrow);need(js(recovered)==lockraw,"entire lock inverse")
 reverse=json.loads(body);reverse["source"]=policy["source"];reverse["original_projection"]=policy["original_projection"];need(js(reverse)==files["policy.json"],"entire policy inverse")
 for n,b in {**files,"policy.json":body,"source-lock.json":js(newlock)}.items():save(out/n,b)
 canonical=B.parse_source(read(CANONICAL,{k:policy["canonical"][k]for k in("bytes","sha256")}))["definitions"]
 parentf=B.parse_source(parent)["definitions"];newf=B.parse_source(full)["definitions"];changed800=[n for n in canonical if parentf[n]!=newf[n]]
 need(set(changed800)<=set(report["changed_parent_functions"]),"selected800 changes are declared hooks")
 proof=dict(status="PASS_EXACT3924_SOURCE_AND_PROJECTION_IDENTITY_DERIVATION",source=pin(full),parent=pin(parent),original_projection=pin(new),original_projection_functions=changed["original_projection"]["functions"],projection_lock=pin(js(newlock)),unchanged12files={n:pin(b)for n,b in files.items()if n!="policy.json"},policy_inverse=dict(original=pin(files["policy.json"]),derived=pin(body),changed_fields=["source","original_projection"]),complete_lock_inverse=True,original_budgets=policy["budgets"],selected800_changed_functions=changed800,selected800_unchanged=800-len(changed800),source_derivation=pin(report_raw),source_index=pin(source_index_raw),native_executed=False,numeric_qualification=False)
 for p,r in list(INPUTS.items()):read(Path(p),{k:r[k]for k in("bytes","sha256")})
 proof["inputs"]=INPUTS;proof["all_inputs_unchanged"]=True;save(ROOT/"projection-derivation.json",js(proof));print(json.dumps({k:v for k,v in proof.items()if k not in("inputs","unchanged12files")},sort_keys=True),flush=True)
if __name__=="__main__":main()
