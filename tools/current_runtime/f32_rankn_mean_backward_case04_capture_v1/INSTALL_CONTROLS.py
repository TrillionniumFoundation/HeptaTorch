import ast,hashlib,json,os,resource,signal,sys,time,traceback
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15)
start=time.monotonic();cpu=time.process_time();q=json.load(sys.stdin);root=Path(q["root"]);root.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def need(v,m):
 if not v:raise AssertionError(m)
rows=[]
for x in q["files"]:
 p=root/x["relative"];need(p.is_relative_to(root)and ".."not in Path(x["relative"]).parts,"safe exact control path");b=x["text"].encode();need(pin(b)==x["content"],"complete frozen input content")
 if p.suffix==".py":compile(b,str(p),"exec");ast.parse(b)
 elif p.suffix==".json":json.loads(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only control")
 need(p.read_bytes()==b,"whole installed content")
 rows.append(dict(path=str(p),content=pin(b)))
rel=json.loads((root/"controls/COMPLETE_CONTROL_RELATION.json").read_bytes());w=(root/"controls/CAPTURE_MEAN_CASE04_FIRST278.py").read_text()
need(w==rel["worker"]["after_text"],"whole final worker")
back=w
for e in reversed(rel["worker"]["ordered_edits"]):
 need(back[e["at"]:e["at"]+len(e["after"])]==e["after"],"exact inverse segment");back=back[:e["at"]]+e["before"]+back[e["at"]+len(e["after"]):]
need(back==rel["worker"]["before_text"],"whole capture inverse")
o=(root/"controls/RUN_CAPTURE_ONCE.py").read_text();need(o==rel["outer"]["after_text"],"whole final outer")
for e in reversed(rel["outer"]["edits"]):need(o.count(e["after"])==1,"unique full outer inverse");o=o.replace(e["after"],e["before"])
need(o==rel["outer"]["before_text"],"whole original outer")
need(ast.dump(ast.parse(w).body[-1])==ast.dump(ast.parse(rel["worker"]["before_text"]).body[-1]),"same guarded main invocation")
before=ast.parse(rel["worker"]["before_text"]);after=ast.parse(w)
for name in ("need","pin","enc","physical","read","module","identity"):
 a=next(x for x in before.body if isinstance(x,ast.FunctionDef)and x.name==name);b=next(x for x in after.body if isinstance(x,ast.FunctionDef)and x.name==name)
 need(ast.get_source_segment(rel["worker"]["before_text"],a)==ast.get_source_segment(w,b),"whole original helper "+name)
r=dict(schema="heptatorch.mean-case04.capture-controls.source-only-install.v1",status="PASS_COMPLETE_CONTROL_INSTALL_AND_STATIC_INVERSE",native_executed=False,SOURCE_VM_executed=False,files=rows,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19))
need(r["CPU_seconds"]<=10 and r["wall_seconds"]<15,"original source-only limits");raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();out=root/"PREPARATION_REPORT.json";out.write_bytes(raw);need(out.read_bytes()==raw,"whole preparation readback");print(json.dumps(dict(status=r["status"],report_path=str(out),content=pin(raw),CPU_seconds=r["CPU_seconds"],wall_seconds=r["wall_seconds"])),flush=True)
