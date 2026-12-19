from pathlib import Path
import hashlib,importlib.util,json,os,sys,traceback
R=Path("/tmp/HeptaTorch-native-python-tensor3838-v1")
B=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/report.json")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 if not isinstance(b,bytes):b=encoded(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete output readback")
raw=sys.stdin.buffer.read()
need(pin(raw)=={"bytes":68175,"sha256":"5ffc7b508b12c6383149ac8dc68373d0575a5c53d2de169216b8d1e30f3da01f"},"whole fixed Tensor source payload")
config=json.loads(raw);need(config["commit"]=="9e092647f7712a3c0a67fde4d3f136386d3b4f4e" and len(config["files"])==6,"complete fixed candidate source")
need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated actual Python3.12")
os.umask(0o022);R.mkdir(exist_ok=False);save(R/"source-payload.json",raw)
repo=R/"repository";repo.mkdir();sources={}
for row in config["files"]:
 rel=Path(row["path"]);need(not rel.is_absolute()and".."not in rel.parts and str(rel)not in sources,"ordinary unique source path")
 data=row["content"].encode()
 need(pin(data)=={k:row[k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(data)).encode()+bytes([0])+data).hexdigest()==row["git_blob"],"whole candidate Git source")
 save(repo/rel,data);sources[str(rel)]=pin(data)
supervisor=repo/"tools/current_runtime/combined_scalar67_ad3836_v1/source-package/basis-process.py"
need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"unchanged complete original supervisor")
spec=importlib.util.spec_from_file_location("original_tensor_client_supervisor",supervisor)
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
build_raw=B.read_bytes();need(pin(build_raw)==dict(bytes=262930,sha256="53c506cb011c841955a921354f62e2b78203fb9978cb9afba2922859ec46509c"),"fixed public3838 complete build")
build=json.loads(build_raw);phases=[]
def phase(name,argv):
 control=R/(name+"-control");control.mkdir();command=[sys.executable,"-I","-S","-B",*map(str,argv)]
 save(control/"request-intent.json",dict(argv=command,cwd=str(R),timeout_seconds=1200))
 terminal=P.execute(command,control,1200,cwd=R,mirror_stderr=False)
 save(control/"terminal.json",terminal);phases.append(dict(name=name,terminal=terminal))
 need(terminal["stdout_EOF"]and terminal["stderr_EOF"]and not terminal["forced_cleanup"]and not terminal["cleanup_errors"]and not terminal["terminated_process_groups"]and not terminal["running_descendants_after_cleanup"],"full direct process terminal")
 return terminal
try:
 first=phase("native",[repo/"tests/native_python_tensor_v1/run_native.py","--build-report",B,"--output",R/"actual"])
 second=phase("example",[repo/"examples/native_tensor.py","--binary",build["binary"],"--expected-sha256",build["native"]["sha256"],"--trace",R/"example"])
 actual_raw=(R/"actual/report.json").read_bytes();actual=json.loads(actual_raw)
 for rel,expected in sources.items():need(pin((repo/rel).read_bytes())==expected,"all source files unchanged")
 need(B.read_bytes()==build_raw,"original public build report unchanged")
 report=dict(status="PASS"if first["exit_code"]==second["exit_code"]==0 and actual["status"]=="PASS"else"FAIL",commit=config["commit"],native=build["native"],source=build["source"],source_files=len(sources),actual_report=pin(actual_raw),cases=actual["total"],passed=actual["passed"],phases=phases,all_inputs_unchanged=True,Torch_executed=False,original84_qualified=False,original35_qualified=False,full_frontend_qualified=False)
 if second["exit_code"]==0:
  example=json.loads((R/"example-control/runner.stdout").read_bytes())
  need(example==dict(loss=13.0,gradient=[4.0,6.0],after_sgd=[1.5,2.25],native_object_audit=True),"actual public Tensor example")
 save(R/"report.json",report)
 print(json.dumps({k:v for k,v in report.items()if k!="phases"},sort_keys=True),flush=True)
 need(report["status"]=="PASS","all actual Tensor cases and public example")
except BaseException:
 save(R/"failure.json",dict(status="FAIL_TENSOR_CLIENT_EXERCISE",error=traceback.format_exc(),phases=phases));raise
