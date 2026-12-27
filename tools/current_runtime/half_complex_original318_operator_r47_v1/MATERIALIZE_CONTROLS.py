"""Create complete original318 controls with an explicit operator overlay; never execute a task."""
import argparse,ast,hashlib,json,os,sys
from pathlib import Path
PARENT_MANIFEST={"bytes":2853,"sha256":"17123c689d80fb451336e42f6d138be822a59d940bf5e02f14bbb180dce6e749"}
OVERLAY=("GENERIC_SOURCE_CHAIN.py","OPERATOR_RECORDS.py","LOCAL_TASK_STAGE_ENTRY.py","RUN_LOCAL_TASK.py","SOURCE_COLD_BINDING.py","PREPARE_CONTROLS.py")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"nonsymlink path")
 b=p.read_bytes()
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input pin "+str(p))
 return b
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--base-controls",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B")
 here=Path(os.path.abspath(__file__)).parent;base=Path(os.path.abspath(a.base_controls));out=Path(os.path.abspath(a.output))
 need(not out.exists(),"fresh output")
 for q in(here,base):need(q!=out and q not in out.parents and out not in q.parents,"separate output")
 parent_raw=read(base/"PACKAGE_MANIFEST.json",PARENT_MANIFEST);P=json.loads(parent_raw)
 lock=json.loads(read(here/"LOCK.json"));manifest_raw=read(here/"PACKAGE_MANIFEST.json",lock["manifest"]);M=json.loads(manifest_raw)
 files={}
 for name,e in P["files"].items():
  need(not Path(name).is_absolute()and ".."not in Path(name).parts,"safe member");files[name]=read(base/name,e)
 for name in OVERLAY:files[name]=read(here/name,M["files"][name])
 for name,b in files.items():
  if name.endswith(".py"):ast.parse(b,filename=name)
 manifest=dict(schema="r47.original318.operator-controls.v1",files={n:pin(b)for n,b in files.items()},parent_manifest=PARENT_MANIFEST)
 mb=enc(manifest);files["PACKAGE_MANIFEST.json"]=mb
 files["LOCK.json"]=enc(dict(schema="r47.original318.operator-controls-lock.v1",manifest=pin(mb),status="AWAIT_ACTUAL_FINAL_GENERIC_SOURCE_AND_COLD",native_executed=False))
 out.mkdir(parents=True,exist_ok=False);rows={}
 for name,b in files.items():
  q=out/"controls"/name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(read(q)==b,"output readback");rows[name]=dict(path=str(q),**pin(b))
 R=dict(status="PASS_ORIGINAL_CONTROLS_PLUS_EXPLICIT_OPERATOR_OVERLAY_ONLY",files=rows,parent_manifest=PARENT_MANIFEST,
  original_controller_unchanged=pin(files["NATIVE_LOW_RANK_HALF318.py"])=={"bytes":24677,"sha256":"c1090e9bbd6ceb281bef409b30e5d5fa3927d189a056c6a829874542b8c4edf6"},
  compiler_executed=False,native_executed=False,actual_source=None,actual_cold=None,actual318=None)
 need(R["original_controller_unchanged"],"original controller exact identity")
 rb=enc(R)
 with(out/"REPORT.json").open("xb")as f:f.write(rb);f.flush();os.fsync(f.fileno())
 need(read(out/"REPORT.json")==rb,"report readback");print(json.dumps(dict(status=R["status"],report=dict(path=str(out/"REPORT.json"),**pin(rb))),sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
