"""Materialize exact machine-readback controls; no HIA/compiler/native execution."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
 if e is not None:need(pin(b)==ident(e),"fixed complete input "+str(p))
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"durable complete output");return dict(path=str(p),**pin(b))
def audit(event,args):
 if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("preparation cannot execute children")
sys.addaudithook(audit)
raw=read(sys.argv[1]);q=json.loads(raw);out=Path(q["output"]);out.mkdir(parents=False,exist_ok=False)
put(out/"SOURCE.py",read(__file__));put(out/"INPUTS.json",raw)
start=time.time_ns();cpu=time.process_time_ns();R=dict(schema="r47.fp8-query8106.machine64-preparation.v1",status="FAIL_PREPARATION",HIA_executed=False,compiler_executed=False,native_executed=False)
try:
 pack=json.loads(read(q["transport"]["path"],q["transport"]));need(pack["schema"]=="r47.fp8-query8106.machine64-control-transport.v1","transport schema")
 files={n:s.encode()for n,s in pack["files"].items()};need(set(files)==set(q["files"])and len(files)==14,"complete14 controls")
 for n,b in files.items():need(Path(n).name==n and pin(b)==q["files"][n],"whole control pin")
 root=Path(q["controls"]);root.mkdir(parents=False,exist_ok=False)
 rows={n:put(root/n,b)for n,b in files.items()}
 mf=json.loads(files["MANIFEST.json"]);lock=json.loads(files["LOCK.json"])
 need(pin(files["MANIFEST.json"])==lock["manifest"]and set(lock["members"])==set(files)and set(mf["files"])==set(files)-{"MANIFEST.json","LOCK.json"},"complete closed manifest")
 for n,e in mf["files"].items():need(pin(files[n])==e,"manifest full member")
 parsed=[]
 for n,b in files.items():
  if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec");parsed.append(n)
 inverses={}
 for n in("COLLECT_WHOLE_INVERSE.json","OPERATOR_WHOLE_INVERSE.json","SUPERVISOR_WHOLE_INVERSE.json"):
  v=json.loads(files[n]);a=v["whole_before_utf8"].encode();b=v["whole_after_utf8"].encode()
  need(pin(a)==v["before"]and pin(b)==v["after"],"entire inverse endpoints");x=a
  for e in v["edits"]:
   before=e["before"].encode();after=e["after"].encode()
   need(pin(x)==e["input"]and x.count(before)==1,"exact whole forward")
   x=x.replace(before,after,1);need(pin(x)==e["output"],"exact intermediate")
  need(x==b,"full forward")
  for e in reversed(v["edits"]):
   before=e["before"].encode();after=e["after"].encode();need(x.count(after)==1,"exact whole reverse");x=x.replace(after,before,1)
  need(x==a,"full reverse");inverses[n]=dict(before=v["before"],after=v["after"],edits=len(v["edits"]))
 for n,v in json.loads(files["DECLARATIONS_WHOLE_INVERSE.json"])["files"].items():
  a=v["whole_before_utf8"].encode();b=v["whole_after_utf8"].encode();need(pin(a)==v["before"]and pin(b)==v["after"]and b==files[n],"complete declaration endpoints")
  A=json.loads(a);B=json.loads(b);changed={k for k in A.keys()|B.keys()if A.get(k)!=B.get(k)}
  need(changed==set(v["changed_top_level_fields"]),"complete declaration changes")
 Q=json.loads(files["REQUEST.json"]);L=json.loads(files["LAUNCH.json"]);cq=Q["original65"]
 need(L["args"]==["-I","-S","-B","-c",files["COLLECT.py"].decode()]and L["stdin"].encode()==files["REQUEST.json"],"whole original invocation")
 need(L["timeout_seconds"]==600 and L["memory_max_bytes"]==4294967296 and L["env"]=={}and L["nice"]==0 and L["cpu_quota_percent"]is None,"original600s4GiB")
 oldv=read(cq["binding"]["path"],cq["binding"]);tail=oldv[oldv.index(b"def verify(read,q):"):]
 need(pin(tail)==Q["original_complete65_verify_tail"],"complete original65 verifier unchanged")
 need(pin(read(Q["original_cold_controller"]["path"],Q["original_cold_controller"]))==Q["original_cold_code"],"complete original cold unchanged")
 index=json.loads(read(cq["source_index"]["path"],cq["source_index"]))
 need(index["full_SOURCE_admission"]==q["full_SOURCE_admission"]and index["source82"]["tools/stack_budget/inspect_stack.py"]==Q["stack_inspector"],"current source and inspector")
 need(files["COLLECT.py"].count(('need(I["full_SOURCE_admission"]=='+json.dumps(q["full_SOURCE_admission"])+',"actual complete SOURCE")').encode())==1,"one exact SOURCE admission")
 OR=types.ModuleType("_actual_current_machine_cold_operator");OR.__file__=str(root/"OPERATOR_RECORDS.py");sys.modules[OR.__name__]=OR;exec(compile(files["OPERATOR_RECORDS.py"],OR.__file__,"exec"),OR.__dict__)
 fact=OR.verify(lambda e:read(e["path"],e),cq["cold_authority"],cq["cold_expected"])
 need(fact["original_task_passed"]is True and fact["actual_exit_code"]==0,"complete current cold authority")
 H=json.loads(read(cq["cold_handoff"]["path"],cq["cold_handoff"]))
 need(H["source_index"]==cq["source_index"]and H["native"]==cq["native"]and H["report"]==cq["cold_report"]and H["original65"]==Q["build"],"complete current descriptors")
 need(not Path(Q["output"]).exists(),"fresh machine output")
 for n,b in files.items():need(read(root/n,q["files"][n])==b,"final whole controls")
 R.update(status="PASS_MACHINE64_CONTROLS_AST_INVERSES_AND_CURRENT_COLD_ACTUAL",controls=rows,AST=parsed,inverses=inverses,actual_cold=fact,source_index=cq["source_index"],native=cq["native"],original600s4GiB=True,original65_reader_unchanged=True)
except BaseException as e:R.update(error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R.update(started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resources=dict(cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=60))
rp=put(out/"REPORT.json",enc(R));hp=put(out/"HANDOFF.json",enc(dict(status=R["status"],report=rp,HIA_executed=False,compiler_executed=False,native_executed=False)))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
