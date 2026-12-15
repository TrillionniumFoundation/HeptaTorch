"""Shared immutable-input helpers for six original reference processes."""
import hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
TOP=ROOT.parent
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
MANIFEST_SHA="95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3"
PYTHON=PREFIX/"bin/python3.12"
COUNTS={"typed_relu":776,"half_neg":371,"wide_neg":405,"half_mul":312,"half_addsub":1006,"half_div":1196}
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
CHECKER="3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link input "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full input "+str(p))
 need(expected is None or sha(raw)==expected,"full input SHA "+str(p));return raw
def pin(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def dump(path,value):
 with Path(path).open("x")as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def space(path):
 s=os.statvfs(Path(path));available=s.f_bavail*s.f_frsize
 need(available>=10*(1<<30),"keep at least10GiB on output filesystem")
 return available
def source_census():
 raw=read(TOP/"source-stage.json");stage=json.loads(raw)
 need(stage["status"]=="PREPARED_SIX_COMPLETE_ORIGINAL_REFERENCE_PRODUCERS_NOT_RUN","actual source preparation")
 actual={str(p.relative_to(ROOT))for p in ROOT.rglob("*")if p.is_file()}
 need(actual==set(stage["files"]),"complete immutable cohort source census")
 for name,row in stage["files"].items():need(pin(ROOT/name)==row,"whole source bytes/mode "+name)
 return dict(files=len(actual),manifest=pin(TOP/"source-stage.json"),all_original_sources_unchanged=True)
def private_census():
 records={};seen=set()
 for p in sorted(PREFIX.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):need(not p.is_symlink(),"ordinary private directory");continue
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary unique private input")
  inode=(s.st_dev,s.st_ino);need(inode not in seen,"no private physical aliases");seen.add(inode)
  records[str(p.relative_to(PREFIX))]=dict(**pin(p),device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 need(len(records)==17482,"complete original17482 installation files")
 return records
