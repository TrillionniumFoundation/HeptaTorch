"""Complete physical source, process and private-reference custody for original2541."""
import hashlib,json,stat,sys,types
from pathlib import Path
MANIFEST_SHA="1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
QUALIFICATION_SHA="566dddd2c038a5228df44a034211c61a59012a8094dd091e03c3a298f43ed640"
TORCH_INSTALL_SHA="d5c8632a047f9fd708424fa6e1052d34870a9978ab07fd7d6135ca65b736b821"
NUMPY_INSTALL_SHA="32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742"
SOURCE_SHA="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE_SHA="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
RUNNER_SHA="9cd4564e9419dfbf7f0b893db66dcf6ffb107a02ab5db883150906dc9ef766b9"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
 with Path(path).open("x")as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def stable(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"complete ordinary single-link file: "+str(path))
 h=hashlib.sha256();length=0
 with path.open("rb")as f:
  for block in iter(lambda:f.read(1048576),b""):h.update(block);length+=len(block)
 z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(key(a)==key(z)and length==a.st_size,"entire stable physical input: "+str(path))
 return dict(bytes=length,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),
  device=a.st_dev,inode=a.st_ino,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns,nlink=a.st_nlink)
def module(path,name,bind,expected=None):
 raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 need(bind(path,expected)==raw,"entire loaded source remains exact")
 return m
def producers(root):
 result={}
 for p in sorted(Path(root).rglob("*")):
  if p.is_file()or p.is_symlink():
   need("__pycache__"not in p.parts and p.suffix!=".pyc","complete uncached staged producer")
   result[str(p.relative_to(root))]=stable(p)
 return result
def private_inventory(prefix,manifest):
 paths={str(p.relative_to(prefix)):p for p in prefix.rglob("*")if p.is_file()or p.is_symlink()}
 need(len(manifest)==17481 and set(paths)==set(manifest)|{"strict-oracle.lock"},"all17482 private entities, no extras or omissions")
 result={}
 for name,path in sorted(paths.items()):
  value=stable(path)
  if name=="strict-oracle.lock":
   need((value["bytes"],value["sha256"],value["mode"])==(0,sha(b""),420),"unchanged original empty shared lock")
  else:
   need({k:value[k]for k in("bytes","sha256","mode")}=={k:manifest[name][k]for k in("bytes","sha256","mode")},
    "every entire fixed private file: "+name)
  result[name]=value
 return result
def process(receipt,argv,directory,inputs,require_success=True):
 need(receipt["argv"]==argv and receipt["started"]is True and receipt["stdout_EOF"]is True
  and receipt["stderr_EOF"]is True and receipt["forced_cleanup"]is False
  and not receipt.get("timed_out")and not receipt.get("error")and not receipt.get("execution_error")
  and receipt["cleanup_errors"]==[]and receipt["running_descendants_after_cleanup"]==[]
  and receipt["terminated_process_groups"]==[],"complete exact actual process and descendant cleanup")
 for channel in("stdout","stderr"):
  raw=inputs.bind(directory/("runner."+channel),receipt[channel+"_sha256"])
  need(len(raw)==receipt[channel+"_bytes"],"complete original process stream "+channel)
 if require_success:need(receipt["exit_code"]==0,"actual successful child exit")
 return receipt["exit_code"]
def verify_stage(root,bind,expected_stage):
 stage=json.loads(bind(root.parent/"derivation.json",expected_stage))
 need(stage["status"]=="PREPARED_ORIGINAL2541_COMMON2019_NOT_RUN"and stage["repository"]==str(root),
  "complete independent original2541 source derivation")
 found={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()or p.is_symlink()}
 need(found==set(stage["files"]),"all staged producer files and no unlisted paths")
 for name,pin in stage["files"].items():
  p=root/name;raw=bind(p,pin["sha256"]);need(len(raw)==pin["bytes"]and stat.S_IMODE(p.stat().st_mode)==pin["mode"],
   "entire staged producer bytes and mode")
 need(sha(bind(root/"tests/public_f64_arithmetic/run.py"))==RUNNER_SHA,"exact independent original runner derivation")
 need(sha(bind(root/"build/pytorch-install.json"))==TORCH_INSTALL_SHA,"complete actual official Torch pip report")
 need(sha(bind(root/"build/pytorch-reference-support-install.json"))==NUMPY_INSTALL_SHA,"complete actual official NumPy pip report")
 derive=module(root/"tests/common2019_public_f64_arithmetic2541_jsonproof_v2/derive.py","public2541_driver_run_inverse",bind)
 original=bind(root.parent/"original-run.py")
 derived,proof=derive.derive_run(original)
 need(derived==bind(root/"tests/public_f64_arithmetic/run.py")and proof==json.loads(bind(root.parent/"run-inverse.json")),
  "whole original run inverse re-executed")
 return stage,proof
