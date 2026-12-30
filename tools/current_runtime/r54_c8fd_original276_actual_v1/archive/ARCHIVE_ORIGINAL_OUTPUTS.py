"""Archive complete original276 output without rerunning qualification."""
import gzip,hashlib,io,json,os,resource,signal,stat,sys,tarfile
from pathlib import Path
F=json.loads("{\"source\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-dual-custody-actual-v1\",\"output\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-sgd276-complete-capture-archive-v1\",\"reports\":{\"HANDOFF.json\":{\"bytes\":1900,\"sha256\":\"b9441da4a79ab058a32088849e16436a56c38a41e474a842a75e89af88aab6d7\"},\"REPORT.json\":{\"bytes\":4533,\"sha256\":\"8110c75eaabd530bec7d90dfb8592991f5a886264f35a3ae73e9e2d4644079b9\"},\"qualification/REPORT.json\":{\"bytes\":656654,\"sha256\":\"a5729460279cd4f0b258a05c560b751faf30f7eb6eca3b16722582e981155e4f\"}}}")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def snapshot(s):return tuple(getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
def read(p):
 need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single link");b=f.read();z=os.fstat(f.fileno())
 need(snapshot(a)==snapshot(z)==snapshot(p.lstat()),"stable whole read");return b,snapshot(a)
def names(root):
 rows=[]
 for base,dirs,files in os.walk(root,followlinks=False):
  for n in dirs:need(not Path(base,n).is_symlink(),"no directory links")
  for n in files:rows.append(Path(base,n).relative_to(root).as_posix())
 return sorted(rows)
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b,"new whole output");return dict(path=str(p),**pin(b))
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized archive")
root=Path(F["source"]);out=Path(F["output"]);need(not os.path.lexists(out)and not any(x.is_symlink()for x in(out,*out.parents)),"fresh ordinary output")
before=names(root);data={};rows={}
for n in before:
 b,snap=read(root/n);data[n]=b;rows[n]=dict(**pin(b),snapshot=list(snap))
for n,p in F["reports"].items():need(pin(data[n])==p,"whole fixed report")
q=json.loads(data["qualification/REPORT.json"]);r=json.loads(data["REPORT.json"])
need(q["status"]=="PASS_FINITE_COMPARISON"and r["status"]=="PASS_FINITE_SGD_COMPARISON"and q["native_processes"]==276 and q["native_frame_pairs"]==12892 and len(q["groups"])==6 and all(g["complete_capture"]is True for g in q["groups"]),"original complete endpoint")
out.mkdir(mode=0o700);archive=out/"COMPLETE_ORIGINAL276_OUTPUTS.tar.gz"
with archive.open("xb")as f:
 with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0,compresslevel=6)as gz:
  with tarfile.open(fileobj=gz,mode="w|",format=tarfile.PAX_FORMAT)as tar:
   for n,b in data.items():
    t=tarfile.TarInfo(n);t.size=len(b);t.mode=0o400;t.uid=0;t.gid=0;t.mtime=0;tar.addfile(t,io.BytesIO(b))
 f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
seen=set()
with tarfile.open(archive,"r:gz")as tar:
 for t in tar:
  need(t.isfile()and t.name in data and t.name not in seen,"exact archive member");need(tar.extractfile(t).read()==data[t.name],"full archived bytes");seen.add(t.name)
need(seen==set(before),"all source members")
for n,b in data.items():
 current,snap=read(root/n);need(current==b and list(snap)==rows[n]["snapshot"],"every source unchanged")
need(names(root)==before,"closed unchanged tree")
catalog=put(out/"COMPLETE_MEMBER_CATALOG.json",enc(dict(schema="r54.sgd276.full-output-catalog.v1",source=str(root),files=len(rows),total_bytes=sum(v["bytes"]for v in rows.values()),members=rows)))
ap=dict(path=str(archive),**pin(archive.read_bytes()))
report=dict(schema="r54.sgd276.full-output-archive.v1",status="PASS_COMPLETE_ORIGINAL_OUTPUT_ARCHIVE_ONLY",archive=ap,catalog=catalog,files=len(rows),total_bytes=sum(v["bytes"]for v in rows.values()),original_reports=F["reports"],original_native_processes=276,original_frame_pairs=12892,all_members_whole_verified=True,source_unchanged=True,qualification_rerun=False,native_executed=False,full_optimizer_contract_qualified=False,resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456))
rp=put(out/"REPORT.json",enc(report));fd=os.open(str(out),os.O_RDONLY|os.O_DIRECTORY);os.fsync(fd);os.close(fd);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rp,archive=ap,catalog=catalog),sort_keys=True),flush=True)
