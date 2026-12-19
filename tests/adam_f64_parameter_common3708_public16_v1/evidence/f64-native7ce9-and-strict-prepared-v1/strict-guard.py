import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o022)
SOURCE=Path("/tmp/HeptaTorch-adam-f64-core3708-public16-consumers-H-v1/sources/f64")
NATIVE=Path("/tmp/HeptaTorch-adam-f64-core3708-true-f64-public16-native-H-v2/native-sampled-v1")
OUTPUT=Path("/tmp/HeptaTorch-adam-f64-core3708-true-f64-public16-native-H-v2/strict-original-reference-v1")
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
index=json.loads(read(SOURCE/"source-manifest.json",{"bytes":30597,"sha256":"cdbd546807fc38cf0b3c3f7d51a06acb18573adb209ba2015abab4cec6aeaa08"},0o644))
need({p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob("*") if p.is_file()}==set(index["files"])|{"source-manifest.json"},"entire frozen185 consumer population")
for name,want in index["files"].items():read(SOURCE/name,want,0o644)
read(SOURCE/"compare.py",{"bytes":58918,"sha256":"40cc862f9db7d6d3329f22059ea5d4280db2a784874d3f65e744e072f3db0d6c"},0o644)
outer=json.loads(read(NATIVE/"report.json",{"bytes":9163,"sha256":"4eec931929a335117ace3666a4353d3cd94874876a7d8c773db2ed2b8fa028cb"}))
need(outer["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and outer["cases"]==16 and outer["cycles"]==128 and outer["snapshots"]==3104 and outer["frames"]==12512 and outer["process"]["exit_code"]==0 and outer["process"]["timeout_seconds"]==1200,"same actual complete native16 terminal")
need(not OUTPUT.exists() and not OUTPUT.is_symlink(),"new independent strict output only")
argv=["/usr/bin/python3","-I","-S","-B",str(SOURCE/"compare.py"),"--source",str(SOURCE),"--native",str(NATIVE),"--reference","/data/heptatorch-fixed215-r33-gh-transport-v4/adam-true-f64-parameter-public16-reference-v1","--manifest-sha256","cdbd546807fc38cf0b3c3f7d51a06acb18573adb209ba2015abab4cec6aeaa08","--output",str(OUTPUT)]
os.execv("/usr/bin/python3",argv)
