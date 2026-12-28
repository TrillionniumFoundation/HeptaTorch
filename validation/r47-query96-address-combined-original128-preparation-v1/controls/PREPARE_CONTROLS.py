"""Create exact paired128 controls and execute complete syntax/custody checks; no native."""
import argparse,ast,hashlib,json,os,stat,sys,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)==ident(e);return b
def put(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 assert not p.exists()and not p.is_symlink()
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
def main():
 a=argparse.ArgumentParser();a.add_argument("--bundle",type=Path,required=True);args=a.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 index=json.loads(args.bundle.read_bytes());assert index["schema"]=="r47.query96.combined128.control-transport.v1"
 raw=b"".join(read(e)for e in index["parts"]);assert pin(raw)==index["whole"]
 q=json.loads(raw);assert q["schema"]=="r47.query96.combined128.control-materialization.v1"and q["output"]==index["output"]
 out=Path(q["output"]);assert not out.exists();out.mkdir(parents=True)
 report=dict(status="CHECKING",native_executed=False,compiler_executed=False,Torch_executed=False,SOURCE_executed=False)
 try:
  root=Path(q["controls"]);assert root.is_absolute()and not any(x.is_symlink()for x in(root,*root.parents))
  root.mkdir(parents=True,exist_ok=True);written={};existing={}
  assert len(q["files"])==41
  for n,e in q["files"].items():
   rel=Path(n);assert str(rel)==n and not rel.is_absolute()and ".."not in rel.parts
   b=e["whole_utf8"].encode();assert pin(b)==ident(e);target=root/rel
   if target.exists():
    assert read(dict(path=str(target),**pin(b)))==b;existing[n]=dict(path=str(target),**pin(b))
   else:written[n]=put(target,b)
   if n.endswith(".py"):ast.parse(b,str(target));compile(b,str(target),"exec")
  def audit(event,args):
   if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("metadata controls cannot run native or external tasks")
  sys.addaudithook(audit)
  v=root/"VERIFY_CONTROLS.py";ns={"__name__":"__main__","__file__":str(v)}
  exec(compile(v.read_bytes(),str(v),"exec"),ns)
  for n,r in json.loads((root/"COMPLETE_UNROLL_TO_COMBINED_METADATA_INVERSES.json").read_bytes())["files"].items():
   before=r["whole_before_utf8"].encode();after=r["whole_after_utf8"].encode()
   assert pin(before)==r["before"]and pin(after)==r["after"]and after==(root/n).read_bytes()
   x=json.loads(before);y=json.loads(after)
   for e in r["changes"]:assert x[e["key"]]==e["before"];x[e["key"]]=e["after"]
   for k,v in r["removed_fields"].items():assert x.pop(k)==v
   for k,v in r["added_fields"].items():assert k not in x;x[k]=v
   assert x==y
   for k,v in r["added_fields"].items():assert x.pop(k)==v
   for k,v in r["removed_fields"].items():assert k not in x;x[k]=v
   for e in reversed(r["changes"]):assert x[e["key"]]==e["after"];x[e["key"]]=e["before"]
   assert x==json.loads(before)
  for n,e in q["files"].items():assert read(dict(path=str(root/n),**ident(e)))==e["whole_utf8"].encode()
  report.update(status="PASS_EXACT_PAIRED128_CONTROL_MATERIALIZATION_AND_AST_ONLY",written=written,preserved=existing,all41_complete=True,all_control_and_request_inverses=True,unchanged13_functions=True,unchanged128_tail=True,unchanged_CPU_observer=True,full_prefix_executed=False)
 except BaseException as e:report.update(status="FAIL_PAIRED128_CONTROL_MATERIALIZATION",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 rp=put(out/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_EXACT_PAIRED128_CONTROL_MATERIALIZATION_AND_AST_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
