import sys
AUDIT={"process_attempts":0,"Torch_import_attempts":0}
def audit(event,arguments):
 if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn","pty.spawn"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("no child in actual observation reader")
 if event=="import" and (arguments[0]=="torch" or arguments[0].startswith("torch.")):
  AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("no Torch in actual observation reader")
sys.addaudithook(audit)
import gzip,hashlib,json,os,stat
from pathlib import Path
R=Path("/data/heptatorch-halfmatmul192-fixed215-reference-v1")
OUT=Path("/data/heptatorch-halfmatmul192-actual-observation-read-v1")
OUT.mkdir(exist_ok=False);(OUT/"source.py").write_text(sys.orig_argv[-1])
inputs={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,expected=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary exact actual input")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole original")
 value=pin(b)
 if expected is not None:need(value==expected,"whole fixed original pin")
 inputs[str(p)]=dict(**value,mode=stat.S_IMODE(a.st_mode))
 return b
raw=read(R/"actual192/reference/matmul192-report.json",dict(bytes=131114,sha256="691ab55a82d7a330c53edeb35aa494a476da635f93b3c832e10f21ba041cb69a"))
report=json.loads(raw)
plan=json.loads(read(R/"source/cases.json",dict(bytes=276528,sha256="67452f0146553f6a6870faba91a9dbadcb524a0c343400a5321d87e31a59a7d4")))
need(report["status"]=="PASS_ACTUAL_FIXED_TORCH_HALF_MATMUL192" and report["errors"]==[] and len(report["rows"])==len(plan["cases"])==192,"all exact actual cases")
rows=[]
for index,entry in enumerate(report["rows"]):
 p=Path(entry["path"]);need(p.parent==R/"actual192/reference/matmul192" and entry["index"]==index,"original complete case path")
 data=read(p,entry["compressed"]);decoded=gzip.decompress(data);need(pin(decoded)==entry["decoded"],"entire decoded original case")
 row=json.loads(decoded);need(row["recipe"]==plan["cases"][index] and row["status"]=="PASS_NORMAL_ACTUAL_TORCH_HALF_MATMUL","exact actual recipe")
 r=row["recipe"]
 rows.append(dict(index=index,name=r["name"],geometry=r["geometry"],dtype=r["dtype"],requires=[r["a"]["requires"],r["b"]["requires"]],retain=r["retain"],shared=r["shared"],forward_versions=[t["version"] for t in row["forward"]],gradients=[[[g["role"],g["tensor"]["version"],g["tensor"]["strides"],g["tensor"]["is_view"]] for g in x["gradients"]] for x in row["rounds"]]))
for p,x in list(inputs.items()):
 old=dict(x);read(p,{k:x[k] for k in ("bytes","sha256")});need(inputs[p]==old,"all original inputs unchanged")
need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"entire reader audit")
result=dict(status="PASS_COMPLETE_ACTUAL192_VERSION_OBSERVATION_READ",cases=192,actual_pid=report["actual_pid"],original_numerical_report=pin(raw),rows=rows,audit=AUDIT)
table=(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n").encode()
(OUT/"observations.json").write_bytes(table)
ledger=(json.dumps(dict(inputs=inputs,actual_source_pin=pin(sys.orig_argv[-1].encode()),processes_started=0,Torch_executed=False),sort_keys=True,indent=2)+"\n").encode();(OUT/"input-ledger.json").write_bytes(ledger)
print(json.dumps(dict(status=result["status"],observations=pin(table),ledger=pin(ledger),inputs=len(inputs),audit=AUDIT)),flush=True)
