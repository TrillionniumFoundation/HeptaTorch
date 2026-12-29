"""Materialize the exact c8fd Query67 controls; AST and bytes only."""
import argparse,ast,base64,hashlib,json,os,resource,signal,stat,time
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
def main():
 p=argparse.ArgumentParser();p.add_argument("--bundle",required=True);p.add_argument("--bundle-sha256",required=True);a=p.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(5,5));signal.alarm(30);started=time.monotonic();cpu=time.process_time()
 first=Path(a.bundle).read_bytes();need(hashlib.sha256(first).hexdigest()==a.bundle_sha256,"exact complete bundle")
 source=dict(path=str(Path(a.bundle)),**pin(first));raw,stamp=read(source);need(raw==first,"whole stable bundle")
 q=parse(raw);need(q["schema"]=="r54.c8fd.current-query67.complete-controls-materialization-bundle.v1","schema")
 root=Path(q["root"]);need(str(root)=="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-query67-current-controls-v1" and not root.exists(),"fixed create-only controls root");root.mkdir()
 need(q["model_executed"]is False and q["SOURCE_qualification"]is None,"no model qualification")
 files=[];seen=set();asts=[]
 for entry in q["files"]:
  name=entry["name"];need(type(name)is str and Path(name).name==name and name not in(".","..")and name not in seen,"unique flat artifact name");seen.add(name)
  need(entry["path"]==str(root/name),"exact target path")
  body=entry["utf8"].encode()if entry["encoding"]=="utf-8"else base64.b64decode(entry["data_base64"],validate=True)
  need(pin(body)=={k:entry[k]for k in("bytes","sha256")},"complete asset bytes")
  if name.endswith(".py"):ast.parse(body,filename=entry["path"]);asts.append(name)
  row=put(root/name,body);files.append(dict(role=entry["role"],row=row))
 need(len(files)==q["file_count"]==19 and sorted(p.name for p in root.iterdir())==sorted(seen),"complete19 controls")
 manifest=put(root/"CONTROL_MANIFEST.json",enc(dict(schema="r54.c8fd.current-query67.controls-manifest.v1",bundle=source,files=files,AST_checked=asts,model_executed=False,SOURCE_qualification=None)))
 for record in files:read(record["row"])
 need(read(source)[1]==stamp,"complete bundle unchanged after writes")
 report=dict(schema="r54.c8fd.query67.materialization-report.v1",status="PASS_COMPLETE19_CONTROLS_AND_AST_ONLY",source=source,files=files,manifest=manifest,all_complete_readbacks=True,AST_checked=asts,model_executed=False,native_executed=False,SOURCE_qualification=None,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 row=put(root/"MATERIALIZATION_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=row,files=len(files))));signal.alarm(0);return 0
if __name__=="__main__":raise SystemExit(main())
