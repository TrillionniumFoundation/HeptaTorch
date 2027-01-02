import base64,hashlib,json,os,resource,signal,sys,time,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));os.nice(max(0,19-os.nice(0)));signal.alarm(15);start=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();return[str(getattr(s,k))for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")]
def read(p,w):
 need(all(not q.is_symlink()for q in(p,*p.parents)),"no symlink");v=physical(p);b=p.read_bytes();need(physical(p)==v and pin(b)==w,"whole fixed unchanged original");return b,v
def save(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full output readback");return dict(path=str(p),content=pin(b))
raw=sys.stdin.buffer.read();q=json.loads(raw);out=Path(q["output"]);need(not out.exists(),"new custody identity");out.mkdir(parents=True);files=[];observed=[]
need(len(q["files"])==20 and sum(x["content"]["bytes"]for x in q["files"])<33554432,"exact bounded census")
for spec in q["files"]:
 p=Path(spec["path"]);b,v=read(p,spec["content"]);z=zlib.compress(b,6);d=zlib.decompressobj();decoded=d.decompress(z)+d.flush();need(decoded==b and d.eof and not d.unused_data and not d.unconsumed_tail,"exact zlib inverse and EOF")
 files.append(dict(name=spec["name"],original_path=str(p),content=pin(b),physical_decimal_strings=v,encoding="zlib+base64",encoded=pin(z),data_base64=base64.b64encode(z).decode()));observed.append((p,spec["content"],v))
for p,w,v in observed:need(read(p,w)[1]==v,"all originals physically unchanged")
carrier=enc(dict(schema=q["schema"],original_file_count=len(files),original_total_bytes=sum(x["content"]["bytes"]for x in files),files=files,physical_values_are_exact_decimal_strings=True,native_or_source_or_VM_executed=False));need(len(carrier)<4194304,"bounded carrier")
transport=save(out/"SOURCE_ORIGINALS.zlib-base64.json",carrier);report=dict(schema=q["schema"],status="PASS_COMPLETE_EXACT_SOURCE_ORIGINALS_TRANSPORT",carrier=transport,files=[{k:v for k,v in f.items()if k!="data_base64"}for f in files],CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU_seconds=10,wall_seconds=15,outer_seconds=20,AS_bytes=268435456,nice=19),no_source_or_native_execution=True);need(report["CPU_seconds"]<10 and report["wall_seconds"]<15,"original preparation limits")
rp=save(out/"REPORT.json",enc(report));save(out/"REQUEST.json",raw);signal.alarm(0);print(json.dumps(dict(status=report["status"],REPORT=rp,carrier=transport,files=len(files),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
