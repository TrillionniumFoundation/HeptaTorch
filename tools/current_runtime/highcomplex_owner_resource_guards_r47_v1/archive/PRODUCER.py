"""Archive three existing proofs by exact compressed/decoded identity. No model executes."""
import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(45)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path,expected):
 p=Path(path);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 t=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:expected[k]for k in("bytes","sha256")};return b
assert len(sys.argv)==3 and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
qraw=Path(sys.argv[1]).read_bytes();assert pin(qraw)["sha256"]==sys.argv[2];Q=json.loads(qraw)
assert Q["schema"]=="r47.owner-guards.proof-archive-inputs.v1"
out=Path(Q["output"]);assert out.is_absolute()and not out.exists();out.mkdir()
def write(name,raw):
 p=out/name
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==raw;return dict(path=name,**pin(raw))
start=time.monotonic();cpu=time.process_time()
I=dict(schema="r47.owner-guards.complete-proof-archive.v1",scope="Exact transport of pre-existing actual proofs; no HIA/model/SOURCE/native execution.",inputs=Q["files"],members={},limits_actual=dict(cpu=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space=list(resource.getrlimit(resource.RLIMIT_AS)),alarm_seconds=45))
for name,e in Q["files"].items():
 packed=read(e["file"]["path"],e["file"]);d=zlib.decompressobj();decoded=d.decompress(packed)+d.flush()
 assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==e["decoded"]
 rows=[];parts=[]
 for index,start_at in enumerate(range(0,len(packed),196608)):
  chunk=packed[start_at:start_at+196608];encoded=base64.b64encode(chunk)+b"\n";name_part=name+"-"+str(index).zfill(4)+".b64"
  assert base64.b64decode(encoded[:-1],validate=True)==chunk
  row=write(name_part,encoded);row.update(offset=start_at,decoded=pin(chunk));rows.append(row);parts.append(chunk)
 assert b"".join(parts)==packed and read(e["file"]["path"],e["file"])==packed
 I["members"][name]=dict(original=e,encoding="strict-base64-chunks-of-original-zlib",parts=rows,complete_decoded_pin_verified=True)
I["elapsed_seconds"]=time.monotonic()-start;I["CPU_seconds"]=time.process_time()-cpu
I["model_executed"]=False;I["SOURCE_executed"]=False;I["native_executed"]=False
ip=write("INDEX.json",enc(I));print("COMPLETE_PROOF_ARCHIVE="+json.dumps(dict(status="PASS_EXISTING_PROOF_TRANSPORT_ONLY",index=dict(path=str(out/"INDEX.json"),bytes=ip["bytes"],sha256=ip["sha256"]),members=len(I["members"]),parts=sum(len(x["parts"])for x in I["members"].values()),elapsed_seconds=I["elapsed_seconds"],CPU_seconds=I["CPU_seconds"]),sort_keys=True),flush=True)
