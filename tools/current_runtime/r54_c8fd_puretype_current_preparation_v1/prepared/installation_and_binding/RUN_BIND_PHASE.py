"""Apply the frozen pure current-input binder once; create only its exact outputs."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1\",\"factory\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-bind-controls-v1/BIND_CURRENT_PHASE.py\",\"bytes\":22214,\"sha256\":\"5c5e1f579cf9c85aa4b71614556a0bb4406a5ad7e479481863a5024836a35a28\"},\"resource\":{\"cpu_seconds\":30,\"wall_alarm_seconds\":60,\"outer_timeout_seconds\":65,\"memory_max_bytes\":536870912}}")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite "+x)))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and str(PurePosixPath(path))==str(path)and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute complete path");return p
SEEN={}
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def read(row):
 need(type(row)is dict and set(row)=={"path","bytes","sha256"}and type(row["bytes"])is int and 0<=row["bytes"]<=134217728,"bounded complete fixed row")
 p=ordinary(row["path"]);a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"unique regular input")
 with p.open("rb")as f:
  b=f.read(row["bytes"]+1);c=os.fstat(f.fileno())
 d=p.stat();stamp=tuple(getattr(a,k)for k in FIELDS)
 need(all(tuple(getattr(s,k)for k in FIELDS)==stamp for s in(c,d))and pin(b)=={k:row[k]for k in("bytes","sha256")},"whole unchanged input")
 need(str(p)not in SEEN or SEEN[str(p)]==dict(row=row,identity=stamp),"same complete read identity")
 SEEN[str(p)]=dict(row=dict(row),identity=stamp);return b
def put(root,name,b):
 need(PurePosixPath(name).name==name and name not in(".",".."),"exact relative output name")
 p=ordinary(root/name)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 row=dict(path=str(p),**pin(b));need(read(row)==b,"complete created output readback");return row
def fsync_dir(path):
 fd=os.open(str(path),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated source-owned binding")
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded full request");q=parse(raw)
 need(type(q)is dict and set(q)=={"schema","ready","phase","factory_request","resource"}and q["schema"]=="r54.c8fd.puretype-phase-runner.v1","closed binding request")
 need(q["ready"]is True and q["factory_request"]["ready"]is True,"unbound phase refused before files or processes")
 need(q["phase"]in("native","capture","contract")and q["factory_request"]["phase"]==q["phase"]and q["resource"]==FIXED["resource"],"exact phase and original capture resource envelope")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
 factory_raw=read(FIXED["factory"]);ns={"__name__":"frozen_current_puretype_binder"}
 ast.parse(factory_raw);exec(compile(factory_raw,FIXED["factory"]["path"],"exec"),ns)
 result=ns["derive"](read,q["factory_request"])
 need(result["schema"]=="r54.c8fd.puretype-phase-payloads.v1"and result["proof"]["phase"]==q["phase"]and result["proof"]["full_contract_qualified"]is None,"same unqualified phase")
 files=result["files"];need(len(files)==(7 if q["phase"]=="contract"else 5)and len({r["name"]for r in files})==len(files),"all exact phase output files")
 for row in files:
  b=row["whole_utf8"].encode();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"whole phase payload")
  if row["name"].endswith(".py"):ast.parse(b);compile(b,row["name"],"exec")
  else:parse(b)
 root=ordinary(FIXED["root"]+"/bind-"+q["phase"]+"-v1");need(not os.path.lexists(root),"new create-only phase output");root.mkdir(mode=0o700)
 written={r["name"]:put(root,r["name"],r["whole_utf8"].encode())for r in files}
 request=put(root,"REQUEST.json",raw);result_row=put(root,"COMPLETE_PHASE_RESULT.json",enc(result))
 before=list(SEEN.values())
 for row in before:read(row["row"])
 report=dict(schema="r54.c8fd.puretype-phase-materialization.v1",status="PASS_BOUND_CURRENT_PHASE_NOT_EXECUTED",phase=q["phase"],resource=FIXED["resource"],request=request,result=result_row,files=written,complete_input_rows=before,every_read_reread=True,native_executed=False,full_contract_qualified=None,registry_changed=False)
 report_row=put(root,"REPORT.json",enc(report))
 need({p.name for p in root.iterdir()}==set(written)|{"REQUEST.json","COMPLETE_PHASE_RESULT.json","REPORT.json"},"closed phase output")
 fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
 print(json.dumps(dict(status=report["status"],phase=q["phase"],report=report_row,files=written),sort_keys=True),flush=True)
if __name__=="__main__":main()
