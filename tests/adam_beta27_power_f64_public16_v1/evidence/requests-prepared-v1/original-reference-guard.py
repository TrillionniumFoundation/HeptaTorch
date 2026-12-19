import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
ROOT=Path("/tmp/HeptaTorch-adam-binary64-options-f64-reference8-source-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,want):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"ordinary exact 0644 source")
 raw=path.read_bytes();b=path.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==a.st_size and pin(raw)==want,"complete stable exact source")
 return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated fixed-reference launcher")
package=ROOT/"reference"
source_index={"bytes":7079,"sha256":"ae5259280e62a0675dca7176d2cfe8941383394a03ada0a80eea2c8f79240152"}
index=json.loads(read(package/"source-index.json",source_index))
need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}==set(index["files"])|{"source-index.json"},"exact frozen46 source population")
for name,want in index["files"].items():read(package/name,want)
gate=json.loads(read(ROOT/"source-gate/report.json",{"bytes":38778,"sha256":"a18e7999563d5a6bb0890064181c7f763087570a2e4b0c98a2d6cd66ff0e15f1"}))
need(gate["status"]=="PASS_ADAM_BINARY64_OPTIONS_F64_REFERENCE_SOURCE_ONLY" and gate["source_index"]==source_index and gate["files"]==46 and gate["cases"]==8 and gate["cycles"]==64 and gate["planned_snapshots"]==1552 and not gate["Torch_executed"] and not gate["native_executed"],"complete actual original source-only gate")
output=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/adam-binary64-options-f64-public8-reference-v1");need(not output.exists() and not output.is_symlink(),"independent new reference output only")
argv=[sys.executable,"-I","-S","-B"]+["/tmp/HeptaTorch-adam-binary64-options-f64-reference8-source-H-v1/reference/run.py","--environment","/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json","--environment-sha256","b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241","--source-manifest-sha256","ae5259280e62a0675dca7176d2cfe8941383394a03ada0a80eea2c8f79240152","--output","/data/heptatorch-fixed215-r33-gh-transport-v4/adam-binary64-options-f64-public8-reference-v1"]
os.execv(sys.executable,argv)
