import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def bind(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
 row={**pin(b),"physical":ph}
 if str(p)in watch:assert row==watch[str(p)]
 watch[str(p)]=row;return b
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return{"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q))
owned=json.loads(bind(q["owned_report"]["path"],q["owned_report"]));assert owned["status"]=="PASS_ACTUAL_OWNED91_AND_BALANCED_CACHED_GETTER"and owned["passed"]==6
snap=json.loads(bind(q["snapshot"]["path"],q["snapshot"]));C=Path(snap["candidate"])
for n,p in snap["files"].items():bind(C/n,p);assert watch[str(C/n)]==snap["physical"][str(C/n)]
original=Path(q["original_test"]);b=bind(original);assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==q["original_git_blob"]
for n,p in snap["client"].items():bind(original.parents[2]/"bindings/python/heptatorch"/n,p)
spec=importlib.util.spec_from_file_location("unchanged_c108_mock_helpers",original);module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module;spec.loader.exec_module(module);api=module.ht
put("inputs-before.json",enc(watch));rows=[]
for name in("zero","two","handle","reference","payload","status1","status7"):
 s=module.mock_session();target=module.public_tensor(s);gradient=module.public_tensor(s,2);target._rankn=True;error=None
 if name.startswith("status"):expected=api.NativeError(int(name[6:]));second=expected;expected_type=api.NativeError
 else:
  value={"zero":0,"two":2,"handle":gradient._handle,"reference":api.reference(1),"payload":1}[name]
  second=api.Response(147,value,b"unexpected"if name=="payload"else b"");expected_type=api.ProtocolError
 s.native.command.side_effect=[api.Response(91,gradient._handle,b""),second]
 try:target.grad
 except expected_type as exc:
  error={"type":type(exc).__name__,"message":str(exc),"status":getattr(exc,"status",None)}
  if name.startswith("status"):assert exc is expected
 else:raise AssertionError("invalid owned-reference release was accepted")
 assert s.native.command.call_args_list==[module.mock.call(91,target._handle),module.mock.call(147,1,5,gradient._handle)]
 s.native.request.assert_not_called();assert not target._released and not gradient._released and s._tensors[gradient._handle]is gradient and gradient._rankn
 row={"id":name,"status":"PASS","expected_exception":expected_type.__name__,"observed":error,"exact_getter_and_release_commands":True,"no_retry_or_fallback_for_rankn_release":True,"cached_wrapper_not_released_or_replaced":True,"release_response":None if name.startswith("status")else{"opcode":second.opcode,"value":second.value,"payload_hex":second.payload.hex()}}
 rows.append(row)
for p in list(watch):bind(p)
put("inputs-after.json",enc(watch))
report={"schema":"heptatorch.client-ack.owned-release-negative7.r42.v1","status":"PASS_ALL7_OWNED_REFERENCE_RELEASE_NEGATIVE_CONTROLS","cases":7,"passed":7,"failed":0,"native_executed":False,"scope":"Five invalid scalar/payload acknowledgements and NativeError1/7 propagation on the pre-existing cached getter rank-N release path. Uses original c108 mock helpers; actual owned references are independently qualified in the complete six-case native report.","actual_native_reference":q["owned_report"],"client":snap["client"],"all_runtime_library_methods_unchanged":True,"all_source_inputs_bytes_and_nine_fields_unchanged":True,"results":rows}
rp=put("REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":rp}),flush=True)
