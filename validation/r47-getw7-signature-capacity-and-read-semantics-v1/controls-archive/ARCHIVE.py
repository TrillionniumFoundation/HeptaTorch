import sys,json,pathlib,hashlib,zlib,base64,os,stat,time,resource,signal
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path;q=json.loads(sys.argv[1]);d=P(q["output"]);d.mkdir(exist_ok=False);t=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(n,b):
 with(d/n).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert(d/n).read_bytes()==b;return dict(path=str(d/n),**pin(b))
rows={}
for n,e in q["files"].items():
 p=P(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 assert all(getattr(st,k)==getattr(z,k)==getattr(p.stat(),k)for k in keys)and pin(b)=={k:e[k]for k in("bytes","sha256")}
 packed=zlib.compress(b,9);de=zlib.decompressobj();back=de.decompress(packed)+de.flush();assert back==b and de.eof and not de.unused_data and not de.unconsumed_tail
 enc=base64.b64encode(packed)+b"\n";rows[n]=dict(original=e,compressed=pin(packed),transport=write(n+".zlib.b64",enc),physical={k:getattr(z,k)for k in keys})
control=write("ARCHIVE.py",sys.argv[2].encode());inputs=write("INPUTS.json",sys.argv[1].encode())
R=dict(schema="r47.getw7.lossless-model-controls-archive.v1",status="PASS_EXACT_ORIGINAL_BYTES_ARCHIVE",files=rows,controller=control,inputs=inputs,model_reexecuted=False,native_executed=False,elapsed_seconds=time.monotonic()-t)
raw=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();report=write("REPORT.json",raw);print(json.dumps(dict(status=R["status"],report=report,files=rows),sort_keys=True),flush=True)
