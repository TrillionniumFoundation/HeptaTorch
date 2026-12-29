"""Materialize exact current4470 Adjoint controls without running the model."""
import argparse,ast,base64,copy,hashlib,json,os,resource,signal,stat,time,types,zlib
from pathlib import Path
def need(value,label):
 if not value:raise AssertionError(label)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pairs(items):
 result={}
 for key,value in items:need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def st(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and ".."not in p.parts,"absolute non-traversing input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single regular input")
   chunks=[]
   while True:
    chunk=os.read(fd,1048576)
    if not chunk:break
    chunks.append(chunk)
   raw=b"".join(chunks);after=os.fstat(fd);entry=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   need(st(before)==st(after)==st(entry),"whole nine-field descriptor and directory entry stability")
  finally:os.close(fd)
 finally:os.close(parent)
 need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole input pin: "+str(p))
 return raw,st(before)
def put(path,raw):
 p=Path(path);need(type(raw)is bytes,"output bytes");p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
 try:
  with os.fdopen(fd,"wb",closefd=False)as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 finally:os.close(fd)
 row=dict(path=str(p),**pin(raw));actual,_=read(row);need(actual==raw,"complete output readback");return row
def module(name,raw,path):
 ast.parse(raw,filename=path);m=types.ModuleType(name);m.__file__=path;exec(compile(raw,path,"exec"),m.__dict__);return m
def full_inverse(record):
 before,after=record["before"]["whole_utf8"].encode(),record["after"]["whole_utf8"].encode()
 need(pin(before)=={k:record["before"][k]for k in("bytes","sha256")}and pin(after)=={k:record["after"][k]for k in("bytes","sha256")},"whole inverse endpoints")
 value=before
 for e in record["edits"]:
  old=e.get("before",e.get("before_utf8")).encode();new=e.get("after",e.get("after_utf8")).encode()
  need(pin(value)==e["whole_before"]and value.count(old)==1 and value.index(old)==e["offset"],"complete unique edit before")
  value=value.replace(old,new,1);need(pin(value)==e["whole_after"],"complete edit after")
 need(value==after,"complete forward")
 for e in reversed(record["edits"]):
  old=e.get("before",e.get("before_utf8")).encode();new=e.get("after",e.get("after_utf8")).encode()
  need(pin(value)==e["whole_after"]and value.count(new)==1,"complete unique reverse")
  value=value.replace(new,old,1);need(pin(value)==e["whole_before"],"complete reverse before")
 need(value==before,"whole reverse")
 return before,after
def metadata_inverse(v):
 a,b=v["before"]["whole_utf8"].encode(),v["after"]["whole_utf8"].encode()
 need(pin(a)=={k:v["before"][k]for k in("bytes","sha256")}and pin(b)=={k:v["after"][k]for k in("bytes","sha256")},"whole metadata endpoints")
 left,right=parse(a),parse(b)
 def get(value,path):
  node=value
  for key in path:node=node[int(key)if type(node)is list else key]
  return node
 restored=copy.deepcopy(right)
 need(len(v["allowed_changes"])==len(v["changes"]),"complete metadata edits")
 for allowed,e in zip(v["allowed_changes"],v["changes"]):
  need(allowed.split("/")==e["path"]and get(left,e["path"])==e["before"]and get(right,e["path"])==e["after"],"all exact metadata edit values")
  node=get(restored,e["path"][:-1]);key=e["path"][-1];node[int(key)if type(node)is list else key]=e["before"]
 need(enc(restored)==enc(left),"all other metadata unchanged")
 return a,b
def main():
 p=argparse.ArgumentParser();p.add_argument("--request",required=True);p.add_argument("--request-sha256",required=True);a=p.parse_args()
 clock=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 raw=Path(a.request).read_bytes();need(hashlib.sha256(raw).hexdigest()==a.request_sha256,"request whole pin")
 q=parse(raw);need(q["schema"]=="r54.c8fd.adjoint-materialization.request.v1"and q["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),"fixed pure preparation")
 request_row=dict(path=a.request,**pin(raw));need(read(request_row)[0]==raw,"request whole stable read")
 need(q["controller"]["path"]==__file__,"actual controller");read(q["controller"])
 bundle_raw,_=read(q["bundle"]);bundle=parse(bundle_raw)
 need(bundle["schema"]=="r54.c8fd.adjoint-current-controls.v1"and bundle["output"]==q["output"]and len(bundle["files"])==8 and bundle["full_SOURCE_admission"]is None,"full frozen8 package")
 out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"fresh isolated directory")
 values={}
 for f in bundle["files"]:
  need(f["encoding"]=="utf-8"and f["path"]==str(out/f["name"])and "/"not in f["name"]and f["name"]not in values,"exact unique destination")
  value=f["utf8"].encode();need(pin(value)=={k:f[k]for k in("bytes","sha256")},"whole asset identity");values[f["name"]]=value
 relation=parse(values["WHOLE_CURRENT_RELATION_INVERSE.json"]);before,after=full_inverse(relation)
 need(len(relation["edits"])==6 and after==values["ADJOINT_CURRENT_RELATION.py"]and pin(before)==dict(bytes=29254,sha256="9f86611f6284555934cefd4c3862bb2113eb926929701ea987e81c730224ca70"),"original whole relation and exact6 changes")
 need(before[before.index(b"def normalize("):]==after[after.index(b"def normalize("):],"whole normalizer and all17 negatives unchanged")
 need(pin(values["RUN_CURRENT_ADJOINT.py"])==dict(bytes=11870,sha256="6703c71c66ed2a59292e16b88a8cd53a158cc280d037c4da562b62c06cdbd335"),"whole unchanged original diagnostic")
 for name,target in(("WHOLE_REQUEST_INVERSE.json","REQUEST.json"),("WHOLE_LAUNCH_INVERSE.json","LAUNCH.json")):
  left,right=metadata_inverse(parse(values[name]));need(right==values[target],"whole actual metadata after")
  old,new=parse(left),parse(right)
  if target=="REQUEST.json":
   need(new["resource"]==old["resource"]==dict(cpu_seconds=30,timeout_seconds=60,memory_max_bytes=2147483648,nice=19),"original diagnostic limits")
   need(new["ready"]is True and new["full_SOURCE_admission"]is None and new["full3043_qualification"]is False,"diagnostic-only request")
  else:
   need(new["timeout_seconds"]==old["timeout_seconds"]==60 and new["memory_max_bytes"]==old["memory_max_bytes"]==2147483648 and new["nice"]==old["nice"]==19 and new["env"]==old["env"],"original outer launch limits")
 ast_rows=[]
 for f in bundle["files"]:
  if f["name"].endswith(".py"):
   tree=ast.parse(values[f["name"]],filename=f["path"]);compile(tree,f["path"],"exec");ast_rows.append(dict(name=f["name"],**pin(values[f["name"]])))
 out.mkdir();written={f["name"]:put(f["path"],values[f["name"]])for f in bundle["files"]}
 for name,row in written.items():need(read(row)[0]==values[name],"all8 complete stable final reads")
 for row in(request_row,q["controller"],q["bundle"]):read(row)
 report=dict(schema="r54.c8fd.adjoint-materialization.report.v1",status="PASS_WHOLE_ADJOINT_CONTROLS_MATERIALIZATION_ONLY",controller=q["controller"],request=request_row,bundle=q["bundle"],
  all8_written_and_read=written,AST=ast_rows,whole_relation_inverse_edits=6,complete_request_metadata_inverse=True,complete_launch_metadata_inverse=True,
  original_normalizer_and17_negative_code_unchanged=True,original_diagnostic_whole_bytes_unchanged=True,
  resource=q["resource"],elapsed_ns=int((time.monotonic()-clock)*1e9),cpu_ns=int((time.process_time()-cpu)*1e9),maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  model_executed=False,native_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 rr=put(out/"MATERIALIZATION_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True))
if __name__=="__main__":main()
