"""Package complete pinned original SOURCE inputs without executing models or rewriting input bytes."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(rows):
 value={}
 for k,v in rows:need(k not in value,"duplicate JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and all(x not in(".","..")for x in p.parts),"absolute canonical file")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink in complete path")
 return p
def read(row):
 path=ordinary(row["path"]);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
  need(before.st_size==row["bytes"],"entire input size")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read(row["bytes"]+1)
  after=os.fstat(fd);last=path.lstat()
  need(all(getattr(before,k)==getattr(after,k)==getattr(last,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 finally:os.close(fd)
 need(pin(raw)==ident(row),"whole original bytes "+str(path));return raw
def put(path,raw):
 raw=raw if type(raw)is bytes else enc(raw);path=ordinary(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row)==raw,"complete create-only readback")
 dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 return row

resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict isolated copy preparation")
q=parse(sys.stdin.buffer.read())
need(set(q)=={"schema","controller","files","output"}and q["schema"]=="r47.page-cursor.ai-source-inputs.original-byte-pack.v1","exact pack request")
controller=read(q["controller"]);need(q["controller"]["path"]==str(Path(__file__).absolute()),"actual complete pack controller")
rows=q["files"];need(type(rows)is list and len(rows)==237 and sum(r["bytes"]for r in rows)==36168766,"fixed complete237 inputs")
need(len({r["path"]for r in rows})==len(rows)and all(set(r)=={"path","bytes","sha256"}and r["path"].startswith("/home/qian-qi/HeptaTorch-work/")for r in rows),"all unique explicit original desktop rows")
out=ordinary(q["output"]);need(not out.exists(),"new transport directory only");out.mkdir(parents=True,exist_ok=False)
wall=time.monotonic_ns();cpu=time.process_time_ns();result=dict(schema="r47.page-cursor.ai-source-inputs.original-byte-pack-result.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
try:
 offset=0;whole=hashlib.sha256();segments=[];compressed_path=out/"PAYLOAD.zlib";compressor=zlib.compressobj(1)
 with compressed_path.open("xb")as f:
  for row in rows:
   raw=read(row);whole.update(raw);segments.append(dict(logical=row,offset=offset,bytes=len(raw)));offset+=len(raw)
   f.write(compressor.compress(raw))
  f.write(compressor.flush());f.flush();os.fsync(f.fileno())
 need(offset==36168766,"whole payload size")
 packed=compressed_path.read_bytes();compressed=dict(path=str(compressed_path),**pin(packed))
 need(read(compressed)==packed,"whole compressed transport readback")
 for row in rows:read(row)
 need(read(q["controller"])==controller,"pack controller unchanged")
 index=put(out/"PAYLOAD_INDEX.json",dict(schema="r47.page-cursor.ai-source-inputs.concatenated-original-bytes.v1",files=segments,uncompressed=dict(bytes=offset,sha256=whole.hexdigest()),compressed=compressed,complete_original_files_reread=True,original_file_bytes_unmodified=True))
 result.update(status="PASS_COMPLETE237_ORIGINAL_BYTES_PACK_ONLY",index=index,compressed=compressed,uncompressed=dict(bytes=offset,sha256=whole.hexdigest()),input_count=len(rows),complete_inputs_reread=True)
except BaseException as error:result.update(status="FAIL_ORIGINAL_INPUT_PACK",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
result.update(controller=q["controller"],resource=dict(cpu_seconds=30,timeout_seconds=60,memory_max_bytes=536870912),elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
report=put(out/"REPORT.json",result);put(out/"REQUEST.json",q);put(out/"CONTROLLER.py",controller)
print(json.dumps(dict(status=result["status"],report=report),sort_keys=True),flush=True)
raise SystemExit(0 if result["status"]=="PASS_COMPLETE237_ORIGINAL_BYTES_PACK_ONLY"else 1)
