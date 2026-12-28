import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,types,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(b)==ident(e),"fixed whole input "+str(p))
 return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"full durable output readback");return dict(path=str(p),**pin(b))
def module(n,b,p):
 m=types.ModuleType(n);m.__file__=str(p);sys.modules[n]=m;exec(compile(b,str(p),"exec"),m.__dict__);return m
qr=read(sys.argv[1]);q=json.loads(qr);out=Path(q["output"]);out.mkdir(parents=False,exist_ok=False)
put(out/"SOURCE.py",read(Path(__file__)));put(out/"INPUTS.json",qr);start=time.time_ns();cpu=time.process_time_ns()
R=dict(schema="r47.fp8-query8106.original65-preparation.v1",status="FAIL_PREPARATION",HIA_executed=False,models_reexecuted=False,compiler_executed=False,native_executed=False)
try:
 files={}
 for e in q["transports"]:
  v=json.loads(read(e["path"],e));need(v["schema"]=="r47.fp8-query8106.original65.control-transport.v1","fixed transport schema")
  for n,s in v["files"].items():need(n not in files and type(s)is str,"unique complete UTF8 member");files[n]=s.encode()
 need(set(files)==set(q["files"])and len(files)==25,"complete25 fixed controls")
 for n,b in files.items():
  need(pin(b)==q["files"][n]and Path(n).name==n,"exact ordinary control member")
 root=Path(q["controls"]);root.mkdir(parents=False,exist_ok=False);rows={}
 for n,b in files.items():rows[n]=put(root/n,b)
 lock=json.loads(files["LOCK.json"]);mf=json.loads(files["MANIFEST.json"])
 need(pin(files["MANIFEST.json"])==lock["manifest"]and set(lock["files"])==set(files)and set(mf["files"])==set(files)-{"MANIFEST.json","LOCK.json"},"exact closed25 manifest")
 for n,e in mf["files"].items():need(pin(files[n])==ident(e),"complete manifest pin")
 parsed=[]
 for n,b in files.items():
  if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec");parsed.append(n)
 inverses={}
 for n in("BINDING_WHOLE_INVERSE.json","OPERATOR_WHOLE_INVERSE.json","SUPERVISOR_WHOLE_INVERSE.json","RECORDED_CORE_WHOLE_INVERSE.json","RECORDED_GETW32_WHOLE_INVERSE.json"):
  v=json.loads(files[n]);a=v["whole_before_utf8"].encode();b=v["whole_after_utf8"].encode();need(pin(a)==v["before"]and pin(b)==v["after"],"full original inverse endpoints")
  x=a
  for e in v["edits"]:
   before=e["before"].encode();after=e["after"].encode();need(pin(x)==e["input"]and x.count(before)==1,"complete exact inverse step")
   x=x.replace(before,after,1);need(pin(x)==e["output"]and x.count(after)==1,"complete exact forward")
  need(x==b,"complete all forward edits")
  for e in reversed(v["edits"]):x=x.replace(e["after"].encode(),e["before"].encode(),1)
  need(x==a,"complete all reverse edits")
  inverses[n]=dict(before=v["before"],after=v["after"],edits=len(v["edits"]))
 declarations=json.loads(files["DECLARATIONS_WHOLE_INVERSE.json"])
 for n,v in declarations["files"].items():
  a=v["whole_before_utf8"].encode();b=v["whole_after_utf8"].encode()
  need(pin(a)==v["before"]and pin(b)==v["after"]and b==files[n],"full declaration endpoints")
  before=json.loads(a);after=json.loads(b);keys={k for k in before.keys()|after.keys()if before.get(k)!=after.get(k)}
  need(keys==set(v["top_level_changed_fields"]),"all declaration changes explicit")
 sc=json.loads(files["SOURCE_CONTRACT.json"]);cq=json.loads(files["REQUEST.json"]);launch=json.loads(files["LAUNCH.json"]);pq=json.loads(files["PREFIX_REQUEST.json"]);pl=json.loads(files["PREFIX_LAUNCH.json"])
 B=module("_fp8_query_cold_prepared_binding",files["SOURCE_COLD_BINDING.py"],root/"SOURCE_COLD_BINDING.py")
 need(B.SC_PIN==pin(files["SOURCE_CONTRACT.json"])and B.OPERATOR==pin(files["OPERATOR_RECORDS.py"]),"all binding fixed global pins")
 need(cq["binding"]==rows["SOURCE_COLD_BINDING.py"]and cq["source_contract"]==rows["SOURCE_CONTRACT.json"]and cq["operator_records"]==rows["OPERATOR_RECORDS.py"],"all original cold control bindings")
 need(launch["stdin"].encode()==files["REQUEST.json"]and launch["args"]==["-I","-S","-B","-c",files["COLD.py"].decode()]and launch["executable"]=="/usr/bin/python3","complete original cold invocation")
 need(pq["cold_request"]==rows["REQUEST.json"]and pl["stdin"].encode()==files["PREFIX_REQUEST.json"]and pl["args"]==["-I","-S","-B","-c",files["READONLY_PREFIX.py"].decode()],"complete unchanged prefix invocation")
 for l in(launch,pl):need(l["timeout_seconds"]==600 and l["memory_max_bytes"]==4294967296 and l["nice"]==0 and l["cpu_quota_percent"]is None and l["env"]=={},"both original cold/prefix resource declarations")
 contract=json.loads(files["CONTRACT.json"]);need(pin(files["COLD.py"])==contract["original_cold_entire_code"]and pin(files["SOURCE_COLD_BINDING.py"][files["SOURCE_COLD_BINDING.py"].index(b"def verify(read,q):"):])==contract["original_verify_tail"],"original complete cold6852 and65-reader3503 preserved")
 for n in("record_core","record_core_inverse","record_verifier","query_record_getw","query_record_getw_inverse","query_record_verifier"):
  row=sc[n];need(row==rows[Path(row["path"]).name],"exact record adapter pin "+n)
 mf_source=json.loads(read(sc["source_control_manifest"]["path"],sc["source_control_manifest"]))
 need(len(sc["source_files"])==371 and len(mf_source["files"])==370 and set(sc["source_files"])==set(mf_source["files"])|{"CONTROL_MANIFEST.json"},"all371 exact source declaration members")
 for n,e in mf_source["files"].items():need(ident(e)==sc["source_files"][n],"entire original source member declaration")
 OR=module("_fp8_query_prepared_operator",files["OPERATOR_RECORDS.py"],root/"OPERATOR_RECORDS.py")
 def bound(e):return read(e["path"],e)
 actual=OR.verify(bound,sc["source_authority"],sc["source_expected"])
 need(actual["original_task_passed"]is True and actual["actual_exit_code"]==0 and actual["task_kind"]=="source","complete real SOURCE operator positive")
 rr=bound(sc["source_authority"]["receipt"]);rv=json.loads(rr);raw={k:bound(rv[k])for k in("request","launch")}
 tree=ast.parse(files["OPERATOR_RECORDS.py"]);fn=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="verify"][0]
 branches=[n for n in fn.body if isinstance(n,ast.If)and any(isinstance(c,ast.Constant)and c.value==pin(rr)["sha256"]for c in ast.walk(n.test))]
 need(len(branches)==1,"one exact newly added environment guard")
 guard=compile(ast.Expression(branches[0].test),"<exact_original_environment_guard>","eval")
 env=dict(source_schema=True,pin=pin,Rraw=rr,raw=raw);need(eval(guard,{"__builtins__":{}},env)is True,"exact full triple guard positive")
 rejects=[]
 for name in("receipt","request","launch"):
  v=dict(env);v["raw"]=dict(raw)
  if name=="receipt":v["Rraw"]=rr+b" "
  else:v["raw"][name]=raw[name]+b" "
  need(eval(guard,{"__builtins__":{}},v)is False,"changed full environment triple must not select")
  rejects.append(name)
 for name in("compiler","linker"):need(pin(bound(cq[name]))==sc["original_tools"][name],"original complete ELF tool")
 need(not Path(cq["output"]).exists()and not Path(pq["output"]).exists(),"fresh original outputs")
 for n,b in files.items():need(read(root/n,q["files"][n])==b,"final all25 exact files")
 R.update(status="PASS_ORIGINAL65_CONTROLS_AST_INVERSES_AND_SOURCE_ACTUAL",controls=rows,AST=parsed,inverses=inverses,source_actual=actual,exact_new_environment_guard_positive=1,exact_new_environment_guard_negatives=rejects,original65_reader_unchanged=True,original14_limits_unchanged=True,all371_source_members_declared=True,prior_outputs_unchanged=True)
except BaseException as e:R.update(error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
R.update(started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=60))
rp=put(out/"REPORT.json",enc(R));hp=put(out/"HANDOFF.json",enc(dict(status=R["status"],report=rp,HIA_executed=False,compiler_executed=False,native_executed=False)))
print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
