"""Lossless packaging of already-completed original3043 records; no numerical execution."""
import base64,hashlib,importlib.util,json,os,stat,struct,sys,time,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,s):
 if not v:raise AssertionError(s)
def put(p,b,sync=False):
 if not isinstance(b,bytes):b=enc(b)
 with p.open("xb")as f:
  f.write(b);f.flush()
  if sync:os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback "+p.name);return dict(path=str(p),**pin(b))
def read_fixed(e):
 p=Path(e["path"]);need(p.is_absolute()and str(p).startswith("/home/qq/HeptaTorch-work/")and not any(x.is_symlink()for x in(p,*p.parents)),"authorized regular path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input");b=f.read();z=os.fstat(f.fileno())
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable control")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole control identity");return b
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated flags")
 qraw=Path(sys.argv[1]).read_bytes();need(pin(qraw)["sha256"]==sys.argv[2],"fixed inputs")
 q=json.loads(qraw);need(q["schema"]=="r47.original3043.canonical-raw-package-inputs.v1","fixed schema")
 start=time.monotonic();cpu=time.process_time();out=Path(sys.argv[3]);need(not out.exists(),"fresh output");out.mkdir(parents=True)
 rb=read_fixed(q["reader"]);spec=importlib.util.spec_from_file_location("exact_raw_reader",q["reader"]["path"]);v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
 members=q["members"];need(len({e["name"]for e in members})==len(members)and len({e["path"]for e in members})==len(members),"unique original members")
 need(sum(e["name"]=="canonical/REPORT.json"for e in members)==1,"one original main report")
 need(sum(e["name"].startswith("canonical/parallel-tasks/")and e["name"].endswith("/REPORT.json")for e in members)==24,"all original task reports")
 raw_manifest=enc(dict(schema="r47.original3043.canonical-exact-raw-members.v1",members=members))
 co=zlib.compressobj(1);dh=hashlib.sha256();ch=hashlib.sha256();decoded_size=0;compressed_size=0;source_reads={}
 archive_path=out/"ORIGINALS.bin.zlib"
 with archive_path.open("xb")as f:
  def emit(b):
   nonlocal decoded_size,compressed_size
   decoded_size+=len(b);dh.update(b);z=co.compress(b)
   if z:f.write(z);ch.update(z);compressed_size+=len(z)
  emit(v.MAGIC+struct.pack("<Q",len(raw_manifest))+raw_manifest)
  for e in members:
   p=Path(e["path"]);need(p.is_absolute()and str(p).startswith("/home/qq/HeptaTorch-work/")and not any(x.is_symlink()for x in(p,*p.parents)),"authorized input path")
   hh=hashlib.sha256();size=0
   with p.open("rb")as inp:
    a=os.fstat(inp.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==e["bytes"],"input kind/size")
    while True:
     b=inp.read(1048576)
     if not b:break
     size+=len(b);hh.update(b);emit(b)
    z=os.fstat(inp.fileno())
   need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"unchanged complete input")
   need(dict(bytes=size,sha256=hh.hexdigest())=={k:e[k]for k in("bytes","sha256")},"whole original input "+e["name"])
   source_reads[e["name"]]=dict(path=str(p),bytes=size,sha256=hh.hexdigest(),stat_before=dict(device=a.st_dev,inode=a.st_ino,size=a.st_size,mtime_ns=a.st_mtime_ns,ctime_ns=a.st_ctime_ns),unchanged_during_read=True)
  z=co.flush();f.write(z);ch.update(z);compressed_size+=len(z);f.flush();os.fsync(f.fileno())
 meta=dict(codec="zlib",level=1,compressed=dict(bytes=compressed_size,sha256=ch.hexdigest()),decoded=dict(bytes=decoded_size,sha256=dh.hexdigest()),member_manifest=pin(raw_manifest),members=members)
 with archive_path.open("rb")as f:check=v.verify_stream(f,meta)
 need(check["member_count"]==len(members),"complete default reader")
 encoded=base64.b64encode(archive_path.read_bytes());parts=[]
 for n,offset in enumerate(range(0,len(encoded),61440)):
  name="ORIGINALS.part-%04d.b64"%n;b=encoded[offset:offset+61440]+b"\n";pp=put(out/name,b);parts.append(dict(name=name,bytes=pp["bytes"],sha256=pp["sha256"]))
 index=dict(schema="r47.original3043.canonical-raw-transport.v1",archive=meta,parts=parts,qualification=False,scope="complete raw main REPORT/OBS/DIFF and all24 task REPORTs plus fixed classification inputs; large wire/Owner remain referenced by original records")
 ip=put(out/"ARTIFACT_INDEX.json",index,True)
 default_check=v.verify_transport(out/"ARTIFACT_INDEX.json");need(default_check==check,"portable transport reader same complete result")
 vp=put(out/"DEFAULT_READER_REPORT.json",check,True);sp=put(out/"ALL_ORIGINAL_INPUT_READBACK.json",source_reads,True)
 rp=put(out/"REPORT.json",dict(schema="r47.original3043.canonical-priority-raw-package-report.v1",status="PASS_LOSSLESS_COMPLETED_CANONICAL_ORIGINALS",original_native_status="FAIL_PARALLEL_NATIVE_CAST_AUTOGRAD_DIFFERENCES",member_count=len(members),original_bytes=sum(e["bytes"]for e in members),archive=dict(path=str(archive_path),**meta["compressed"]),decoded=meta["decoded"],index=ip,default_reader=vp,input_readback=sp,reader=q["reader"],elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,native_executed=False,compiler_executed=False,Torch_executed=False,comparison_executed=False,qualification=False,large_wire_and_Owner_offline_embedded=False),True)
 hp=put(out/"HANDOFF.json",dict(status="PASS_LOSSLESS_COMPLETED_CANONICAL_ORIGINALS",report=rp,index=ip,default_reader=vp,input_readback=sp,archive=dict(path=str(archive_path),**meta["compressed"]),decoded=meta["decoded"]),True)
 print(json.dumps(dict(status="PASS_LOSSLESS_COMPLETED_CANONICAL_ORIGINALS",report=rp,handoff=hp,member_count=len(members),original_bytes=sum(e["bytes"]for e in members),compressed=meta["compressed"],decoded=meta["decoded"],parts=len(parts),elapsed_seconds=time.monotonic()-start),sort_keys=True),flush=True)
if __name__=="__main__":main()
