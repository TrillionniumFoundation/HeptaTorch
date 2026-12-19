import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
SOURCE=Path("/tmp/HeptaTorch-adam-f64-core3708-public16-consumers-H-v1/sources/f32")
NATIVE=Path("/tmp/HeptaTorch-adam-f64-core3708-original-f32-public16-native-H-v3/native-sampled-v1")
OUTPUT=Path("/tmp/HeptaTorch-adam-f64-core3708-original-f32-public16-native-H-v3/strict-original-reference-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,want,mode=None):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,"complete ordinary original input")
 if mode is not None:need(stat.S_IMODE(a.st_mode)==mode,"unchanged declared source mode")
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and pin(raw)==want,"entire fixed stable input")
 return raw
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated unchanged complete pure reader")
index=json.loads(read(SOURCE/"source-manifest.json",{"bytes":28386,"sha256":"58bad63ab74b7b566e9aad5029e0914f48b28783baed97140233dc9e82dd079f"},0o644))
need({p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob("*") if p.is_file()}==set(index["files"])|{"source-manifest.json"},"entire frozen172 consumer population")
for name,want in index["files"].items():read(SOURCE/name,want,0o644)
read(SOURCE/"compare.py",{"bytes":58629,"sha256":"bd93bd2530ec5dfa04f8d53018250c5c5773ba4a2f21c57676b4e465f8c181ba"},0o644)
outer=json.loads(read(NATIVE/"report.json",{"bytes":9000,"sha256":"8d48f30cce65f8b96cf7f3bb00cc9a926fa38def463d78be64eba65b9fb8aac6"}))
need(outer["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and outer["cases"]==16 and outer["cycles"]==128 and outer["snapshots"]==3104 and outer["frames"]==12512 and outer["process"]["exit_code"]==0 and outer["process"]["timeout_seconds"]==1200,"same actual complete native16 terminal")
need(not OUTPUT.exists() and not OUTPUT.is_symlink(),"new independent strict output only")
argv=["/usr/bin/python3","-I","-S","-B",str(SOURCE/"compare.py"),"--source",str(SOURCE),"--native",str(NATIVE),"--reference","/tmp/HeptaTorch-adam-default-step3695-public16-H-v2/reference-observed-v2","--manifest-sha256","58bad63ab74b7b566e9aad5029e0914f48b28783baed97140233dc9e82dd079f","--output",str(OUTPUT)]
os.execv("/usr/bin/python3",argv)
