#!/usr/bin/env python3
import hashlib,json,stat,sys
from pathlib import Path
OUT=Path("/data/heptatorch-root-current2962-unary216-v1/metadata")
OUT.mkdir()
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
reference="/data/heptatorch-root-f64-matmul-unary-input216-reference-v1/actual/actual-provenance/matmul-report.json"
raw=read(reference);assert pin(raw)==dict(bytes=5002743,sha256="4ecd25ca6423ae548e80ae50ae133417a12d98115161e2a62ec1e7aaa704ab64")
actual=json.loads(raw);assert actual["cases"]==216 and actual["observed_exceptions"]==0 and len(actual["rows"])==216
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
groups=[]
for label,path,source,image,expected in (
 ("2846-persistent","/data/heptatorch-root-f64-unary2846-persistent-v1/unary216/report.json","7654b3317000efa70cb543ddb22d7bccce29790913794edd132b26bbd2eff252","c06f9f950bef9913295bb9e564fbfbc21fafe1a6743cadabacc7e5c774e58cf1",dict(bytes=69335614,sha256="c4e3f804c2411326ba52bbf1428a9fc071393963ebe9d020426457048e1124b1")),
 ("current2962","/data/heptatorch-root-current2962-unary216-v1/native216/report.json","4836bfe73403e3cbd3e46d7f0310d54a0ccf8853095d59b5b79a25421d329441","ef84710a882734b793872a94b959f17e84f3d93e5a9e2305aed9c60d74f03725",None)):
 b=read(path);identity=pin(b)
 if expected is not None:assert identity==expected
 native=json.loads(b);del b
 assert native["status"]=="PASS_FINITE_F64_UNARY_INPUT_MATMUL_AD" and native["cases"]==216 and len(native["rows"])==216 and native["failed"]==[] and native["source"]["sha256"]==source and native["native"]["sha256"]==image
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
  assert len(n["input_nodes"])==len(a["input_nodes"])
  for x,y in zip(n["input_nodes"],a["input_nodes"]):
   assert x["name"]==y["name"];compare(x["snapshot"],y["snapshot"],name+"/"+x["name"])
  for cycle,(xs,ys) in enumerate(zip(n["cycles"],a["cycles"])):
   assert len(xs)==len(ys)
   for x,y in zip(xs,ys):
    assert x["name"]==y["name"] and x.get("absent",False)==y.get("absent",False)
    if not x.get("absent",False):compare(x["gradient"],y["gradient"],name+"/cycle"+str(cycle)+"/"+x["name"])
 assert pin(read(path))==identity
 assert snapshots==5580
 groups.append(dict(label=label,native_report=identity,cases=216,snapshots=snapshots,fields=snapshots*len(FIELDS),differences=diffs,difference_count=len(diffs),source_sha256=source,native_sha256=image))
 del native
assert pin(read(reference))==pin(raw)
report=dict(schema="heptatorch.unary-input216.metadata-diagnostic.v1",status="READ_ONLY_COMPARISON_COMPLETED",groups=groups,reference=pin(raw),audit=AUDIT,actual_PyTorch_pid=actual["actual_process"]["pid"],diagnostic_only=True,pure_replay_done=False,full_raw_qualification=False,native_qualification=False,full_pytorch_rewrite_complete=False)
with (OUT/"report.json").open("x") as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],groups=[{k:v for k,v in x.items() if k!="differences"} for x in groups],report=pin((OUT/"report.json").read_bytes()),diagnostic_only=True)),flush=True)

