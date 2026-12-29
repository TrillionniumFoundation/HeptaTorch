"""Create-only fixed machine controls; syntax and complete control inverses only."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(60)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 out={}
 for k,v in rows:
  need(k not in out,"unique JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link file");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"complete input pin");return b
def put(p,b):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary new output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"durable whole output");return dict(path=str(p),**pin(b))
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated preparation")
qraw=sys.argv[1].encode();Q=parse(qraw);O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"CONTROLLER.py",sys.orig_argv[-2].encode());put(O/"REQUEST.raw.json",qraw)
start=time.time_ns();cpu=time.process_time_ns();result={};error=None
try:
 raw=read(Q["transport"]);T=parse(raw)
 need(T["schema"]=="r47.complex-format-ingress.machine-controls-transport.v1","exact transport")
 C=Path(T["control_root"]);need(C.is_absolute()and not C.exists(),"fresh controls")
 files={}
 for n,e in T["files"].items():
  p=Path(n);need(n and str(p)==n and not p.is_absolute()and ".."not in p.parts,"normalized member")
  b=e["whole_utf8"].encode();need(pin(b)=={k:e[k]for k in("bytes","sha256")},"transport member")
  files[n]=b
 need(len(files)==T["file_count"]and len(set(files))==len(files),"complete closed population")
 manifest=parse(files["MANIFEST.json"])
 need(set(manifest["files"])==set(files)-{"MANIFEST.json"},"closed manifest")
 need(all(pin(files[n])==e for n,e in manifest["files"].items()),"all manifest pins")
 parsed=[]
 for n,b in files.items():
  if n.endswith(".py"):ast.parse(b,n);compile(b,n,"exec");parsed.append(dict(name=n,**pin(b)))
 iv=parse(files["COLLECT_WHOLE_INVERSE.json"]);work=iv["whole_before_utf8"].encode()
 need(pin(work)==iv["before"]and work==files["original/COLLECT.py"],"complete original collector")
 for e in iv["edits"]:
  need(pin(work)==e["before_file"],"intermediate before")
  a=e["before_utf8"].encode();b=e["after_utf8"].encode()
  need(work.count(a)==1 and work.find(a)==e["offset_utf8"],"unique whole edit")
  work=work.replace(a,b,1);need(pin(work)==e["after_file"],"intermediate after")
 need(work==files["COLLECT.py"]and pin(work)==iv["after"],"complete collector postimage")
 for e in reversed(iv["edits"]):
  a=e["after_utf8"].encode();b=e["before_utf8"].encode()
  need(work.count(a)==1,"unique whole reverse");work=work.replace(a,b,1)
 need(work==files["original/COLLECT.py"],"complete collector reverse")
 core=iv["unchanged_machine_core"]["whole_utf8"].encode()
 need(pin(core)=={k:iv["unchanged_machine_core"][k]for k in("bytes","sha256")}and files["COLLECT.py"].count(core)==work.count(core)==1,"entire original machine loop unchanged")
 di=parse(files["DECLARATIONS_WHOLE_INVERSE.json"])
 for k,n in(("request","REQUEST.json"),("launch","LAUNCH.json")):
  d=di[k];a=d["whole_before_utf8"].encode();b=d["whole_after_utf8"].encode()
  need(pin(a)==d["before"]and pin(b)==d["after"]and b==files[n],"complete declaration raw before/after")
  x=parse(a);y=parse(b);changed={f for f in set(x)|set(y)if x.get(f)!=y.get(f)or(f in x)!=(f in y)}
  need(changed==set(d["actual_changed_fields"])==set(d["changed_fields"]),"exact complete changed fields")
  for f in changed:
   if f in x:y[f]=x[f]
   else:del y[f]
  need(y==x,"every declaration field reverses")
 bi=parse(files["BIND_WHOLE_INVERSE.json"]);work=bi["whole_before_utf8"].encode()
 need(pin(work)==bi["before"],"whole failed binding preimage")
 for e in bi["edits"]:
  need(pin(work)==e["before_file"],"binding intermediate before")
  a=e["before_utf8"].encode();b=e["after_utf8"].encode()
  need(work.count(a)==1 and work.find(a)==e["offset_utf8"],"binding unique edit")
  work=work.replace(a,b,1);need(pin(work)==e["after_file"],"binding intermediate after")
 need(work==files["BIND_CURRENT65.py"]and pin(work)==bi["after"],"whole corrected binding postimage")
 for e in reversed(bi["edits"]):
  a=e["after_utf8"].encode();b=e["before_utf8"].encode()
  need(work.count(a)==1,"binding unique inverse");work=work.replace(a,b,1)
 need(work==bi["whole_before_utf8"].encode(),"whole failed binding recovered")
 def endpoint_parameter_is_readonly(raw):
  f=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef)and x.name=="reconstruct_source")
  name=f.args.args[-1].arg
  return not any(isinstance(x,ast.Name)and isinstance(x.ctx,ast.Store)and x.id==name for x in ast.walk(f))
 need(endpoint_parameter_is_readonly(files["BIND_CURRENT65.py"])and not endpoint_parameter_is_readonly(work),"corrected namespace and actual old collision negative")
 rel=parse(files["SOURCE_BINDING_RELATION.json"]);span=rel["unchanged_original_composition"]["whole_utf8"].encode()
 need(pin(files["BIND_CURRENT65.py"])==rel["binding"]and pin(files["original/DIAGNOSTIC_BUILD.py"])==rel["original_program"],"complete binding lineage")
 need(pin(span)=={k:rel["unchanged_original_composition"][k]for k in("bytes","sha256")}and files["BIND_CURRENT65.py"].count(span)==files["original/DIAGNOSTIC_BUILD.py"].count(span)==1,"original source-relation span unchanged")
 q=parse(files["REQUEST.json"]);launch=parse(files["LAUNCH.json"]);contract=parse(files["CONTRACT.json"])
 ic=parse(files["SOURCE_INDEX_CORRECTION.json"]);ib=ic["whole_before_utf8"].encode();ia=ic["whole_after_utf8"].encode()
 need(pin(ib)=={k:ic["before"][k]for k in("bytes","sha256")}and pin(ia)=={k:ic["after"][k]for k in("bytes","sha256")}and ia==files["CORRECTED_DIAGNOSTIC_SOURCE_INDEX.json"],"both complete source index bytes")
 a=b'  "external_calls": 25249,\n';z=b'  "external_calls": 25246,\n'
 need(ib.count(a)==ia.count(z)==1 and ib.replace(a,z,1)==ia and ia.replace(z,a,1)==ib,"single index raw field forward and inverse")
 need(ic["changed_fields"]==["external_calls"]and ic["before_json_value"]==25249 and ic["after_json_value"]==25246 and dict(parse(ia),external_calls=25249)==parse(ib),"complete one-field JSON inverse")
 need(ic["exact_edit"]==dict(offset_utf8=ib.find(a),before_utf8=a.decode(),after_utf8=z.decode())and read(ic["before"])==ib,"original index retained on host")
 need(q["original65"]["source_index"]==ic["before"]==contract["source_index"]and q["original65"]["corrected_source_index"]==ic["after"]==contract["corrected_source_index"]and q["original65"]["source_index_correction"]==dict(path=str(C/"SOURCE_INDEX_CORRECTION.json"),**pin(files["SOURCE_INDEX_CORRECTION.json"])),"both index declaration bindings")
 need(launch["args"]==["-I","-S","-B","-c",files["COLLECT.py"].decode()]and launch["stdin"].encode()==files["REQUEST.json"],"whole controller and stdin launch")
 need((launch["timeout_seconds"],launch["memory_max_bytes"])==(600,4294967296)and launch["env"]=={}and launch["nice"]==0 and launch["cpu_quota_percent"]is None,"original600s4GiB")
 need(q["endpoint_verifier"]==pin(files["BIND_CURRENT65.py"])and q["original65"]["binding"]==dict(path=str(C/"BIND_CURRENT65.py"),**pin(files["BIND_CURRENT65.py"])),"exact binder interface")
 need(q["original65"]["source_index"]==contract["source_index"]and q["original65"]["native"]==contract["native"],"one exact current endpoint")
 need(q["original65"]["limits"]==di["limits_unchanged"]["all14"]==contract["all14"]and len(contract["all14"])==14,"all original14")
 need(q["readonly"]is True and q["compiler_or_native_execution"]is False and q["full_SOURCE_admission"]is None and q["native_behavior_qualification"]is None,"read-only admission scope")
 for n,k in(("OPERATOR_RECORDS.py","operator"),("RUN_LOCAL_TASK.py","supervisor"),("LOCAL_TASK_STAGE_ENTRY.py","observer")):
  need(pin(files[n])==contract["unchanged"][k],"unchanged original operator")
 need(files["RUN_LOCAL_TASK.py"].count(('verifier_pin={"bytes":'+str(pin(files["OPERATOR_RECORDS.py"])["bytes"])+',"sha256":"'+pin(files["OPERATOR_RECORDS.py"])["sha256"]+'"}').encode())==1,"supervisor original verifier identity")
 C.mkdir(parents=True,exist_ok=False);written={}
 for n,b in files.items():written[n]=put(C/n,b)
 need({p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(files),"materialized closed membership")
 for n,e in written.items():need(read(e)==files[n],"entire prepared file readback")
 need(read(Q["transport"])==raw,"transport unchanged")
 result=dict(status="PASS_MACHINE_CONTROLS_MATERIALIZATION_AND_AST_ONLY",files=written,file_count=len(written),all_python_ast=parsed,complete_collector_inverse=True,whole_declaration_inverse=True,complete_binding_inverse=True,complete_source_index_field_inverse=True,original_source_index=ic["before"],corrected_source_index=ic["after"],endpoint_parameter_readonly=True,old_collision_negative_detected=True,original_machine_loop=pin(core),source_binding_span=pin(span),limits=contract["all14"],resource_contract=contract["resources"],compiler_executed=False,native_executed=False,HIA_executed=False,machine_readback_executed=False,full_SOURCE_admission=None)
except BaseException as e:error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc())
report=dict(**result,error=error,started_ns=start,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,resources=dict(cpu_seconds=15,memory_max_bytes=536870912,alarm_seconds=60))
if error is not None:report["status"]="FAIL_MACHINE_CONTROLS_PREPARATION"
rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,error=error),sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
