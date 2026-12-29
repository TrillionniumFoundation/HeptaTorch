"""Resume the unchanged backward population after binding the completed probe16 record."""
import hashlib,json,os,resource,signal,subprocess,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));resource.setrlimit(resource.RLIMIT_CPU,(130,130))
def alarm(s,f):raise TimeoutError("180-second two-diagnostic suite bound")
signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
WATCH={}
def read(e):
 p=Path(e["path"]);b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=dict(e);return b
def put(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=Path(sys.argv[1]).read_bytes();assert pin(raw)["sha256"]==sys.argv[2];q=json.loads(raw);D=Path(q["directory"]);O=D/"actual-suite-v2";O.mkdir(parents=True,exist_ok=False)
start=time.monotonic();results=[];children=[];error=None
try:
 R=json.loads(read(q["build_report"]));assert R["status"]=="PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD"and R["all65_children_completed"]and R["all65_products_fully_read"]and R["error"]is None
 si=R["source_index"];I=json.loads(read(si));native=R["native"];read(native)
 assert I["instructions"]==211156 and I["unit_count"]==64 and I["full_SOURCE_admission"]is None
 assert len(I["source82"])==82 and len(I["client14"])==len(I["canonical_client14"])==14
 clients={"canonical":I["canonical_client14"],"matching":I["client14"]}
 for members in clients.values():
  for e in members.values():read(e)
 codes={"probe16":read(q["original_probe16"]),"backward3":read(q["original_backward3"])}
 assert pin(codes["probe16"])=={"bytes":5790,"sha256":"4d18bd421183be223b837d16c029292d9f1399fcd55b8a357906ecef0b71ab2a"}
 assert pin(codes["backward3"])=={"bytes":7351,"sha256":"a56dac8d0f682569ce96aa1bb7b2dfb164ac5074724361a85a765c6d2e09b2b2"}
 examples=read(q["examples"]);assert [x["case"]["id"]for x in json.loads(examples)]==[990,1080,2888]
 old_outer=json.loads(read(q["previous_suite_report"]));assert old_outer["status"]=="FAIL_DIAGNOSTIC_SUITE_EXECUTION"and old_outer["error"]["type"]=="AssertionError"
 assert len(old_outer["children"])==1 and old_outer["children"][0]["label"]=="probe16"and old_outer["children"][0]["exit_code"]==0 and old_outer["children"][0]["output_complete"]and not old_outer["children"][0]["timed_out"]
 prior_raw=read(q["completed_probe16_report"]);prior=json.loads(prior_raw)
 assert prior["schema"]=="r47.current-complex-leaf-diagnostic-result.v1"and prior["status"]=="PASS_DIAGNOSTIC_EXECUTION_ONLY"
 assert prior["error"]is None and prior["qualification"]is False and prior["complete_original3043"]is False
 assert prior["inputs"]["source_index"]==si and prior["inputs"]["native"]==native and prior["inputs"]["clients"]==clients
 assert prior["inputs"]["shape_cases"]==[[6],[1,1,2,3]]and prior["inputs"]["dtypes"]==["complex64","complex128"]and prior["inputs"]["requires_grad"]==[False,True]
 assert len(prior["observations"])==16 and len(prior["children"])==len(prior["transports"])==2
 assert all(t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[] for t in prior["transports"])
 for path,e in prior["watched_inputs"].items():read(dict(path=path,**e))
 results.append(dict(label="probe16",report=q["completed_probe16_report"],status=prior["status"],counts=None,cast_errors=prior["cast_errors"],metadata_errors=prior["metadata_errors"],elapsed_seconds=prior["elapsed_seconds"],executed_in_previous_suite=True,reexecuted=False))
 for label in("backward3",):
  original_raw=read(q[label+"_original_inputs"]);p=json.loads(original_raw)
  p["source_index"]=si;p["native"]=native;p["clients"]=clients
  if label=="probe16":
   assert p["shape_cases"]==[[6],[1,1,2,3]]and p["dtypes"]==["complex64","complex128"]and p["requires_grad"]==[False,True]
   p["runtime"]="complex-export-copy-format-fresh65"
  else:p["examples"]=q["examples"]
  remaining_old={k:v for k,v in json.loads(original_raw).items()if k not in("source_index","native","clients","runtime","examples")}
  remaining_new={k:v for k,v in p.items()if k not in("source_index","native","clients","runtime","examples")}
  assert remaining_old==remaining_new
  sub=O/label;sub.mkdir();cp=put(sub/"PROBE.py",codes[label]);ip=put(sub/"INPUTS.json",p)
  put(sub/"WHOLE_INPUT_BINDING.json",dict(before=pin(original_raw),after=pin(enc(p)),whole_before_utf8=original_raw.decode(),whole_after_utf8=enc(p).decode(),unchanged_population=True,endpoint_changes=["source_index","native","clients"]+(["runtime"]if label=="probe16"else["examples"])))
  cmd=["/usr/bin/python3","-I","-S","-B",cp["path"],ip["path"],ip["sha256"],str(sub/"actual-v1")]
  before=time.monotonic();process=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":"","LANG":"C","LC_ALL":"C","PYTHONHASHSEED":"0"},cwd=str(D),start_new_session=True)
  timed_out=False;wait_error=None
  try:stdout,stderr=process.communicate(timeout=min(92,max(0.1,170-(time.monotonic()-start))))
  except BaseException as exc:
   timed_out=isinstance(exc,subprocess.TimeoutExpired);wait_error=dict(type=type(exc).__name__,message=str(exc));os.killpg(process.pid,signal.SIGTERM)
   try:stdout,stderr=process.communicate(timeout=2)
   except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);stdout,stderr=process.communicate(timeout=2)
  stdout_pin=put(sub/"stdout.bin",stdout);stderr_pin=put(sub/"stderr.bin",stderr)
  children.append(dict(label=label,pid=process.pid,command=cmd,exit_code=process.returncode,output_complete=True,timed_out=timed_out,wait_error=wait_error,elapsed_seconds=time.monotonic()-before,stdout=stdout_pin,stderr=stderr_pin))
  assert process.returncode==0 and not timed_out and wait_error is None and not stderr
  report_path=sub/"actual-v1"/"REPORT.json";report_raw=report_path.read_bytes();report=json.loads(report_raw)
  assert report["error"]is None and report["qualification"]is None and not report["complete_original3043"]
  assert len(report["observations"])==(16 if label=="probe16"else 6)and len(report["children"])==len(report["transports"])==2
  assert all(t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None for t in report["transports"])
  results.append(dict(label=label,report=dict(path=str(report_path),**pin(report_raw)),status=report["status"],counts=report.get("counts"),cast_errors=report.get("cast_errors"),metadata_errors=report.get("metadata_errors"),elapsed_seconds=report["elapsed_seconds"]))
 for e in list(WATCH.values()):read(e)
except BaseException as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
report=dict(schema="r47.complex-export-copy-format.unchanged-diagnostic-suite.v2",status="PASS_DIAGNOSTIC_SUITE_EXECUTION_ONLY"if error is None else"FAIL_DIAGNOSTIC_SUITE_EXECUTION",inputs=q,results=results,children=children,error=error,elapsed_seconds=time.monotonic()-start,watched_inputs=WATCH,original65_native_executed=True,full_SOURCE_admission=None,complete_original3043=False,qualification=None)
p=put(O/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=p,results=results,error=error,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
signal.alarm(0);raise SystemExit(0 if error is None else 1)
