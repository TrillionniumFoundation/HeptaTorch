"""Seal the full d200 finite-run record, retaining its eight failures."""
import gzip,hashlib,io,json,os,stat,tarfile
from pathlib import Path
W=Path(__file__).resolve().parent;OUT=W/"d200-record-seal-v1"
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(s):return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def main():
 OUT.mkdir(exist_ok=False)
 names=["run.py","record_tools.py","freeze_matrix.py","matrix.json","execute.py","d200-failure-summary.json"]
 files=[W/x for x in names]+list((W/"bindings/heptatorch").glob("*.py"))
 for name in ("d200-actual-v1","d200-control-v1","candidate-source-review-v1","dispatch-review-d200-v1"):
  files += [p for p in (W/name).rglob("*") if p.is_file()]
 files=sorted(set(files));rows=[]
 for p in files:
  s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink();b=p.read_bytes();assert physical(s)==physical(p.stat())
  rows.append(dict(path=p.relative_to(W).as_posix(),mode=stat.S_IMODE(s.st_mode),physical=physical(s),**pin(b)))
 by={r["path"]:r for r in rows};report=json.loads((W/"d200-actual-v1/report.json").read_bytes());assert report["status"]=="FAIL" and report["passed"]==0 and report["total"]==8 and report["total_checks"]==114 and report["total_frames"]==198
 for name,value in report["inputs_before"].items():
  try:rel=Path(name).relative_to(W).as_posix()
  except ValueError:assert value["sha256"]=="d20031012872148aa35fe3a9f21ba43ead4a3c310fe9ef3b0d381f5ebe818a56";continue
  assert {k:by[rel][k] for k in ("bytes","sha256","physical")}==value
 mr=enc(dict(schema="heptatorch.scalar-view.d200.finite-originals.v1",files=rows,original_root=str(W),scope="All frozen sources, eight actual case records, whole controller and saved source-review records; executable supplied externally."))
 (OUT/"manifest.json").write_bytes(mr);a=OUT/"originals.tar.gz"
 with a.open("xb") as target,gzip.GzipFile(fileobj=target,mode="wb",mtime=0,filename="",compresslevel=6) as gz,tarfile.open(mode="w|",fileobj=gz) as tf:
  t=tarfile.TarInfo("manifest.json");t.size=len(mr);t.mode=0o644;tf.addfile(t,io.BytesIO(mr))
  for p,row in zip(files,rows,strict=True):
   b=p.read_bytes();assert pin(b)=={k:row[k] for k in ("bytes","sha256")};t=tarfile.TarInfo("originals/"+row["path"]);t.size=len(b);t.mode=row["mode"];tf.addfile(t,io.BytesIO(b))
 seen=set()
 with tarfile.open(a,"r|gz") as tf:
  for t in tf:
   b=tf.extractfile(t).read()
   if t.name=="manifest.json":assert b==mr;continue
   rel=t.name[10:];row=by[rel];assert t.name.startswith("originals/") and t.mode==row["mode"] and pin(b)=={k:row[k] for k in ("bytes","sha256")} and b==(W/rel).read_bytes();seen.add(rel)
 assert seen==set(by)
 result=dict(status="COMPLETE_D200_FINITE_FAILURE_RECORD_SEALED",files=len(rows),logical_bytes=sum(x["bytes"] for x in rows),archive=pin(a.read_bytes()),manifest=pin(mr),recorded_passed=0,recorded_failed=8,native_image_embedded=False)
 (OUT/"result.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
