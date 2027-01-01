import hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def deadline(*args):raise TimeoutError("source-only preparation15seconds")
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
signal.signal(signal.SIGALRM,deadline);signal.alarm(15)
started=time.monotonic();payload=sys.stdin.buffer.read(1048577)
need(len(payload)<=1048576,"bounded complete preparation input")
P=json.loads(payload)
root=Path(P["output"])
need(root==Path("/private/tmp/heptatorch-source-current4483-core-integration-v1")
     and not root.exists()and not root.is_symlink(),"new independent preparation identity")
for parent in root.parents:need(parent.is_dir()and not parent.is_symlink(),"ordinary actual output ancestry")
controls={}
for row in P["controls"]:
    raw=row["source"].encode()
    need(pin(raw)=={k:row[k]for k in("bytes","sha256")}and
         hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha"],
         "whole fixed preparation control")
    need(row["name"]not in controls,"unique fixed source role");controls[row["name"]]=raw
R=types.ModuleType("fixed_original_copy_reader")
R.__file__=str(root/"inputs"/"RESTORE_ORIGINAL_CORE35_QUERY163_ROOT12.v2.py")
source=controls["RESTORE_ORIGINAL_CORE35_QUERY163_ROOT12.v2.py"]
need(pin(source)=={"bytes":13722,"sha256":"1571701f83c1a38666119caa885883e2453f94371fe4618ab69ff270f6e2d1c3"},"whole fixed original reader before import")
exec(compile(source,R.__file__,"exec"),R.__dict__)
before,row=R.whole(P["runtime_source"],P["runtime"],single_link=True)
need(row["entity"]["device"]==16777232 and row["entity"]["inode"]==911054226
     and row["entity"]["mtime_ns"]==1798765100622447239
     and row["entity"]["ctime_ns"]==1798765100622447239,"same actual peer-provided source entity")
root.mkdir(mode=0o700);inputs=root/"inputs";inputs.mkdir(mode=0o700)
copies={}
for name,raw in controls.items():copies[name]=R.emit(inputs/name,raw)
runtime=R.emit(inputs/"runtime.hepta",before)
need((runtime["entity"]["device"],runtime["entity"]["inode"])!=
     (row["entity"]["device"],row["entity"]["inode"]),"new controlled runtime copy")
again,final=R.whole(P["runtime_source"],P["runtime"],single_link=True)
need(again==before and final==row,"whole peer input remains unchanged")
request=R.emit(root/"PREPARATION_INPUT.json",payload)
report={"schema":"heptatorch.current4483.source-construction.actual-mac-preparation.v1",
        "status":"PASS_COMPLETE_FIXED_SOURCE_CONTROL_AND_RUNTIME_COPY_ONLY",
        "original_runtime":row,"new_runtime":runtime,"controls":copies,
        "request":request,"elapsed_seconds":time.monotonic()-started,
        "model_executed":False,"native_executed":False,"source_constructor_executed":False,
        "original210_inputs_restored":False,"Linux_aggregate_admission":False,
        "Core_grant":False,"full_SOURCE_admission":None}
r=R.emit(root/"PREPARATION_REPORT.json",R.encode(report))
signal.alarm(0)
print(json.dumps({"status":report["status"],"report":r,
                 "elapsed_seconds":report["elapsed_seconds"]},sort_keys=True),flush=True)
