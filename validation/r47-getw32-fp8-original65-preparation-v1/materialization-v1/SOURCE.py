import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 if e is not None:need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole fixed input")
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole durable output");return dict(path=str(p),**pin(b))
qraw=sys.argv[1].encode();q=json.loads(qraw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"SOURCE.py",sys.orig_argv[-2].encode());put(O/"INPUTS.json",qraw)
R=dict(status="STARTING",compiler_executed=False,native_executed=False,SOURCE_executed=False,model_executed=False);start=time.time_ns();cpu=time.process_time_ns()
try:
 C=Path(q["controls"]);need(not C.exists(),"fresh control directory")
 transport=read(q["transport"]["path"],q["transport"]);v=json.loads(transport);files={n:b.encode()for n,b in v["files"].items()};need(set(files)==set(q["files"]),"complete fixed control population")
 manifest=json.loads(files["MANIFEST.json"]);lock=json.loads(files["LOCK.json"]);need(set(lock["files"])==set(files)and set(manifest["files"])|{"LOCK.json","MANIFEST.json"}==set(files),"closed original controls")
 need(pin(files["MANIFEST.json"])==lock["manifest"],"full manifest lock")
 for n,b in files.items():
  p=Path(n);need(str(p)==n and not p.is_absolute()and ".."not in p.parts,"relative name")
  need(pin(b)==q["files"][n],"entire control bytes")
  if n in manifest["files"]:need(pin(b)==manifest["files"][n],"entire manifest entry")
  if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec")
 need(pin(files["COLD.py"])==q["original_cold"],"entire original cold unchanged")
 tail=files["SOURCE_COLD_BINDING.py"].split(b"def verify(read,q):",1);need(len(tail)==2 and pin(b"def verify(read,q):"+tail[1])==q["original_verify"],"entire original complete65 verification unchanged")
 for n in("BINDING_WHOLE_INVERSE.json","RECORDED_CORE_WHOLE_INVERSE.json"):
  x=json.loads(files[n]);before=x["whole_before_utf8"].encode();after=x["whole_after_utf8"].encode();need(pin(before)==x["before"]and pin(after)==x["after"],"whole control inverse endpoints")
  cur=before
  for e in x["edits"]:
   a=e["before"].encode();b=e["after"].encode();need(cur.count(a)==1,"one exact control edit");cur=cur.replace(a,b,1)
  need(cur==after,"complete control forward")
  for e in reversed(x["edits"]):
   a=e["before"].encode();b=e["after"].encode();need(cur.count(b)==1,"one exact inverse control edit");cur=cur.replace(b,a,1)
  need(cur==before,"complete control inverse")
 Q=json.loads(files["REQUEST.json"]);L=json.loads(files["LAUNCH.json"]);SC=json.loads(files["SOURCE_CONTRACT.json"])
 need(L["stdin"].encode()==files["REQUEST.json"]and L["args"]==["-I","-S","-B","-c",files["COLD.py"].decode()]and L["env"]=={}and L["timeout_seconds"]==600 and L["memory_max_bytes"]==4294967296,"complete unchanged cold launch")
 for key,name in(("binding","SOURCE_COLD_BINDING.py"),("source_contract","SOURCE_CONTRACT.json"),("operator_records","OPERATOR_RECORDS.py")):need(Q[key]==dict(path=str(C/name),**pin(files[name])),"complete mutual control pins")
 need(SC["record_core"]==dict(path=str(C/"RECORDED_SEMANTIC_CORE.py"),**pin(files["RECORDED_SEMANTIC_CORE.py"]))and SC["record_verifier"]==dict(path=str(C/"VERIFY_RECORDED_SEMANTICS.py"),**pin(files["VERIFY_RECORDED_SEMANTICS.py"])),"record verifier exact mutual pins")
 need(json.loads(read(Q["source_index"]["path"],Q["source_index"]))["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS","actual V4 SOURCE before fresh cold")
 prefix=json.loads(files["PREFIX_LAUNCH.json"]);need(prefix["stdin"].encode()==files["PREFIX_REQUEST.json"]and prefix["args"]==["-I","-S","-B","-c",files["READONLY_PREFIX.py"].decode()]and prefix["env"]=={}and prefix["timeout_seconds"]==600 and prefix["memory_max_bytes"]==4294967296,"exact read-only prefix budget and code")
 C.mkdir();written={}
 for n,b in files.items():written[n]=put(C/n,b)
 toolrows=[]
 for e in q["tools"]:
  b=read(e["source"]["path"],e["source"]);p=C/e["target"];row=put(p,b);os.chmod(p,e["mode"]);need(read(p)==b and stat.S_IMODE(p.stat().st_mode)==e["mode"],"entire copied original executable and mode")
  need(pin(b)==lock["binary_tool_files"][e["target"]],"whole pinned original ELF")
  toolrows.append(dict(source=e["source"],target=row,mode=e["mode"],source_original=e["source_original"]))
 need({p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(files)|set(lock["binary_tool_files"]),"closed controls and separately declared binaries")
 R.update(status="PASS_EXACT_ORIGINAL65_CONTROL_MATERIALIZATION_AST_ONLY",files=written,tools=toolrows,python_AST=[n for n in files if n.endswith(".py")],all_control_inverses=True,all_source_input_bytes_unchanged=True,original600s4GiB=True,original65_verify_unchanged=True)
except BaseException as e:R.update(status="FAIL_EXACT_ORIGINAL65_CONTROL_MATERIALIZATION",error=dict(type=type(e).__name__,text=str(e)),traceback=traceback.format_exc())
R.update(started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu)
rp=put(O/"REPORT.json",enc(R));hp=put(O/"HANDOFF.json",enc(dict(status=R["status"],report=rp,compiler_executed=False,native_executed=False)))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True))
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
