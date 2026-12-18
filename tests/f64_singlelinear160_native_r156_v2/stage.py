import hashlib,json,os,stat,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink();b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"));return b
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
raw=read("/data/heptatorch-ng6-singlelinear160-native-input-r156-v2.json");expected={"bytes":1083616,"sha256":"0f6673e2ebb25877555e4fcaac8048582e5afbe3e797fa333a266a113699d35e"};assert pin(raw)==expected
C=json.loads(raw);R=Path(C["root"]);assert str(R)=="/data/heptatorch-ng6-singlelinear160-native-r156-v2";assert len(C["files"])==74;os.umask(0o022);R.mkdir(parents=True,exist_ok=False)
for name,row in C["files"].items():
 rel=Path(name);assert not rel.is_absolute() and ".." not in rel.parts and str(rel)==name
 b=row["text"].encode();assert pin(b)==dict(bytes=row["bytes"],sha256=row["sha256"]);q=R/rel;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open("xb") as f:f.write(b)
 assert read(q)==b
 if name.endswith(".py"):compile(b,str(q),"exec",dont_inherit=True,optimize=0)
assert pin(read(R/"probe/source-index.json"))==C["source_manifest"]=={"bytes":9906,"sha256":"72498296cea70f9fec158fdc01ec6fc2509363831b661f6f6ffe136cf334cd12"}
binding=(json.dumps(dict(path="/data/heptatorch-ng6-singlelinear160-native-input-r156-v2.json",encoding="utf-8-json",packet=expected),sort_keys=True,indent=2)+"\n").encode()
for name,b in (("frozen-package.json",raw),("upload-binding.json",binding)):
 q=R/name
 with q.open("xb") as f:f.write(b)
 assert read(q)==b

def inverse_bytes(value,edits,reverse=False):
 s=value.decode()
 for e in (list(reversed(edits)) if reverse else edits):
  a,b=(e["after"],e["before"]) if reverse else (e["before"],e["after"])
  assert s.count(a)==e["count"];s=s.replace(a,b)
 return s.encode()
F={name:row["text"].encode() for name,row in C["files"].items()}
index=json.loads(F["probe/source-index.json"])
assert set(index["files"])=={n[6:] for n in F if n.startswith("probe/") and n!="probe/source-index.json"}
for name,want in index["files"].items():assert pin(F["probe/"+name])==want
for name in ("whole-source-inverses.json","whole-immediate-inverses.json"):
 proof=json.loads(F["probe/"+name]);assert len(proof["files"])==9
 for target,row in proof["files"].items():
  before=F["probe/"+row["basis"]];after=F["probe/"+target]
  assert pin(before)==row["original"] and pin(after)==row["effective"]
  assert inverse_bytes(before,row["edits"])==after and inverse_bytes(after,row["edits"],True)==before
for name,basis in (("controller-inverse.json","original-div48-controller.py"),("controller-immediate-inverse.json","original-singlediv80-controller.py")):
 proof=json.loads(F[name]);assert pin(F[basis])==proof["original"] and pin(F["controller.py"])==proof["effective"]
 assert inverse_bytes(F[basis],proof["edits"])==F["controller.py"] and inverse_bytes(F["controller.py"],proof["edits"],True)==F[basis]
ep=json.loads(F["probe/whole-source-inverses.json"])["files"]["engine.py"]
assert len(ep["edits"])==11 and inverse_bytes(F["probe/basis-sub36-engine.py"],ep["edits"][:8])==F["probe/basis-singlediv80-engine.py"]
assert inverse_bytes(F["probe/engine.py"],ep["edits"][-3:],True)==F["probe/basis-singlediv80-engine.py"]
assert pin(F["probe/basis-singlediv80-engine.py"])==dict(bytes=14086,sha256="500ab9be9a60333a1670bfdda2dff0eaf98d6687c0a839851a68bffd4e0e28bf")
assert pin(F["probe/model.py"])==dict(bytes=2040,sha256="dd403d47104a8b02b11418bbb9a00fed5fba727866fdf2e549516c152db567da")
cfg=json.loads(F["probe/runtime-config.json"]);bound={}
for field,root in (("cold_files",Path(cfg["cold_root"])),("cold_source_files",Path(cfg["cold_root"])),("reference_source_files",Path(cfg["reference_root"])/"source"),("reference_files",Path(cfg["reference_root"]))):
 for name,want in cfg[field].items():
  p=root/name;b=read(p);assert pin(b)==want;bound[str(p)]=want
for path,want in ((Path(cfg["arguments"]["binary"]),cfg["native"]),(Path(cfg["cold_root"])/"source-out/aggregate.hepta",cfg["source"]),(Path(cfg["reference_root"])/"source/source-index.json",cfg["reference_source_manifest"])):
 assert pin(read(path))==want;bound[str(path)]=want
for name,b in F.items():assert read(R/name)==b
for path,want in bound.items():assert pin(read(path))==want
proof=dict(schema="heptatorch.singlelinear160.corrected-reference-lifetime-stage.r156.v2",status="PASS_COMPLETE74_AST_ALL_INVERSES_FULL_COLD_AND_REFERENCE_BINDINGS",files=len(F),source_files=len(index["files"]),python_asts=sum(n.endswith(".py") for n in F),complete_source_chains=18,complete_controller_chains=2,complete_old_engine_bytes=14086,reference_lifetime_additions=3,original_graph_model_unchanged=True,source=cfg["source"],native=cfg["native"],packet=expected,all_files_reread=True,bound_inputs=bound,all_bound_inputs_reread=True,native_executed=False,Torch_executed=False,source_modules_executed=False)
b=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode();q=R/"stage-report.json"
with q.open("xb") as f:f.write(b)
assert read(q)==b
print(json.dumps(dict(status=proof["status"],files=len(F),AST=proof["python_asts"],report=pin(b))),flush=True)
