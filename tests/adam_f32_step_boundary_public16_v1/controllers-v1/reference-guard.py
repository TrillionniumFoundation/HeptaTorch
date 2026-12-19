import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
ROOT=Path("/tmp/HeptaTorch-adam-f32-step-boundary-reference16-source-H-v1")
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
source_index={"bytes":15028,"sha256":"bdf6ddd4854b025f1932746610a75db190f40b73dabc400522758907b8fd2498"}
index=json.loads(read(package/"source-index.json",source_index))
need({p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file()}==set(index["files"])|{"source-index.json"},"exact frozen84 source population")
for name,want in index["files"].items():read(package/name,want)
gate=json.loads(read(ROOT/"source-gate/report.json",{"bytes":158210,"sha256":"35747ffce5d7a1dfd5d703be064b4b7e1eb89098f2e670103b8f633f1d53b0e1"}))
need(gate["status"]=="PASS_ADAM_F32_STEP_BOUNDARY_REFERENCE_SOURCE_ONLY" and gate["source_manifest"]==source_index and gate["files"]==84 and gate["cases"]==16 and gate["cycles"]==128 and gate["planned_snapshots"]==3168 and not gate["Torch_executed"] and not gate["native_executed"],"complete actual original source-only gate")
output=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/adam-f32-step-boundary-public16-reference-v1");need(not output.exists() and not output.is_symlink(),"independent new reference output only")
argv=[sys.executable,"-I","-S","-B"]+["/tmp/HeptaTorch-adam-f32-step-boundary-reference16-source-H-v1/reference/run.py","--environment","/data/heptatorch-fixed215-r33-gh-transport-v4/nd192-reference-generation3-v1/environment-v1/environment.json","--environment-sha256","b239fe224759fa0ebd8c2974e856ef0810df6f146a3af00b0aaee3310265d241","--source-manifest-sha256","bdf6ddd4854b025f1932746610a75db190f40b73dabc400522758907b8fd2498","--output","/data/heptatorch-fixed215-r33-gh-transport-v4/adam-f32-step-boundary-public16-reference-v1"]
os.execv(sys.executable,argv)
