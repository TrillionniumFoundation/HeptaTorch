#!/usr/bin/env python3
"""Restore the five exact compiler/linker/header inputs; execute none."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,time,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(raw):
 def pairs(items):
  r={}
  for k,v in items:need(k not in r,"duplicate JSON key");r[k]=v
  return r
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError("nonfinite JSON")))
def physical(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def clean(p):
 p=Path(os.path.abspath(p));need(not any(q.is_symlink() for q in (p,*p.parents)),"ordinary path");return p
def whole(p,w=None,cap=67108864):
 p=clean(p);s=p.lstat()
 need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and 0<=s.st_size<=cap,"bounded ordinary input")
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
 with os.fdopen(fd,"rb") as f:
  need(physical(s)==physical(os.fstat(f.fileno())),"same opened input")
  b=f.read(s.st_size+1);need(len(b)==s.st_size and f.read(1)==b"","whole input EOF")
  need(physical(s)==physical(os.fstat(f.fileno()))==physical(p.lstat()),"stable input through EOF")
 h=pin(b)
 if w:
  for k in ("bytes","sha256","git_blob_sha"):
   if k in w:need(h[k]==w[k],"whole fixed identity "+k)
 return b,{"path":str(p),**h,"physical":physical(s)}
def relative(root,n):
 need(type(n) is str,"string role");p=PurePosixPath(n)
 need(p.as_posix()==n and not p.is_absolute() and all(x not in (".","..","") for x in p.parts) and "\\" not in n and "\0" not in n,"canonical relative role")
 return root.joinpath(*p.parts)
def create(p,b):
 p=clean(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:need(f.write(b)==len(b),"whole create-only write");f.flush();os.fsync(f.fileno())
 q,r=whole(p,pin(b));need(q==b,"whole output inverse");return r
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("capsule","index","output"):ap.add_argument("--"+n,type=Path,required=True)
 ap.add_argument("--index-bytes",type=int,required=True);ap.add_argument("--index-sha256",required=True)
 a=ap.parse_args();start=time.monotonic();cpu=time.process_time()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19,"original restore60CPU90wall512MiB nice19")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("original restore90wall")));signal.alarm(90)
 capsule,index,out=clean(a.capsule),clean(a.index),clean(a.output);out.mkdir(parents=True,exist_ok=False)
 report={"schema":"heptatorch.d5.fixed-five-tools.restore.v1","status":"FAIL","native_or_VM_or_model_executed":False,"runtime_qualified":False}
 try:
  ir,ip=whole(index,{"bytes":a.index_bytes,"sha256":a.index_sha256},1048576);j=parse(ir)
  need(j["schema"]=="heptatorch.d5.fixed-five-tools.capsule.v1" and j["tool_files"]==5 and len(j["files"])==5,"complete five fixed tool and header inputs")
  need(len({r["path"] for r in j["files"]})==5 and len({r["path"] for r in j["parts"]})==len(j["parts"]),"unique roles")
  need(0<j["archive"]["bytes"]<=67108864 and 0<j["decoded_bytes"]<=134217728,"fixed archive and decoded caps")
  encoded=[];inputs=[ip]
  for part in j["parts"]:
   raw,row=whole(relative(capsule,part["path"]),part,1048576);inputs.append(row)
   need(raw.endswith(b"\n") and b"\n" not in raw[:-1],"one complete base64 line")
   block=base64.b64decode(raw[:-1],validate=True);need(pin(block)==part["decoded"],"whole decoded part");encoded.append(block)
  archive=b"".join(encoded);need(pin(archive)==j["archive"],"whole archive identity")
  declared={r["path"]:r for r in j["files"]};restored=[];decoded=0
  with zipfile.ZipFile(io.BytesIO(archive)) as z:
   members=z.infolist()
   need(len(members)==5 and [m.filename for m in members]==[r["path"] for r in j["files"]],"entire ordered source membership")
   for m in members:
    r=declared[m.filename];mode=m.external_attr>>16
    need(not m.is_dir() and stat.S_ISREG(mode) and not (m.flag_bits&1) and m.compress_type==zipfile.ZIP_DEFLATED,"ordinary unencrypted source member")
    need(m.file_size==r["bytes"] and decoded+m.file_size<=j["decoded_bytes"],"fixed member and decoded size")
    raw=z.read(m);need(pin(raw)=={k:r[k] for k in ("bytes","sha256","git_blob_sha")},"whole CRC and fixed member identity")
    p=relative(out,m.filename);create(p,raw);need(r["mode"] in (420,493) and stat.S_IMODE(mode)==r["mode"],"exact tool mode");p.chmod(r["mode"]);restored.append(whole(p,pin(raw))[1]);decoded+=len(raw)
  need(decoded==j["decoded_bytes"],"complete decoded total")
  need(sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())==sorted(declared),"complete restored membership")
  for r in restored:
   _,now=whole(Path(r["path"]),r);need(now==r,"complete restored identity unchanged")
  for r in inputs:
   _,now=whole(Path(r["path"]),r);need(now==r,"complete capsule identity unchanged")
  used=time.process_time()-cpu;elapsed=time.monotonic()-start
  need(used<=60 and elapsed<=90,"original restore budget")
  report.update(status="PASS_FIVE_FIXED_TOOL_AND_HEADER_INPUTS_BYTE_EXACT",index=ip,archive=j["archive"],tool_files=5,decoded_bytes=decoded,inputs=inputs,restored=restored,all_final_inputs_unchanged=True,CPU_seconds=used,wall_seconds=elapsed)
 except BaseException as error:
  report.update(error_type=type(error).__name__,error=str(error),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 finally:
  raw=enc(report);create(out/"RESTORE_REPORT.json",raw);signal.alarm(0)
  print(json.dumps({"status":report["status"],"report":pin(raw)},sort_keys=True),flush=True)
 return 0 if report["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
