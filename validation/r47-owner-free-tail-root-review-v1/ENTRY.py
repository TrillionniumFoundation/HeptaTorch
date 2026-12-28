"""Root complete archive verification and original finite boundary replay."""
import hashlib,json,os,resource,signal,stat,subprocess,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(70)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,e=None):
 p=Path(path);need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");b=f.read();z=os.fstat(f.fileno())
 q=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(q,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read")
 if e is not None:need(pin(b)==ident(e),"complete pinned input "+str(p))
 return b
traw=read(sys.argv[1]);need(pin(traw)["sha256"]==sys.argv[2],"transport identity");T=json.loads(traw)
D=Path(T["destination"]);D.mkdir();P=D/"package";P.mkdir()
def put(n,b):
 b=b if isinstance(b,bytes)else enc(b);p=D/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"published whole bytes");return dict(path=str(p),**pin(b))
start=time.monotonic();cpu=time.process_time();R=dict(schema="r47.owner-free-tail.root-independent-reader-replay.v1",status="STARTING",host="desktop",pid=os.getpid(),python=sys.executable,python_version=sys.version,entry=pin(read(__file__)),transport=dict(path=sys.argv[1],**pin(traw)),root_limits=dict(cpu_seconds=60,address_space_bytes=2147483648,alarm_seconds=70),source_ledger=T["source_ledger"],complete196_qualification=None,SOURCE_qualification=None,native_qualification=None)
rc=1
try:
 files={}
 for e in T["files"]:
  rel=Path(e["path"]);need(not rel.is_absolute()and rel.parts and all(x not in(".","..")for x in rel.parts),"safe relative path")
  b=read(e["source_path"],e)if e["source_path"]else e["whole_utf8"].encode()
  need(pin(b)==ident(e),"complete original member")
  need(hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==e["git_blob"],"complete Git identity")
  files[e["path"]]=put("package/"+e["path"],b)
 need(len(files)==56 and sum(x["bytes"]for x in files.values())==3144581,"closed56 complete bytes")
 put("MATERIALIZATION.json",dict(files=files,physical_source_files=31,Git_transport_files=25,source_ledger=T["source_ledger"]))
 request=dict(command=[sys.executable,"-I","-S","-B",str(P/"READ_PACKAGE.py"),"--replay-boundaries"],cwd=str(P),environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"},timeout_seconds=50,reader_original_limits=dict(cpu_seconds=30,address_space_bytes=1073741824,alarm_seconds=45))
 put("READER_REQUEST.json",request)
 a=time.monotonic();child=subprocess.Popen(request["command"],cwd=P,env=request["environment"],stdout=subprocess.PIPE,stderr=subprocess.PIPE);timed=False
 try:out,err=child.communicate(timeout=50)
 except subprocess.TimeoutExpired:timed=True;child.kill();out,err=child.communicate()
 actual=dict(pid=child.pid,exit_code=child.returncode,outer_timeout=timed,elapsed_seconds=time.monotonic()-a,stdout=put("reader.stdout.log",out),stderr=put("reader.stderr.log",err))
 put("READER_ACTUAL.json",actual);R["reader_actual"]=actual
 need(not timed and child.returncode==0 and not err,"unchanged complete reader and finite replay actual PASS")
 result=json.loads(out);R["reader_result"]=result
 need(result["status"]=="PASS_COMPLETE_ARCHIVED_RECORDS"and result["files"]==56 and result["boundary_replay"]is True,"complete default reader and explicit finite replay")
 need(result["physical_boundary_controls"]==227 and result["symbolic_classes"]==64 and result["symbolic_trap_prefixes"]==6 and result["paired_original_assertions"]==[39,39],"exact original finite populations")
 for k in("paired_construct_rerun","full196_rerun","SOURCE","compiler","native"):need(result[k]is False,"exact replay scope "+k)
 need(result["decoded_proof"]==dict(bytes=32529729,sha256="fbdaf4267f9a3fca46a50e7b76d2d3150456031904c5bcf8e449df199d38a816"),"complete original proof")
 need(all(pin(read(P/n))==ident(e)for n,e in files.items()),"all56 members unchanged")
 R.update(status="PASS_COMPLETE_ARCHIVE_AND_FRESH64_SYMBOLIC_227_FULL_HIA",all56_inputs_unchanged=True,complete_original_records_equal=True);rc=0
except Exception as e:R.update(error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
R.update(exit_code=rc,elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu)
rp=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp,exit_code=rc,elapsed_seconds=R["elapsed_seconds"],error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(rc)
