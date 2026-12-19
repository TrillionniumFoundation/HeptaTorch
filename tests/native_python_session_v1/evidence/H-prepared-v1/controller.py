from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,traceback
R=Path("/tmp/HeptaTorch-native-python-session3838-v1")
B=Path("/tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/report.json")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 if not isinstance(b,bytes):b=encoded(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete original output")
raw=sys.stdin.buffer.read()
need(pin(raw)=={"bytes":62116,"sha256":"57e353ad7d45654bb0cc43981a39f6967f08a898ed0448bc32f912eee269021d"},"complete immutable source payload")
config=json.loads(raw);need(config["commit"]=="0d89f1219146ae97087080513b37596321df78da"and len(config["files"])==8,"source closure")
need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated3.12")
os.umask(0o022);R.mkdir(exist_ok=False);save(R/"source-payload.json",raw)
repo=R/"repository";repo.mkdir();sources={}
for row in config["files"]:
 rel=Path(row["path"]);need(not rel.is_absolute()and".."not in rel.parts and str(rel)not in sources,"unique complete source")
 b=row["content"].encode();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()==row["git_blob"],"complete Git byte identity")
 save(repo/rel,b);sources[str(rel)]=pin(b)
supervisor=repo/"tools/current_runtime/combined_scalar67_ad3836_v1/source-package/basis-process.py"
need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"unchanged original supervisor")
spec=importlib.util.spec_from_file_location("original_native_session_supervisor",supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
build_raw=B.read_bytes();need(pin(build_raw)==dict(bytes=262930,sha256="53c506cb011c841955a921354f62e2b78203fb9978cb9afba2922859ec46509c"),"fixed successful public build original")
build=json.loads(build_raw);phases=[]
def phase(name,argv):
 control=R/(name+"-control");control.mkdir();command=[sys.executable,"-I","-S","-B",*map(str,argv)]
 save(control/"request-intent.json",dict(argv=command,cwd=str(R),timeout_seconds=1200))
 terminal=P.execute(command,control,1200,cwd=R,mirror_stderr=False);save(control/"terminal.json",terminal);phases.append(dict(name=name,terminal=terminal))
 need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0 and not terminal["forced_cleanup"]and not terminal["cleanup_errors"]and not terminal["terminated_process_groups"]and not terminal["running_descendants_after_cleanup"],"complete actual native session phase "+name)
try:
 phase("native",[repo/"tests/native_python_session_v1/run_native.py","--build-report",B,"--output",R/"actual"])
 actual_raw=(R/"actual/report.json").read_bytes();actual=json.loads(actual_raw)
 need(actual["status"]=="PASS_NATIVE_PUBLIC_SESSION_TRANSPORT_EXERCISE"and actual["sessions"]==4 and actual["frames"]==48,"all native sessions and frames")
 phase("example",[repo/"examples/native_session.py","--binary",build["binary"],"--expected-sha256",build["native"]["sha256"],"--trace",R/"example"])
 demo=json.loads((R/"example-control/runner.stdout").read_bytes());need(demo==dict(sum_of_squares=13.0,gradient=[4.0,6.0],native_object_audit=1),"actual public example")
 for rel,expected in sources.items():need(pin((repo/rel).read_bytes())==expected,"all source inputs unchanged")
 need(B.read_bytes()==build_raw,"complete public build report unchanged")
 report=dict(status="PASS_NATIVE_SESSION_CLIENT_AND_PUBLIC_EXAMPLE",commit=config["commit"],source_files=len(sources),native=build["native"],source=build["source"],actual_report=pin(actual_raw),matrix_sessions=4,matrix_frames=48,example_sessions=1,example_frames=1,phases=phases,all_inputs_unchanged=True,Torch_executed=False,original84_qualified=False,original35_qualified=False,full_frontend_qualified=False)
 save(R/"report.json",report);print(json.dumps({k:v for k,v in report.items()if k!="phases"},sort_keys=True),flush=True)
except BaseException:
 save(R/"failure.json",dict(status="FAIL_NATIVE_SESSION_CLIENT_EXERCISE",error=traceback.format_exc(),phases=phases));raise
