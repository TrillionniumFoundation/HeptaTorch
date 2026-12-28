"""Restore only a frozen missing historical controller; preserve and census all declared direct inputs."""
import hashlib,json,os,stat,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def st(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_nlink","st_mode")}
def check(e,whole=False):
 p=Path(e["path"]);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  h=hashlib.sha256();n=0;parts=[]
  while True:
   s=f.read(1024*1024)
   if not s:break
   h.update(s);n+=len(s)
   if whole:parts.append(s)
  z=os.fstat(f.fileno())
 assert st(a)==st(z)==st(p.stat()),e["path"]
 actual=dict(bytes=n,sha256=h.hexdigest());assert actual=={k:e[k]for k in("bytes","sha256")},e["path"]
 return (b"".join(parts)if whole else dict(path=str(p),**actual,stat=st(z)))
def census(rows):
 out=[]
 for e in rows:
  try:out.append(dict(label=e["label"],expected={k:e[k]for k in("path","bytes","sha256")},status="PASS",actual=check(e)))
  except BaseException as ex:out.append(dict(label=e["label"],expected={k:e[k]for k in("path","bytes","sha256")},status="FAIL",error=dict(type=type(ex).__name__,text=str(ex))))
 return out
def main():
 raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw)
 assert q["schema"]=="r47.getw32.full3043.direct-input-exact-recovery.v1"
 out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 req=check(q["request"],True);failed=check(q["preserved_failed_prefix_report"],True)
 assert json.loads(failed)["status"].startswith("FAIL")
 before=census(q["records"]);bp=put(out/"BEFORE.json",before)
 recovered=[];failure=None
 try:
  assert len(q["restore"])==1
  for row in q["restore"]:
   source=row["source"];target=row["target"];assert {k:source[k]for k in("bytes","sha256")}=={k:target[k]for k in("bytes","sha256")}
   assert target["path"]=="/home/qq/HeptaTorch-work/r47-cast-backward-f64-strided-precision-v1/final-actual-v1/full3043-controls/NATIVE_CAST_AUTOGRAD.py"
   assert {k:target[k]for k in("bytes","sha256")}==dict(bytes=14916,sha256="86fca0999f5845c09bf3d4647e1b7d677c89a7dac5999298b508ae39e255e04e")
   data=check(source,True);p=Path(target["path"]);assert not any(x.is_symlink()for x in(p,*p.parents))
   if p.exists():check(target);action="EXISTING_EXACT_BYTES_PRESERVED"
   else:
    p.parent.mkdir(parents=True,exist_ok=True);put(p,data);action="CREATED_MISSING_EXACT_BYTES"
   recovered.append(dict(source=source,target=target,action=action,after=check(target)))
 except BaseException as ex:failure=dict(type=type(ex).__name__,text=str(ex),traceback=traceback.format_exc())
 after=census(q["records"]);ap=put(out/"AFTER.json",after)
 assert check(q["request"],True)==req and check(q["preserved_failed_prefix_report"],True)==failed
 ok=failure is None and all(x["status"]=="PASS"for x in after)
 R=dict(schema="r47.getw32.full3043.direct-input-recovery-report.v1",status="PASS_EXACT_MISSING_INPUT_RECOVERY_AND_DIRECT_PIN_CENSUS"if ok else"FAIL_EXACT_INPUT_RECOVERY_OR_DIRECT_PIN_CENSUS",inputs=dict(path=sys.argv[1],**pin(raw)),request=q["request"],preserved_failed_prefix_report=q["preserved_failed_prefix_report"],before=bp,after=ap,declared_inputs=len(q["records"]),before_failures=[x for x in before if x["status"]!="PASS"],after_failures=[x for x in after if x["status"]!="PASS"],recovery=recovered,failure=failure,scope=q["scope"],elapsed_seconds=time.monotonic()-started,whole_prefix_pass=False,native_executed=False,Torch_executed=False,compiler_executed=False)
 rp=put(out/"REPORT.json",R);put(out/"HANDOFF.json",dict(report=rp,before=bp,after=ap,status=R["status"]));print(json.dumps(dict(report=rp,status=R["status"],remaining_missing=len(R["after_failures"])),sort_keys=True),flush=True)
 return 0 if ok else 1
if __name__=="__main__":raise SystemExit(main())
