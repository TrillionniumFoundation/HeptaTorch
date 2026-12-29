"""Execute the frozen structural-only SGD adapter controls under their bounded diagnostic resource."""
import hashlib,json,os,resource,signal,stat,sys
from pathlib import Path
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pairs(rows):
 out={}
 for key,value in rows:
  need(key not in out,"unique request key");out[key]=value
 return out
def read(row):
 path=Path(row["path"]);need(path.is_absolute(),"absolute fixed input")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary unique fixed input")
  blocks=[]
  while True:
   block=os.read(fd,65536)
   if not block:break
   blocks.append(block)
  raw=b"".join(blocks);b=os.fstat(fd)
  need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
  need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole frozen identity")
  need(raw.decode("utf8").encode("utf8")==raw,"whole UTF8 roundtrip")
  return raw
 finally:os.close(fd)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"original isolated unoptimized Python")
q=json.loads(sys.stdin.buffer.read(),object_pairs_hook=pairs)
need(set(q)=={"schema","controller","materialization_report","repository","derived","inverse","output","resource"}and q["schema"]=="r54.c8fd.sgd276.static-controls-request.v1","complete fixed request")
need(q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=536870912),"original bounded diagnostic resource")
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
materialized_raw=read(q["materialization_report"]);materialized=json.loads(materialized_raw,object_pairs_hook=pairs)
need(materialized["status"]=="PASS_TWENTY_THREE_FROZEN_INPUT_FILES_AND_AST_ONLY"and len(materialized["files"])==23 and len(materialized["syntax"])==17,"actual complete frozen inputs")
need(materialized["native_executed"]is False and materialized["model_executed"]is False and materialized["SOURCE_executed"]is False,"materialization-only provenance")
source=read(q["controller"])
need(pin(source)==dict(bytes=18194,sha256="1e975a73d3f45d6ffe58f8b42401f6f013f68ebb0a9ca1962f4a605cfd832baa"),"original frozen structural verifier")
sys.argv=[q["controller"]["path"],"--repository",q["repository"],"--derived",q["derived"],"--inverse",q["inverse"],"--output",q["output"]]
namespace={"__name__":"_sgd276_frozen_static_control","__file__":q["controller"]["path"]}
exec(compile(source,q["controller"]["path"],"exec"),namespace)
result=namespace["main"]()
need(result==0,"actual original static controls returned zero")
need(read(q["controller"])==source and read(q["materialization_report"])==materialized_raw,"complete final control reread")
signal.alarm(0)
