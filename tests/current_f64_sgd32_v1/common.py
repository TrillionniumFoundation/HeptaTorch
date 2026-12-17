"""Pinned original32 sources and the unchanged shared current3147 paired reader."""
import argparse,gzip,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ORIGINAL=ROOT/"tests/common3128_f32_fixed32_r60_v1"
SOURCE="3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"
IMAGE="179fa6d0870920bad5a1628b2b75340f90c76f881593b59b2d21237d3298ccd5"
REFERENCE=dict(bytes=613362,sha256="97b3b89c3149ae302967596be17cd80462c303f9d0d56c06d4a943e982865033")
REFERENCE_REPORT=dict(bytes=2396,sha256="f7a04befde1d280c3bd9c1b92ec4fc693e88b70cdba28d229f10e59dddd8a68c")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular complete input "+str(path))
 raw=path.read_bytes();z=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole input "+str(path))
 return raw
def identity(path):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular streamed complete input "+str(path))
 h=hashlib.sha256();n=0
 with path.open("rb") as f:
  for b in iter(lambda:f.read(1<<20),b""):h.update(b);n+=len(b)
 z=path.lstat();need(n==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"streamed whole input unchanged")
 return dict(bytes=n,sha256=h.hexdigest())
def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
 raw=read(path);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);need(read(path)==raw,"imported full source unchanged");return m
def apply(raw,edits,label):
 before=raw.decode();after=before
 for old,new,count in edits:
  need(old!=new and after.count(old)==count and new not in after,label+" exact forward boundary")
  after=after.replace(old,new)
 restored=after
 for old,new,count in reversed(edits):
  need(restored.count(new)==count,label+" exact inverse boundary")
  restored=restored.replace(new,old)
 need(restored==before,label+" whole original file inverse")
 compile(after,label,"exec",dont_inherit=True,optimize=0)
 return after,dict(label=label,original=pin(raw),derived=pin(after.encode()),edits=edits,whole_original_file_restored=True)
def arguments(parser):
 parser.add_argument("--binding-package",type=Path,required=True)
 parser.add_argument("--binding-arguments",type=Path,required=True)
 parser.add_argument("--source-lock-sha256",required=True)
 parser.add_argument("--original-index-sha256",required=True)
 return parser
def source_admit(args):
 raw=read(HERE/"source-lock.json");need(pin(raw)["sha256"]==args.source_lock_sha256,"external current32 source lock")
 lock=json.loads(raw);need(lock["schema"]=="heptatorch.current3147.original32.source-lock.v1","explicit current32 source census")
 for rel,w in lock["files"].items():need(identity(ROOT/rel)==w,"every complete fixed current32 source "+rel)
 need(identity(ORIGINAL/"reference/fixed32.json")==REFERENCE,"whole immutable original32 actual reference")
 need(pin(read(ORIGINAL/"source-index.json"))["sha256"]==args.original_index_sha256,"external original32 full source index")
 return lock
def shared(args):
 lock=source_admit(args);package=args.binding_package.resolve()
 need(package.name=="current_f64_sgd3147_saved_v1","explicit shared fifth-layer package")
 for name,w in lock["shared_package"].items():need(identity(package/name)==w,"whole fixed shared3147 source "+name)
 sys.path.insert(0,str(package))
 for name in ("derive","binding","paired_readback"):
  need(name not in sys.modules,"no ambiguous shared admission import")
  load(package/(name+".py"),name)
 binding=sys.modules["binding"]
 raw=read(args.binding_arguments);plan=json.loads(raw)
 need(isinstance(plan["argv"],list) and all(isinstance(x,str) for x in plan["argv"]),"complete explicit binding argv")
 p=argparse.ArgumentParser(allow_abbrev=False);binding.arguments(p);a=p.parse_args(plan["argv"]);binding.configure(a)
 need(binding.SOURCE==SOURCE and identity(a.binary)==dict(bytes=11776000,sha256=IMAGE),"one actual current3147 source and ELF")
 return binding,a,dict(arguments=pin(raw),package=str(package),complete_argv=plan["argv"])
def paths(args,binding):
 lock=source_admit(args)
 paths={ROOT/p for p in lock["files"]}|{HERE/"source-lock.json",ORIGINAL/"source-index.json",ORIGINAL/"reference/fixed32.json",args.binding_arguments.resolve()}
 paths.update(binding.source_paths())
 return sorted(paths,key=str)
def census(paths):return {str(p):identity(p) for p in paths}
def capture(paths,output):
 output.mkdir()
 mapping={}
 for i,path in enumerate(paths):
  path=Path(path);w=identity(path);destination=output/("%04d-%s"%(i,path.name));mode=stat.S_IMODE(path.stat().st_mode)
  with path.open("rb") as src,destination.open("xb") as dst:
   for block in iter(lambda:src.read(1<<20),b""):dst.write(block)
  os.chmod(destination,mode)
  need(identity(destination)==w and identity(path)==w,"complete source capture byte equality")
  mapping[str(path)]=dict(captured=str(destination),mode=mode,**w)
 return mapping
def reference_admit(output):
 # This is the entire unchanged original strict reader, including its process,
 # Torch-import and original-absolute-path read prohibitions.
 reader=load(ORIGINAL/"reference/fixed32-reader.py","current32_complete_original119_reader")
 argv=[str(ORIGINAL/"reference/fixed32-reader.py"),"--package","/data/heptatorch-f64-sgd32-fixed-reference-r60-complete-v1/package","--restored","/data/heptatorch-f64-sgd32-fixed-reference-r60-complete-v1/restored","--historical","/data/heptatorch-f64-sgd32-strict-reference-r60-v1/historical32.json","--output",str(output)]
 saved=sys.argv;sys.argv=argv
 try:code=reader.main()
 finally:sys.argv=saved
 raw=read(output/"report.json");q=json.loads(raw)
 need(code==0 and pin(raw)==REFERENCE_REPORT,"all original119,11,804 snapshots and11256 fields unchanged")
 need(pin(gzip.decompress(read(output/"native-reference.json.gz")))==REFERENCE,"full immutable reference output")
 return q
def paired(args,binding,actual):
 need(identity(actual.binary)==dict(bytes=11776000,sha256=IMAGE),"actual3147 ELF")
 result=binding.bind(actual)
 need(result["source_sha256"]==SOURCE and result["native_sha256"]==IMAGE,"complete current3147 cold qualification")
 return dict(source=identity(actual.aggregate),native=identity(actual.binary),complete_current3147_paired_admission=result)
def inventory(root):
 root=Path(root);rows={}
 for p in sorted(root.rglob("*")):
  need(not p.is_symlink(),"no raw capture symbolic links")
  if p.is_file():rows[p.relative_to(root).as_posix()]=dict(mode=stat.S_IMODE(p.stat().st_mode),**identity(p))
 return rows
