"""Complete byte readers and fixed original observation modules for empty-gradient SGD."""
import hashlib, importlib.util, json, stat, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE="88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55"
NATIVE=None  # The complete observed3271 cold profile supplies the ELF identity.
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def identity(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary complete input "+str(path))
 h=hashlib.sha256();count=0
 with path.open("rb") as f:
  for block in iter(lambda:f.read(1<<20),b""):h.update(block);count+=len(block)
 b=path.lstat()
 need(count==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole input "+str(path))
 return dict(bytes=count,sha256=h.hexdigest())
def read(path,expected=None):
 path=Path(path);before=identity(path);raw=path.read_bytes()
 need(identity(path)==before==pin(raw),"whole stable input read")
 if isinstance(expected,str):need(before["sha256"]==expected,"entire fixed source "+str(path))
 elif expected is not None:need(before==expected,"entire fixed input "+str(path))
 return raw
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
 raw=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s)
 sys.modules[name]=m;s.loader.exec_module(m);need(read(path)==raw,"complete imported source unchanged");return m
def native_modules():
 lock=json.loads(read(ROOT/"tests/common2699_f64_factory_successor_v1/source-lock.json"))
 for relative,expected in lock["fixed_sources"].items():
  if relative.startswith(("tests/numeric_predicates/","tests/half_logical/","tests/differentiable_view_native_review/")):
   need(identity(ROOT/relative)==expected,"fixed complete original native observer")
 sys.path.insert(0,str(ROOT/"tests"))
 from numeric_predicates import native
 return native,native.load_wire(ROOT,read)
def original_model():
 path=ROOT/"tests/f64_inplace_ad_saved_v1/model.py"
 read(path,"ca746215f57d97123967f52c61a9ebbfd1cf0e5bc147cbc48e64a0b2fc67da76")
 return load(path,"model")
def original_engine():
 original_model();path=ROOT/"tests/common2699_f64_factory_successor_v1/engine.py"
 read(path,"347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc")
 return load(path,"empty48_original_public_and_refusal")
def transports(native):
 path=ROOT/"tests/common2699_f64_factory_successor_v1/transport.py"
 read(path,"d1eb6550440e610fac48db70843d7d59ede9c601ed6c82bd828c152a78622d44")
 return load(path,"empty48_original_every_frame").classes(native)
def census(paths):return {str(p):identity(p) for p in sorted(set(map(Path,paths)),key=str)}
def tree(root):
 root=Path(root);result={}
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"ordinary complete captured tree")
  if p.is_file():result[str(p.relative_to(root))]=identity(p)
 return result
def source_admit(expected_lock_sha256):
 path=HERE/"native-source-lock.json";raw=read(path,expected_lock_sha256);lock=json.loads(raw)
 need(lock["schema"]=="heptatorch.empty48.native-source-lock.v1","exact native source census")
 for relative,expected in lock["files"].items():need(identity(ROOT/relative)==expected,"all complete native producer bytes "+relative)
 paths=[ROOT/relative for relative in lock["files"]]+[path]
 return paths,census(paths)
