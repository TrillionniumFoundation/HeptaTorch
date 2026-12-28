"""Create-only transport and syntax/inverse checks; no HIA/model/SOURCE/native."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30))
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
signal.alarm(30)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def read(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");b=f.read();z=os.fstat(f.fileno())
 q=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(q,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read");return b
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original Python mode")
need(len(sys.argv)==3,"payload and fullSHA")
raw=read(sys.argv[1]);need(pin(raw)["sha256"]==sys.argv[2],"complete transport")
Q=json.loads(raw);out=Path(Q["output"]);need(not out.exists(),"fresh prep output");out.mkdir()
def put(name,b):
 p=out/name;b=b if isinstance(b,bytes)else enc(b)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"record whole readback");return dict(path=str(p),**pin(b))
start=time.monotonic();cpu=time.process_time()
R=dict(schema="r47.free-tail.control-preparation.v1",host="desktop",inputs=dict(payload=dict(path=sys.argv[1],**pin(raw))),files=[],AST=[],inverses=[],HIA_executed=False,models_executed=False,SOURCE_executed=False,native_executed=False)
try:
 root=Path(Q["root"]);need(root.is_dir()and not root.is_symlink(),"existing dedicated root");paths=set()
 for e in Q["files"]:
  p=Path(e["path"]);need(p.parent==root and p.name not in("",".","..")and str(p)not in paths,"one flat dedicated target")
  paths.add(str(p));b=base64.b64decode(e["base64"],validate=True);need(pin(b)=={k:e[k]for k in("bytes","sha256")},"transport full bytes")
  need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob"],"complete Git blob identity")
  if e.get("already_present"):
   need(read(p)==b,"existing original control remains exact")
  else:
   need(not p.exists(),"create-only destination")
   with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
   need(read(p)==b,"whole created file")
  R["files"].append(dict(path=str(p),**pin(b),git_blob=e["git_blob"],already_present=e.get("already_present",False)))
  if p.suffix==".py":
   tree=ast.parse(b,filename=p.name);compile(tree,p.name,"exec");R["AST"].append(dict(path=str(p),functions=sum(isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))for x in ast.walk(tree)),**pin(b)))
  if e.get("inverse"):
   j=json.loads(b);s=j["before"]["whole_utf8"];before=s
   need(pin(s.encode())=={k:j["before"][k]for k in("bytes","sha256")},"inverse complete before")
   for x in j["edits"]:
    at=x["offset"];need(s[at:at+len(x["before_utf8"])]==x["before_utf8"],"exact edit forward")
    s=s[:at]+x["after_utf8"]+s[at+len(x["before_utf8"]):]
   need(s==j["after"]["whole_utf8"]and pin(s.encode())=={k:j["after"][k]for k in("bytes","sha256")},"inverse complete after")
   for x in reversed(j["edits"]):
    at=x["offset"];need(s[at:at+len(x["after_utf8"])]==x["after_utf8"],"exact edit backward")
    s=s[:at]+x["before_utf8"]+s[at+len(x["after_utf8"]):]
   need(s==before,"entire inverse");R["inverses"].append(dict(path=str(p),edits=len(j["edits"]),complete_forward_and_reverse=True))
 need(len(R["files"])==Q["expected_files"]and len(R["AST"])==Q["expected_python"],"complete frozen closure")
 R["status"]="PASS_CONTROL_TRANSPORT_AST_AND_INVERSES_ONLY"
except BaseException as ex:R.update(status="FAIL_CONTROL_PREPARATION",error=dict(type=type(ex).__name__,text=str(ex),traceback=traceback.format_exc()))
R.update(elapsed_seconds=time.monotonic()-start,CPU_seconds=time.process_time()-cpu,limits=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds=30))
rp=put("REPORT.json",R);hp=put("HANDOFF.json",dict(status=R["status"],report=rp,qualification=None))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
sys.exit(0 if R["status"].startswith("PASS_")else 1)
