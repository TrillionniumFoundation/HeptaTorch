"""Create only byte-exact frozen control inputs; AST/compile only, never exec their code."""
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


resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
qraw=sys.stdin.buffer.read();q=parse(qraw);code=sys.orig_argv[-1].encode()
need(pin(code)==q["controller"]and q["schema"]=="r54.c8fd.sgd276.static-input-materialization.v1","whole frozen input-only controller")
need(len(q["files"])==23 and len({r["path"]for r in q["files"]})==23,"twenty-three exact distinct files")
out=ordinary(q["output"]);need(not out.exists(),"new exact control preparation result");out.mkdir(parents=True)
import ast
rows=[];syntax=[];all_raw=[]
for item in q["files"]:
 raw=item["whole_utf8"].encode();need(pin(raw)==ident(item),"whole frozen text byte identity")
 target=ordinary(item["path"]);need(target.is_relative_to(Path(q["root"]))and target!=Path(q["root"]),"only exact declared files beneath the isolated input root")
 if target.name.endswith(".py"):ast.parse(raw,filename=str(target));compile(raw,str(target),"exec");syntax.append(dict(path=str(target),**pin(raw)))
 if target.name=="AI_SOURCE_STAGE23_BUNDLE.v2.json":
  bundle=parse(raw);need(len(bundle["files"])==23,"all23 stage files")
  for entry in bundle["files"]:
   data=entry["whole_utf8"].encode();need(pin(data)==ident(entry),"whole staged input text")
   if entry["name"].endswith(".py"):ast.parse(data,filename=entry["path"]);compile(data,entry["path"],"exec");syntax.append(dict(path=entry["path"],**pin(data)))
 if target.exists():need(read(item)==raw,"existing file must have identical complete frozen bytes")
 all_raw.append((item,raw))
for item,raw in all_raw:
 target=Path(item["path"]);created=False
 if target.exists():need(read(item)==raw,"unchanged identical prior file")
 else:
  try:put(target,raw);created=True
  except FileExistsError:need(read(item)==raw,"raced create must be the same complete immutable bytes")
 rows.append(dict(path=str(target),**pin(raw),created_here=created))
for item,raw in all_raw:need(read(item)==raw,"every complete actual file read back and unchanged")
report=put(out/"REPORT.json",dict(schema="r54.c8fd.sgd276.static-input-materialization-result.v1",
 status="PASS_TWENTY_THREE_FROZEN_INPUT_FILES_AND_AST_ONLY",files=rows,syntax=syntax,
 all_original_inputs_and_control_code_unchanged=True,original_stdout_preserved=True,
 SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None,
 resource=dict(cpu_seconds=10,alarm_seconds=30,memory_bytes=268435456)))
put(out/"CONTROLLER.py",code);put(out/"REQUEST.json",qraw)
print(json.dumps(dict(report=report,status="PASS_TWENTY_THREE_FROZEN_INPUT_FILES_AND_AST_ONLY"),sort_keys=True),flush=True)
