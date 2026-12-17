#!/usr/bin/env python3
import hashlib,json,os,stat,sys
from pathlib import Path
OUT=Path("/data/heptatorch-root-input54-metadata-diagnostic-v1");OUT.mkdir()
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("diagnostic cannot start processes")
 if event=="import" and args and str(args[0]).split(".")[0]=="torch":
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("diagnostic cannot import Torch")
sys.addaudithook(audit)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return b
reference="/data/heptatorch-root-f64-matmul-clone-input54-reference-v1/actual/actual-provenance/matmul-report.json"
raw=read(reference);assert pin(raw)==dict(bytes=1268067,sha256="32ba12a87f9ed21f5f39c255042adf41fbb50d640eff20cfc175ddeb57ebde16")
actual=json.loads(raw);assert actual["status"]=="OBSERVED_ALL54_ACTUAL_FIXED_TORCH_MATMUL" and actual["cases"]==54 and actual["observed_exceptions"]==0
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
groups=[]
for label,path,source,image in (
 ("2845-persistent","/data/heptatorch-root-f64clone-input2845-persistent-v1/normal54/report.json","454104bf3d053f63a24ebf3604c83a5ecfe63b0385398beb0d1afac8db7b05d5","9d7f57b6b086d03b9de2dd44fd9af6b1b399c26f2f5f03b1874bfec847c8239e"),
 ("2846-persistent","/data/heptatorch-root-f64-unary2846-persistent-v1/clone54/report.json","7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252","c06f9f950bef9913295bb9e564fbfbc21fafe1a6743cadabacc7e5c774e58cf1")):
 b=read(path);identity=pin(b);native=json.loads(b);del b
 assert native["status"]=="PASS_FINITE_F64_MATMUL_LEAF_AD" and native["cases"]==54 and native["failed"]==[] and native["source"]["sha256"]==source and native["native"]["sha256"]==image
 diffs=[];snapshots=0
 def compare(a,b,where):
  global snapshots
  snapshots+=1
  for key in FIELDS:
   if key not in a or key not in b or a[key]!=b[key]:diffs.append(dict(where=where,field=key,native=a.get(key),actual=b.get(key)))
 for n,a in zip(native["rows"],actual["rows"]):
  assert n["name"]==a["name"] and n["spec"]==a["spec"] and len(n["cycles"])==len(a["cycles"])==3
  name=n["name"]
  assert len(n["before"])==len(a["before"])==2
  for i,(x,y) in enumerate(zip(n["before"],a["before"])):compare(x,y,name+"/before/"+str(i))
  for key in ("matmul_before_tail","output_before_retain","output_after_retain"):compare(n[key],a[key],name+"/"+key)
  assert len(n["tail_outputs"])==len(a["tail_outputs"])==2
  for i,(x,y) in enumerate(zip(n["tail_outputs"],a["tail_outputs"])):compare(x,y,name+"/tail/"+str(i))
  assert len(n["input_clones"])==len(a["input_clones"])
  for x,y in zip(n["input_clones"],a["input_clones"]):
   assert x["name"]==y["name"];compare(x["snapshot"],y["snapshot"],name+"/"+x["name"])
  for cycle,(xs,ys) in enumerate(zip(n["cycles"],a["cycles"])):
   assert len(xs)==len(ys)
   for x,y in zip(xs,ys):
    assert x["name"]==y["name"] and x.get("absent",False)==y.get("absent",False)
    if not x.get("absent",False):compare(x["gradient"],y["gradient"],name+"/cycle"+str(cycle)+"/"+x["name"])
 assert pin(read(path))==identity
 groups.append(dict(label=label,native_report=identity,cases=54,snapshots=snapshots,fields=snapshots*len(FIELDS),differences=diffs,difference_count=len(diffs),source_sha256=source,native_sha256=image))
 del native
assert pin(read(reference))==pin(raw)
report=dict(schema="heptatorch.clone-input54.metadata-diagnostic.v1",status="READ_ONLY_COMPARISON_COMPLETED",groups=groups,reference=pin(raw),audit=AUDIT,actual_PyTorch_pid=actual["actual_process"]["pid"],diagnostic_only=True,pure_replay_done=False,full_raw_qualification=False,native_qualification=False,full_pytorch_rewrite_complete=False)
with (OUT/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],groups=[{k:v for k,v in x.items() if k!="differences"} for x in groups],report=pin((OUT/"report.json").read_bytes()),diagnostic_only=True)),flush=True)
