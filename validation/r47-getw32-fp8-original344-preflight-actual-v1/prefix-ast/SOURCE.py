import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
Q=json.loads(sys.argv[1]);O=Path(Q["output"]);O.mkdir(exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def put(n,b):
 if not isinstance(b,bytes):b=(json.dumps(b,sort_keys=True,indent=2)+"\n").encode()
 with (O/n).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert (O/n).read_bytes()==b
put("SOURCE.py",sys.orig_argv[-2].encode());put("INPUTS.json",sys.argv[1].encode())
data=[]
for e in Q["files"]:
 b=Path(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")};data.append(b)
ast.parse(data[0]);compile(data[0],Q["files"][0]["path"],"exec")
q=json.loads(data[1]);l=json.loads(data[2]);assert l["args"][-1].encode()==data[0]and l["stdin"].encode()==data[1]
assert l["timeout_seconds"]==600 and l["memory_max_bytes"]==4294967296
R={"status":"PASS_PREFIX_AST_AND_FULL_ARGV_STDIN_BINDING","files":Q["files"],"native_executed":False,"compiler_executed":False,"checked_time_ns":time.time_ns()}
put("REPORT.json",R);print(json.dumps(R,sort_keys=True),flush=True)
