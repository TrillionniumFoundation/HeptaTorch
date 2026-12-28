import ast,concurrent.futures,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete durable materialization");return dict(path=str(p),**pin(b))
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated materializer")
q=json.loads(sys.argv[1]);started=time.time_ns();cpu=time.process_time_ns()
pieces=[]
for row in q["transport"]["parts"]:
 b=Path(row["path"]).read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"complete fixed transport part");pieces.append(b)
raw=b"".join(pieces);need(pin(raw)=={k:q["transport"][k]for k in("bytes","sha256")},"complete frozen ordered transport")
T=json.loads(raw);need(T["schema"]=="r47.getw32-fp8.original-models-small-archive-transport.v1"and T["root"]==q["original_root"],"complete original archive destination")
need(set(q["changes"])=={"VERIFY.py","MANIFEST.json","LOCK.json"},"only three new archive controls")
for name,row in q["changes"].items():
 need(pin(T["files"][name].encode())==row["before"],"complete original control preimage")
 T["files"][name]=row["whole_after_utf8"];need(pin(T["files"][name].encode())==row["after"],"complete new control postimage")
T["root"]=q["control_root"]
root=Path(T["root"]);need(root.is_absolute()and not root.exists(),"create-only control root");root.mkdir(parents=True)
files={n:s.encode()for n,s in T["files"].items()};need(len(files)==70,"complete frozen70 archive members")
manifest=json.loads(files["MANIFEST.json"]);need(set(files)==set(manifest["files"])|{"MANIFEST.json","LOCK.json"}and len(manifest["files"])==68,"closed70 archive membership")
for name,e in manifest["files"].items():need(pin(files[name])=={k:e[k]for k in("bytes","sha256")},"complete declared archive member "+name)
need(json.loads(files["LOCK.json"])["manifest"]==pin(files["MANIFEST.json"]),"complete manifest lock")
for n in files:
 p=Path(n);need(str(p)==n and not p.is_absolute()and all(x not in(".","..","")for x in p.parts),"ordinary relative member")
def one(n):return n,put(root/n,files[n])
with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
 futures=[pool.submit(one,n)for n in files];rows=dict(f.result()for f in futures)
compiled=[]
for n,b in files.items():
 if n.endswith(".py"):compile(ast.parse(b,filename=str(root/n)),str(root/n),"exec");compiled.append(n)
for n,b in files.items():need((root/n).read_bytes()==b,"all70 final readback")
out=Path(q["output"]);need(not out.exists(),"fresh materialization observation");out.mkdir()
put(out/"SOURCE.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());put(out/"INPUTS.json",enc(q))
R=dict(schema="r47.getw32-fp8.original-models-small-archive-materialization.v2",status="PASS_COMPLETE70_ARCHIVE_V2_MATERIALIZATION_AST_ONLY",files=rows,compiled=compiled,started_ns=started,finished_ns=time.time_ns(),cpu_ns=time.process_time_ns()-cpu,resource=dict(cpu_seconds=10,address_space_bytes=536870912,alarm_seconds=60),component_executed=False,SOURCE_executed=False,HIA_interpreter_executed=False,native_executed=False)
rp=put(out/"REPORT.json",enc(R));print(json.dumps(dict(status=R["status"],report=rp,files=len(files),compiled=len(compiled),cpu_ns=R["cpu_ns"]),sort_keys=True),flush=True)
