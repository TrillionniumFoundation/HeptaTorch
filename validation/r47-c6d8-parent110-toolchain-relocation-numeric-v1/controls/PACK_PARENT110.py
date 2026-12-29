"""Read exactly the declared current 110 members; archive original UTF-8 bytes."""
import hashlib,json,os,pathlib,resource,signal,stat,sys,time,zlib
P=pathlib.Path
Q=json.loads(sys.stdin.read())
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(20)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise AssertionError(m)
def read(q):
 p=P(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable complete input")
 finally:os.close(fd)
 need(pin(b)=={k:q[k]for k in("bytes","sha256")},"whole input pin "+str(p))
 return b
D=P(Q["output"]);D.mkdir(parents=True,exist_ok=False);start=time.monotonic();cpu=time.process_time()
def put(n,b):
 p=D/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback")
 return dict(path=str(p),**pin(b))
put("SOURCE.py",sys.orig_argv[sys.orig_argv.index("-c")+1].encode());put("INPUTS.json",enc(Q))
try:
 ir=read(Q["index"]);I=json.loads(ir);groups={};inventory=[];seen=set()
 for group,count in zip(Q["groups"],Q["group_counts"]):
  need(len(I[group])==count,"exact group count")
  members={}
  for logical,q in sorted(I[group].items()):
   need(q["path"]not in seen,"unique physical parent");seen.add(q["path"])
   raw=read(q);text=raw.decode("utf-8");need(text.encode()==raw,"exact UTF8")
   members[logical]=dict(path=q["path"],**pin(raw),whole_utf8=text);inventory.append(dict(group=group,logical=logical,path=q["path"],**pin(raw)))
  groups[group]=members
 package=dict(schema="r47.complex32.original-c6d8-parent110.transport.v1",index=dict(**Q["index"],whole_utf8=ir.decode()),groups=groups)
 raw=enc(package);packed=zlib.compress(raw,1)
 d=zlib.decompressobj();out=d.decompress(packed,len(raw)+1)
 need(out==raw and d.eof and not d.unused_data and not d.unconsumed_tail,"one whole exact compression stream")
 compressed=put("ORIGINAL_PARENT110.json.zlib",packed)
 report=dict(schema="r47.complex32.parent110-readonly-transport.report.v1",status="PASS_ALL110_ORIGINAL_UTF8_PINS_AND_EXACT_TRANSPORT",index=Q["index"],counts=dict(zip(Q["groups"],Q["group_counts"])),inventory=inventory,archive=dict(compressed=compressed,decoded=pin(raw),compression_level=1),resources=Q["budget"],elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,SOURCE_executed=False,compiler_executed=False,native_executed=False)
 r=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=r,archive=report["archive"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
except BaseException as exc:
 import traceback
 put("FAILURE.json",enc(dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start)))
 raise
