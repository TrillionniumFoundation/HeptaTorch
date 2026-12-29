import os,sys,json,hashlib,time,resource,signal,stat,base64
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(20)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
started=time.monotonic();D=Path("/home/qian-qi/HeptaTorch-work/r47-complex32-c6d8-parent110-transport-parts-numeric-v1")
D.mkdir(mode=0o700,exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def put(name,raw):
 p=D/name
 with p.open("xb")as f:f.write(raw)
 assert p.read_bytes()==raw
 return dict(path=str(p),**pin(raw))
source=Path("/home/qian-qi/HeptaTorch-work/r47-complex32-c6d8-parent110-transport-numeric-v1/ORIGINAL_PARENT110.json.zlib")
fd=os.open(source,os.O_RDONLY|os.O_NOFOLLOW)
try:
 a=os.fstat(fd);assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
 with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read()
 b=os.fstat(fd);assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
finally:os.close(fd)
assert pin(raw)==dict(bytes=7611998,sha256="e3b4933233f6e2aa291bdb48ea3d9a42aa913bdc7d3ed26ed6cebdfcff7149db")
controller=put("SOURCE.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());rows=[]
for i,off in enumerate(range(2097152,len(raw),48000)):
 part=raw[off:off+48000];coded=base64.b64encode(part)+b"\n"
 assert len(coded)<=65536 and base64.b64decode(coded,validate=False)==part
 rows.append(dict(index=i,offset=off,raw=pin(part),encoded=put("part-%03d.b64"%i,coded)))
report=dict(schema="r47.original-parent110.exact-remaining-zlib-b64-parts.v1",status="PASS_EXACT_FIXED_TRANSPORT_BYTES_ONLY",source=dict(path=str(source),**pin(raw)),prior_transferred_bytes=2097152,part_count=len(rows),parts=rows,controller=controller,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time(),budget=dict(cpu_seconds=10,wall_seconds=20,address_space_bytes=536870912),no_per_file_fsync_for_derived_working_transport=True,all_complete_readback=True,SOURCE_executed=False,compiler_executed=False,native_executed=False)
rp=put("REPORT.json",(json.dumps(report,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status=report["status"],report=rp,parts=len(rows),elapsed_seconds=report["elapsed_seconds"])),flush=True)
