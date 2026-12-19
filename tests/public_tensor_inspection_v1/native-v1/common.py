"""Complete immutable inputs for explicit versioned Tensor inspection."""
import hashlib,json,stat,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE="8176bb94e8549f69d37a7c8a82718ef63d834575f57d7c56c40f57899cd944f2"
SOURCE_BYTES=11958990
NATIVE=None
NATIVE_BYTES=None
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,message):
 if not ok:raise ValueError("public-tensor-inspection: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with Path(path).open("xb") as stream:stream.write(raw)
 return pin(raw)
class Inputs:
 def __init__(self):self.records={}
 def bind(self,path,pin=None):
  path=Path(path).absolute()
  need(path.resolve(strict=True)==path,"literal physical input: "+str(path))
  before=path.lstat()
  need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input")
  raw=path.read_bytes();after=path.lstat()
  need(type(raw) is bytes and all(getattr(before,k)==getattr(after,k) for k in FIELDS),"complete stable input read")
  row=dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode),physical={k:getattr(after,k) for k in FIELDS})
  if isinstance(pin,dict):
   need(set(pin) in ({"bytes","sha256"},{"bytes","sha256","mode"}) and all(row[k]==v for k,v in pin.items()),"complete input identity: "+str(path))
  else:need(pin is None or row["sha256"]==pin,"complete input SHA: "+str(path))
  need(self.records.setdefault(str(path),row)==row,"same complete physical input on reread")
  return raw
 def recheck(self):
  for path,row in list(self.records.items()):self.bind(path,{k:row[k] for k in ("bytes","sha256","mode")})
  return len(self.records)
def module(path,raw,name):
 result=types.ModuleType(name);result.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
 return result

ENVIRONMENT=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json")
REFERENCE_PACKAGE=Path("/tmp/HeptaTorch-public-tensor-inspection-leaf16-reference-H-v1/package")
CASE_PIN={'bytes': 6091, 'sha256': 'c40e5a67fa3536b39e8ffc8624c0afb93d07a8cae0a70eec45662df820aa6026'}
def source_admission(inputs,expected_lock):
 raw=inputs.bind(HERE/"source-lock.json",expected_lock);lock=json.loads(raw)
 need(lock["schema"]=="heptatorch.public-tensor-inspection.native-source.v1","whole source index schema")
 need(set(lock["files"])=={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file() and p.name!="source-lock.json"},"exact complete native source package")
 sources={}
 for name,want in lock["files"].items():
  need(not Path(name).is_absolute() and ".." not in Path(name).parts,"complete contained source")
  data=inputs.bind(HERE/name,want);sources[name]=data
  if name.endswith(".py"):compile(data,str(HERE/name),"exec",dont_inherit=True,optimize=0)
 return sources,lock
def candidate_admission(args,inputs):
 import re
 need(isinstance(args.native_bytes,int) and 0<args.native_bytes<=16777216 and re.fullmatch("[0-9a-f]{64}",args.native_sha256),"actual complete native identity required")
 import cold_admission
 return cold_admission.admit(args.production_package,args.cold_root,args.parent,dict(bytes=args.native_bytes,sha256=args.native_sha256),inputs)
def load_wire(sources):
 import ast
 raw=sources["basis/wire_original.py"];current=sources["wire.py"]
 old=ast.parse(raw);new=ast.parse(current);names={"Payload","packet","parse"};proof={}
 for name in names:
  a=[n for n in old.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name]
  b=[n for n in new.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name]
  need(len(a)==len(b)==1,"complete original public wire definition")
  before=ast.get_source_segment(raw.decode(),a[0]).encode();after=ast.get_source_segment(current.decode(),b[0]).encode()
  need(before==after,"every original ordinary packet definition byte")
  proof[name]=pin(before)
 def mib(tree):
  return [ast.dump(n.value,include_attributes=False) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="MIB" for t in n.targets)]
 need(mib(old)==mib(new),"unchanged ordinary frame extent")
 need({n.name for n in new.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}==names,"only complete ordinary public packet definitions imported")
 return module(HERE/"wire.py",current,"public_cumsum_ordinary_wire"),proof

