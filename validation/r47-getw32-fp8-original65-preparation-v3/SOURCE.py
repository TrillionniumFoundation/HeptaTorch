import ast,copy,hashlib,json,os,resource,signal,stat,sys,textwrap,time,traceback,types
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
 for n in("BINDING_WHOLE_INVERSE.json","RECORDED_CORE_WHOLE_INVERSE.json","OPERATOR_WHOLE_INVERSE.json","SUPERVISOR_WHOLE_INVERSE.json","BUILDER_LOCATOR_WHOLE_INVERSE.json"):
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
 constants={}
 for node in ast.parse(files["SOURCE_COLD_BINDING.py"]).body:
  if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)and node.targets[0].id in("SC_PIN","OPERATOR"):constants[node.targets[0].id]=ast.literal_eval(node.value)
 need(constants==dict(SC_PIN=pin(files["SOURCE_CONTRACT.json"]),OPERATOR=pin(files["OPERATOR_RECORDS.py"])),"binder complete fixed identity constants")
 runpins=[ast.literal_eval(n.value)for n in ast.walk(ast.parse(files["RUN_LOCAL_TASK.py"]))if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=="verifier_pin"]
 need(runpins==[pin(files["OPERATOR_RECORDS.py"])],"supervisor fixed verifier pin")
 envraw={k:read(v["path"],v)for k,v in q["environment_inputs"].items()}
 envoriginal=json.loads(files["OPERATOR_WHOLE_INVERSE.json"])["whole_before_utf8"].encode()
 def env_guard(body,source_schema,receipt,request,launch,parsed_launch=None):
  start=body.index(b' uid=Q["uid"];bus=');end=body.index(b' argv=["/usr/bin/systemd-run"',start)
  exact=textwrap.dedent(body[start:end].decode())
  state=dict(pin=pin,need=need,source_schema=source_schema,Rraw=receipt,raw=dict(request=request,launch=launch),R=json.loads(receipt),Q=json.loads(request),L=json.loads(launch)if parsed_launch is None else parsed_launch)
  try:exec(compile(exact,"<exact-original-supervisor-environment-guard>","exec"),state);return True
  except AssertionError as error:
   need(str(error)=="complete actual supervisor launch","unchanged exact guard failure");return False
 args=(envraw["receipt"],envraw["request"],envraw["launch"]);checks=[]
 def case(name,expected_old,expected_new,source=True,values=None,launch=None):
  values=args if values is None else values
  old=env_guard(envoriginal,source,*values,parsed_launch=launch);new=env_guard(files["OPERATOR_RECORDS.py"],source,*values,parsed_launch=launch)
  need((old,new)==(expected_old,expected_new),"exact environment case "+name)
  checks.append(dict(name=name,old=old,new=new))
 case("actual_fixed_source",False,True)
 launch=json.loads(args[2]);original_launch=copy.deepcopy(launch)
 default=dict(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8",XDG_RUNTIME_DIR="/run/user/1000",DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/1000/bus")
 launch["environment"]=default
 case("unchanged_default_cold",True,True,False,launch=launch)
 for i,name in enumerate(("wrong_receipt","wrong_request","wrong_launch")):
  values=list(args);values[i]+=b"\n";case(name,False,False,values=tuple(values))
 for name,change in(("missing_key",lambda e:e.pop("HOME")),("extra_key",lambda e:e.update(EXTRA="1")),("different_value",lambda e:e.update(HOME="/home/other"))):
  launch=copy.deepcopy(original_launch);change(launch["environment"]);case(name,False,False,launch=launch)
 case("source_triple_cannot_admit_cold",False,False,False)
 R["exact_source_environment_cases"]=checks
 R["exact_source_environment_inputs"]=q["environment_inputs"]
 need(json.loads(read(Q["source_index"]["path"],Q["source_index"]))["full_SOURCE_admission"]=="PASS_ORIGINAL64_14_AND_FIVE_COMPLETE_ORIGINAL_SEMANTIC_GROUPS","actual V4 SOURCE before fresh cold")
 I=json.loads(read(Q["source_index"]["path"],Q["source_index"]))
 BM=types.ModuleType("_fp8_exact_cold_builder_locator_preflight");BM.__file__=str(C/"SOURCE_COLD_BINDING.py")
 exec(compile(files["SOURCE_COLD_BINDING.py"],BM.__file__,"exec"),BM.__dict__)
 bound_read=lambda e:read(e["path"],e)
 M=BM.module(bound_read,I["source82"][BM.BP],"_getw32_original_cold_builder",BM.BUILDER)
 bp=Path(I["source82"][BM.BP]["path"]);ip=I["source82"]["tools/stack_budget/inspect_stack.py"]
 need(Path(M.__file__)==bp and M.ROOT==bp.resolve().parents[2]and M.LIMITS==Q["limits"],"actual original builder filename/root/all14")
 need(Path(ip["path"])==M.ROOT/"tools/stack_budget/inspect_stack.py"and pin(bound_read(ip))=={k:ip[k]for k in("bytes","sha256")}and ip["sha256"]==M.INSPECTOR,"actual original full stack inspector")
 need(files["SOURCE_COLD_BINDING.py"].count(b' M=module(read,I["source82"][BP],"_getw32_original_cold_builder",BUILDER)')==1 and files["SOURCE_COLD_BINDING.py"].count(b"return dict(builder=M,index=I,groups=groups,handoff=H,fact=fact)")==1,"exact cold physical builder return wiring")
 R["physical_builder_preflight"]=dict(source=I["source82"][BM.BP],ROOT=str(M.ROOT),stack_inspector=ip,limits=M.LIMITS,entire_builder_source=pin(bound_read(I["source82"][BM.BP])),builder_main_executed=False,compiler_executed=False)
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
