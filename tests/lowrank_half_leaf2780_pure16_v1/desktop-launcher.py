import ast,hashlib,importlib.util,inspect,json,sys,traceback
from pathlib import Path
R=Path("/data/heptatorch-native-lowrank-half-leaf2780-pure16-v1")
N=Path("/data/heptatorch-native-lowrank-half-leaf2780-normal16-v3")
B=Path("/data/heptatorch-native-lowrank-half-leaf2780-candidate-v3/paired/native-first")
P=Path("/data/heptatorch-native-lowrank-half-leaf2780-candidate-v3/source/process.py")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual -I -S -B")
raw=sys.stdin.buffer.read();q=json.loads(raw);need(pin(q["source"].encode())==q["pin"],"whole pure source");ast.parse(q["source"])
p=P.read_bytes();need(hashlib.sha256(p).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","original9586")
R.mkdir(parents=True,exist_ok=False);S=R/"source";S.mkdir();(S/"readback.py").write_bytes(q["source"].encode());(S/"process.py").write_bytes(p);(R/"request.json").write_bytes(raw)
sp=importlib.util.spec_from_file_location("original_leaf16_pure_supervisor",S/"process.py");m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
d=R/"pure-process";d.mkdir();cmd=[sys.executable,"-I","-S","-B",str(S/"readback.py"),"--native-root",str(N),"--build",str(B),"--output",str(R/"pure16")]
inspect.signature(m.execute).bind(cmd,d,1800,cwd=R)
receipt=None;error=None
try:
 receipt=m.execute(cmd,d,1800,cwd=R)
 need(receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["stderr_bytes"] and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),"complete pure16 terminal")
 b=(R/"pure16/report.json").read_bytes();v=json.loads(b)
 need(v["status"]=="PASS_ALL16_NORMAL_LEAF_COMPLETE_ZERO_CHILD_REPLAY" and v["cases"]==16 and not v["children_started"] and not v["Torch_executed"],"all actual pure16 rows passed")
 print(json.dumps(dict(status=v["status"],cases=v["cases"],frames=v["frames"],owners=v["complete_owner_endpoints"],report=pin(b)),sort_keys=True),flush=True)
except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc());raise
finally:(R/"outcome.json").write_text(json.dumps(dict(receipt=receipt,error=error,status="PASS" if receipt and receipt["exit_code"]==0 and not error else "FAIL"),sort_keys=True,indent=2)+"\n")
