import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
ROOT=Path("/tmp/HeptaTorch-adam-beta27-power-f64-reference16-source-H-v1")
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
source_index={"bytes":9435,"sha256":"a428ea0cb690c3724e237335845bed6883275c73939dc82a5e2fa6e5c3c9072a"}
index=json.loads(read(package/"source-index.json",source_index))
need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}==set(index["files"])|{"source-index.json"},"exact frozen58 source population")
for name,want in index["files"].items():read(package/name,want)
gate=json.loads(read(ROOT/"source-gate/report.json",{"bytes":95665,"sha256":"167c442965eb481c67a143e8ba9dccc2b28b619c592068ca3adf4d2882db9d38"}))
need(gate["status"]=="PASS_ADAM_BETA27_POWER_F64_REFERENCE_SOURCE_ONLY" and gate["source_index"]==source_index and gate["files"]==58 and gate["cases"]==16 and gate["cycles"]==128 and gate["planned_snapshots"]==3104 and not gate["Torch_executed"] and not gate["native_executed"],"complete actual original source-only gate")
output=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/adam-beta27-power-f64-public16-reference-v1");need(not output.exists() and not output.is_symlink(),"independent new reference output only")
argv=[sys.executable,"-I","-S","-B"]+["/tmp/HeptaTorch-adam-beta27-power-f64-reference16-source-H-v1/reference/run.py","--environment","/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json","--environment-sha256","b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241","--source-manifest-sha256","a428ea0cb690c3724e237335845bed6883275c73939dc82a5e2fa6e5c3c9072a","--output","/data/heptatorch-fixed215-r33-gh-transport-v4/adam-beta27-power-f64-public16-reference-v1"]
os.execv(sys.executable,argv)
