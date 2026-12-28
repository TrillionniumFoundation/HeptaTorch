import ast,hashlib,json,os,pathlib,resource,signal,sys,time
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
P=pathlib.Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
C=P(sys.argv[1]);want=json.loads(sys.argv[2]);mr=(C/"CONTROL_MANIFEST.v2.json").read_bytes();assert pin(mr)==want
manifest=json.loads(mr);t=time.monotonic();files={}
for n,e in manifest["files"].items():
 b=(C/n).read_bytes();assert pin(b)==e,n
 if n.endswith(".py"):ast.parse(b);compile(b,str(C/n),"exec")
 files[n]=e
q=json.loads((C/"REQUEST.v2.json").read_bytes());modules=[]
for version,groups in q["modules"].items():
 for role,items in groups.items():
  assert len(items)==14
  for rel,e in items.items():
   p=P(e["path"]);assert not p.is_symlink();b=p.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p);ast.parse(b);compile(b,str(p),"exec");modules.append(dict(version=version,role=role,name=rel,**e))
for e in [q["native"],q["python"],q["spec"],q["clients_archive"],*q["owner_dependencies"].values()]:
 b=P(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}
r=dict(schema="r47.owned-node-reuse-sync.native-preflight.v1",status="PASS_AST_WHOLE9_CONTROLS_AND56_MODULE_PINS",controls=files,manifest=want,modules=modules,native=q["native"],elapsed_seconds=time.monotonic()-t,cpu_seconds=time.process_time(),model_executed=False,native_executed=False,compiler_executed=False,full_SOURCE_admission=False)
p=C.parent/"PREFLIGHT.v2.json";raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw
print(json.dumps(dict(status=r["status"],report=dict(path=str(p),**pin(raw))),sort_keys=True),flush=True)
