import hashlib,json,os,pathlib,stat,sys
qraw=sys.stdin.buffer.read();q=json.loads(qraw);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False);seen={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=pathlib.Path(e["path"]);assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;b=f.read();t=os.fstat(f.fileno())
 assert all(getattr(s,k)==getattr(t,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))and pin(b)=={k:e[k]for k in("bytes","sha256")}
 seen[str(p)]={**e,"stat":{k:str(getattr(s,k))for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")}};return b
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert read(e)==b;return e
put("CONTROLLER.py",sys.orig_argv[-1].encode());put("REQUEST.raw.json",qraw)
R=json.loads(read(q["current"]));D=json.loads(read(q["diagnostic"]));parents=[]
for e in q["parents"]:parents.append((e,json.loads(read(e))))
mapping=[];missing=[]
for rel in D["missing"]:
 e=R["artifacts"][rel];assert not pathlib.Path(e["path"]).exists();found=[]
 for rp,P in parents:
  for n,x in P["artifacts"].items():
   if {k:e[k]for k in("bytes","sha256")}=={k:x[k]for k in("bytes","sha256")}and pathlib.Path(x["path"]).is_file():
    b=read(x);found.append((rp,x,b));break
  if found:break
 if not found:missing.append(dict(relative=rel,original=e));continue
 rp,x,b=found[0];recovered=put("recovered/"+rel,b)
 mapping.append(dict(relative=rel,original=e,original_path_missing=True,source_report=rp,source=x,recovered=recovered,complete_original_content_pin_equal=True,source_image_qualification_not_transferred=True))
result=dict(status="PASS_EXACT_ORIGINAL24_ARTIFACT_RECOVERY"if not missing else"INCOMPLETE_ORIGINAL24_ARTIFACT_RECOVERY",current=q["current"],diagnostic=q["diagnostic"],source_reports=q["parents"],recovered=mapping,unrecovered=missing,native_executed=False,old_paths_not_written=True)
rp=put("REPORT.json",enc(result));ip=put("ALL_READ_INPUTS.json",enc(seen))
print(json.dumps(dict(report=rp,read_inputs=ip,recovered=len(mapping),unrecovered=[x["relative"]for x in missing]),sort_keys=True),flush=True)
raise SystemExit(1 if missing else 0)
