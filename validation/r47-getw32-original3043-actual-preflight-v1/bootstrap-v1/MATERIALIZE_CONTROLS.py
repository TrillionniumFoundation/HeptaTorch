"""Create one exact frozen full3043 control directory and verify its complete Python AST/inverses."""
import ast,concurrent.futures,hashlib,json,os,stat,sys,time
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def get(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 assert not p.exists()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert get(e)==b;return e
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
assert len(sys.argv)==3
raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw);started=time.monotonic()
assert q["schema"]=="r47.getw32.original3043.materialization-inputs.v1"
root=Path(q["control_root"]);out=Path(q["output"]);assert not root.exists()and not out.exists()
transport=b"".join(get(e)for e in q["parts"]);assert pin(transport)==q["transport"]
bundle=json.loads(transport);assert bundle["schema"]=="r47.getw32.original3043.complete-control-transport.v1"
rows=[]
for name,row in bundle["files"].items():
 p=Path(name);assert str(p)==name and not p.is_absolute()and".."not in p.parts
 body=row["whole_utf8"].encode();assert pin(body)=={k:row[k]for k in("bytes","sha256")}
 if name.endswith(".py"):ast.parse(body);compile(body,str(root/p),"exec")
 rows.append((root/p,body))
assert len(rows)==q["file_count"]and len({str(p)for p,_ in rows})==len(rows)
root.mkdir(parents=True);out.mkdir(parents=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as executor:
 results=list(executor.map(lambda row:put(row[0],row[1]),rows))
assert [r["path"]for r in results]==[str(p)for p,_ in rows]
verifier=get(dict(path=str(root/"VERIFY_CONTROLS.py"),**q["control_verifier"]))
manifest=get(dict(path=str(root/"CONTROL_MANIFEST.json"),**q["manifest"]))
oldargv=sys.argv;sys.argv=[str(root/"VERIFY_CONTROLS.py"),str(root),q["manifest"]["sha256"],str(out/"control-verification")]
try:exec(compile(verifier,str(root/"VERIFY_CONTROLS.py"),"exec"),{"__name__":"__main__","__file__":str(root/"VERIFY_CONTROLS.py")})
finally:sys.argv=oldargv
vr=(out/"control-verification"/"REPORT.json").read_bytes();v=json.loads(vr);assert v["status"]=="PASS_ORIGINAL3043_STATIC_CONTROL_VERIFICATION_ONLY"
for (p,body),e in zip(rows,results):assert get(e)==body
report=dict(status="PASS_FROZEN_ORIGINAL3043_CONTROLS_MATERIALIZED_AND_AST_ONLY",file_count=len(results),files=results,all_utf8_bytes_read_back=True,manifest=q["manifest"],control_verification=dict(path=str(out/"control-verification"/"REPORT.json"),**pin(vr)),elapsed_seconds=time.monotonic()-started,native_executed=False,compiler_executed=False,Torch_executed=False,prefix_executed=False)
rp=put(out/"REPORT.json",enc(report));hp=put(out/"HANDOFF.json",enc(dict(status=report["status"],report=rp,native_executed=False)))
print(json.dumps(dict(status=report["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
