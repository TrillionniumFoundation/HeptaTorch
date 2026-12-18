import base64,gzip,hashlib,importlib.util,json,os,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
ROOT=Path("/tmp/HeptaTorch-public-float-cumsum3604-source-v2")
PACKAGE=ROOT/"repository/tools/current_runtime/public_float_cumsum_v1"
PARENT=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1/build/source/aggregate.hepta")
REF=Path("/tmp/HeptaTorch-public-float-cumsum224-reference-v1/actual-provenance/cumsum-report.json")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    assert p.read_bytes()==b
def read(p):
    a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
    b=p.read_bytes();z=p.lstat()
    assert len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
    return b
start=time.monotonic();raw=sys.stdin.buffer.read();data=json.loads(raw)
assert data["schema"]=="heptatorch.public-cumsum-source-inputs.v1" and len(data["files"])==15
old_root=Path("/tmp/HeptaTorch-public-float-cumsum3604-source-v1")
assert not old_root.exists(),"fenced original output exists; do not duplicate source work"
check_argv=["/usr/bin/systemctl","show","hepta-runtime-job-1a28a785746-774e-619c","--property=LoadState","--property=ActiveState","--property=SubState","--property=MainPID"]
check=subprocess.run(check_argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20,check=False)
values=dict(line.split("=",1) for line in check.stdout.decode().splitlines() if "=" in line)
assert values.get("MainPID")=="0" and values.get("ActiveState") in ("inactive","failed") and values.get("SubState") in ("dead","failed"),(check.returncode,values,check.stderr.decode())
absence={"original_job":"1a28a785746-774e-619c","exact_request_digest":"5e5bdc08520400de9078948c31e829b97effaef8257efbeafeb767846acddf7b","future_execution_already_fenced":True,"historical_execution_unknown":True,"original_output_absent":True,"own_unit_query_argv":check_argv,"query_exit_code":check.returncode,"query_stdout":check.stdout.decode(),"query_stderr":check.stderr.decode(),"original_unit_inactive_no_main_PID":True}
ROOT.mkdir(parents=True,exist_ok=False);put(ROOT/"input-bundle.json",raw)
put(ROOT/"original-identity-absence.json",(json.dumps(absence,sort_keys=True,indent=2)+"\n").encode())
for f in data["files"]:
    n=PurePosixPath(f["name"]);assert not n.is_absolute() and ".." not in n.parts and str(n)==f["name"]
    b=base64.b64decode(f["base64"],validate=True);assert pin(b)=={"bytes":f["bytes"],"sha256":f["sha256"]}
    put(PACKAGE/f["name"],b)
    if n.suffix==".py":compile(b,str(PACKAGE/f["name"]),"exec")
ref=read(REF);assert pin(ref)=={"bytes":664627,"sha256":"94ae9c4b69ff3856b15f715d8afcc340c3dfadc92daf248d74ce720357e81f2f"}
compressed=gzip.compress(ref,mtime=0)
put(ROOT/"original-reference-report.json.gz",compressed)
ref_summary={"schema":"heptatorch.public-cumsum-original-reference-copy.v1","source_path":str(REF),"source":pin(ref),"gzip":pin(compressed),"whole_gzip_roundtrip":gzip.decompress(compressed)==ref,"Torch_executed":False,"reference_modified":False}
put(ROOT/"reference-copy.json",(json.dumps(ref_summary,sort_keys=True,indent=2)+"\n").encode())
argv=["/usr/bin/python3","-I","-S","-B",str(PACKAGE/"compose.py"),"--parent",str(PARENT),"--output",str(ROOT/"source")]
run_start=time.monotonic();p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=1200,check=False)
put(ROOT/"compose.stdout",p.stdout);put(ROOT/"compose.stderr",p.stderr)
process={"argv":argv,"exit_code":p.returncode,"elapsed_seconds":time.monotonic()-run_start,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"timeout_seconds":1200}
put(ROOT/"compose-process.json",(json.dumps(process,sort_keys=True,indent=2)+"\n").encode())
assert p.returncode==0 and not p.stderr,(p.returncode,p.stderr.decode(errors="replace"))
spec=importlib.util.spec_from_file_location("cumsum_compose",PACKAGE/"compose.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
parent=read(PARENT);assert pin(parent)==m.PARENT
C=m.module("basis-call-checker.py");allfn=C.functions(parent.decode())
names=["rankn_command","rankn_write_query","rankn_create_from_wire","rankn_arg_reduce_read","rankn_lookup","rankn_created_result","u1524_rankn_i64_cumsum_command"]
assert all(n in allfn for n in names)
bodies={n:dict(pin(allfn[n].encode()),body=allfn[n]) for n in names}
put(ROOT/"original-public-protocol-functions.json",(json.dumps({"parent":pin(parent),"functions":bodies},sort_keys=True,indent=2)+"\n").encode())
report=json.loads(read(ROOT/"source/source-admission.json"))
assert report["status"]=="PASS_COMPLETE_CUMSUM_SOURCE_ONLY" and report["functions"]==3604 and report["all_inputs_unchanged"] is True
assert read(REF)==ref and read(PARENT)==parent
for f in data["files"]:assert pin(read(PACKAGE/f["name"]))=={"bytes":f["bytes"],"sha256":f["sha256"]}
outer={"schema":"heptatorch.public-cumsum3604-source-outer.v1","status":"PASS_COMPLETE_SOURCE_ONLY","source":report["source"],"functions":report["functions"],"all15_inputs_unchanged":True,"parent_unchanged":True,"reference_copy":ref_summary,"process":process,"elapsed_seconds":time.monotonic()-start,"native_executed":False,"Torch_executed":False,"numerical_qualification":False}
put(ROOT/"report.json",(json.dumps(outer,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(outer,sort_keys=True),flush=True)
