import ast,hashlib,json,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary frozen input");b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole input");return b
def apply(old,edits):
 value=old
 for e in edits:
  need(value.count(e["before"])==e["count"],"complete forward edit cardinality");value=value.replace(e["before"],e["after"])
 restored=value
 for e in reversed(edits):
  need(restored.count(e["after"])==e["count"],"complete inverse cardinality");restored=restored.replace(e["after"],e["before"])
 need(restored==old,"entire old source inverse");return value
def functions(raw):
 tree=ast.parse(raw);rows={}
 for n in tree.body:
  if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):rows[n.name]=ast.get_source_segment(raw,n)
  if isinstance(n,ast.ClassDef):
   for m in n.body:
    if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef)):rows[n.name+"."+m.name]=ast.get_source_segment(raw,m)
 return rows

BASE=Path("/dev/shm/heptatorch-ng6-singlediv-r155-regression48-v1")
def packet(name,wanted):
 raw=read(BASE/name);need(pin(raw)==wanted,"whole frozen "+name);obj=json.loads(raw)
 for name,row in obj["files"].items():need(pin(row["text"].encode())==dict(bytes=row["bytes"],sha256=row["sha256"]),"whole capsule file "+name)
 return raw,obj,{n[6:]:v["text"] for n,v in obj["files"].items() if n.startswith("probe/")}
raw,C,files=packet("capsule.json",dict(bytes=532643,sha256="9871f79f83b86efdf2701ced7bee87a9775f9733018159ca9c77489ed56654ea"))
oldraw,O,old=packet("basis-original-div48.json",dict(bytes=453443,sha256="3dab80c50d9e81ff316ea99679fdc8a76f694a37994a8ffef6dd9eca4de82364"))
currentraw,N,new80=packet("basis-current3400-native80.json",dict(bytes=663582,sha256="fbee2a82862ccf73d70ac069736635476c87f002bdf5302950e372224a007e7c"))
need(len(C["files"])==51 and len(files)==48 and len(old)==42 and len(new80)==54,"complete original and current file census")
python_files=[]
for n,row in C["files"].items():
 if n.endswith(".py"):ast.parse(row["text"],filename=n);compile(row["text"],n,"exec",dont_inherit=True,optimize=0);python_files.append(n)
index=json.loads(files["source-index.json"]);need(set(index["files"])==set(files)-{"source-index.json"},"complete source index")
for n,p in index["files"].items():need(pin(files[n].encode())==p,"every whole indexed file")
need(pin(files["source-index.json"].encode())==C["source_manifest"],"complete outer source manifest")
changed={"binding.py","cold-reader.py","source-bridge.py","preflight.py","runtime-config.json","whole-source-inverses.json","source-index.json"}
unchanged=sorted(set(old)-changed);need(len(unchanged)==35,"exact unchanged original population")
for n in unchanged:need(files[n]==old[n],"entire unchanged original observer "+n)
required={"engine.py","model.py","model-derivation.json","run.py","reader.py","cases.py","cases.json","gate_stage.py","fixed215-validation-block.py","fixed215-validation-derivation.json","population-origin.json","original277-source-pins.json"}
need(required<=set(unchanged),"all original numeric and Owner observation predicates")
for manifest,count in (("whole-source-inverses.json",9),("whole-immediate-inverses.json",4)):
 proof=json.loads(files[manifest]);need(len(proof["files"])==count,"whole inverse population")
 for n,r in proof["files"].items():
  b=files[r["basis"]];need(pin(b.encode())==r["original"] and pin(files[n].encode())==r["effective"],"whole source inverse endpoints")
  need(apply(b,r["edits"])==files[n],"entire forward and inverse source "+n)
 if count==4:
  for n,r in proof["files"].items():need(files[r["basis"]]==old[n],"whole immediate successful original48 source")
need(files["basis-original-div48-whole-source-inverses.json"]==old["whole-source-inverses.json"],"whole previous proof preserved")
need(files["cold-reader.py"]==new80["cold-reader.py"] and files["source-bridge.py"]==new80["source-bridge.py"],"byte-identical actual3400 admission helpers")
cfg=json.loads(files["runtime-config.json"]);prior=json.loads(old["runtime-config.json"]);actual=json.loads(new80["runtime-config.json"])
rebound={"cold_root","source","native","parent","cold_source_files","arguments","cold_files"}
need(set(cfg)==set(prior)==set(actual),"complete actual configuration census")
for k in rebound:need(cfg[k]==actual[k],"whole actual3400 cold binding "+k)
for k in cfg.keys()-rebound-{"schema"}:need(cfg[k]==prior[k],"whole original48 reference and custody binding "+k)
need(cfg["reference_root"]=="/data/heptatorch-ng6-div48-fixed-reference-r154-v1","reuse original fixed reference")
cp=json.loads(C["files"]["controller-inverse.json"]["text"]);controller=C["files"]["controller.py"]["text"];oldcontroller=C["files"]["original-div48-controller.py"]["text"]
need(oldcontroller==O["files"]["controller.py"]["text"] and len(cp["edits"])==3,"entire original controller and three identity edits")
need(pin(oldcontroller.encode())==cp["original"] and pin(controller.encode())==cp["effective"] and apply(oldcontroller,cp["edits"])==controller,"whole controller forward and inverse")
need(functions(oldcontroller)["complete"]==functions(controller)["complete"],"all original process EOF cleanup terminal assertions")
need(read(BASE/"capsule.json")==raw and read(BASE/"basis-original-div48.json")==oldraw and read(BASE/"basis-current3400-native80.json")==currentraw and "torch" not in sys.modules,"whole source-only reread")
report=dict(status="PASS_COMPLETE51_REGRESSION48_AST_ALL_INVERSES_AND_UNCHANGED_NUMERIC_OBSERVERS",capsule=pin(raw),old48_capsule=pin(oldraw),actual3400_native80_capsule=pin(currentraw),python_files=python_files,unchanged_original_files={n:pin(files[n].encode()) for n in unchanged},whole_source_inverse_counts=[9,4],changed_admission_files=sorted(changed),new_source=cfg["source"],new_native=cfg["native"],original_reference_root=cfg["reference_root"],whole_controller_inverse=cp,native_compiler_or_Torch_executed=False)
out=BASE/"source-check-report.json";payload=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with out.open("xb") as f:f.write(payload)
need(read(out)==payload,"whole report readback")
print(json.dumps(dict(status=report["status"],report=pin(payload),path=str(out))),flush=True)
