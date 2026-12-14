import hashlib,json,os,stat,subprocess,time
from pathlib import Path
ROOT=Path("/home/qq/heptatorch-work/20261213-7806b6816f33")
OUT=ROOT/"private312-capability-v1"
OUT.mkdir(exist_ok=False)
def record(p):
 p=Path(p)
 try:
  s=p.lstat()
  d=dict(path=str(p),mode=stat.S_IMODE(s.st_mode),regular=stat.S_ISREG(s.st_mode),symlink=p.is_symlink(),size=s.st_size,device=s.st_dev,inode=s.st_ino,nlink=s.st_nlink)
  if stat.S_ISREG(s.st_mode):
   h=hashlib.sha256()
   with p.open("rb") as f:
    while b:=f.read(1048576): h.update(b)
   d["sha256"]=h.hexdigest()
  return d
 except FileNotFoundError:return dict(path=str(p),exists=False)
P=Path("/home/qq/heptatorch-work/20261213-b0926bb42477/half-oracle-private-v1")
checks=[P/"bin/python3.12",P/"pytorch-reference-wheel.whl",P/"pyvenv.cfg",P/"lib/libpython3.12.so.1.0",P/"strict-oracle.lock",P.parent/"copy-manifest.json"]
result=dict(files=[record(p) for p in checks],native_executed=False,torch_executed=False)
code="""import json,sys,sysconfig,platform,site,importlib.util
from pathlib import Path
p=Path(sys.prefix)
spec=importlib.util.find_spec('torch')
print(json.dumps(dict(version=sys.version,executable=sys.executable,prefix=sys.prefix,base_prefix=sys.base_prefix,sys_path=sys.path,stdlib=sysconfig.get_path('stdlib'),libdir=sysconfig.get_config_var('LIBDIR'),ldlibrary=sysconfig.get_config_var('LDLIBRARY'),platform=platform.platform(),site_packages=site.getsitepackages(),torch_spec=None if spec is None else dict(origin=spec.origin,paths=list(spec.submodule_search_locations or []))),sort_keys=True))
"""
argv=[str(P/"bin/python3.12"),"-I","-S","-B","-c",code]
t=time.monotonic()
try:
 r=subprocess.run(argv,capture_output=True,timeout=60)
 (OUT/"python.stdout").write_bytes(r.stdout);(OUT/"python.stderr").write_bytes(r.stderr)
 result["python"]=dict(argv=argv,exit_code=r.returncode,stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-t,stdout_bytes=len(r.stdout),stderr_bytes=len(r.stderr),stdout_sha256=hashlib.sha256(r.stdout).hexdigest(),stderr_sha256=hashlib.sha256(r.stderr).hexdigest(),observation=json.loads(r.stdout) if r.returncode==0 else None)
except Exception as e:result["python"]=dict(argv=argv,error=repr(e))
result["after_interpreter"]=record(P/"bin/python3.12")
(OUT/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
