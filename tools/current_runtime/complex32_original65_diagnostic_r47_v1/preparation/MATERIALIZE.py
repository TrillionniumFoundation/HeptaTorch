import ast,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
start=time.monotonic();qr=sys.stdin.buffer.read();Q=json.loads(qr);C=Path(Q["directory"]);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False)
def checkpath(p):assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
def read(p):
 checkpath(p)
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return b
def write(p,b):
 checkpath(p);p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert read(p)==b;return False
 with p.open("xb")as f:f.write(b);f.flush()
 assert read(p)==b;return True
files={n:r["whole_utf8"].encode()for n,r in Q["files"].items()};created=[];reused=[]
for n,b in files.items():
 p=Path(n);assert str(p)==n and not p.is_absolute()and".."not in p.parts
 assert pin(b)==Q["files"][n]["pin"]
 (created if write(C/p,b)else reused).append(n)
 if n.endswith(".py"):compile(b,str(C/p),"exec");ast.parse(b)
manifest=json.loads(files["CONTROL_MANIFEST.json"]);assert set(manifest["files"])==set(files)-{"CONTROL_MANIFEST.json"}
for n,p in manifest["files"].items():assert pin(read(C/n))==p
iv=json.loads(files["WHOLE_BUILD_CONTROLLER_INVERSE.json"]);a=files["DIAGNOSTIC_BUILD.original.py"];b=files["DIAGNOSTIC_BUILD.py"]
assert a.decode()==iv["whole_before_utf8"]and b.decode()==iv["whole_after_utf8"]and pin(a)==iv["before"]and pin(b)==iv["after"]
f=a
for e in iv["edits"]:
 x=e["before_utf8"].encode();y=e["after_utf8"].encode();assert f.count(x)==1;f=f.replace(x,y,1)
assert f==b
for e in reversed(iv["edits"]):
 x=e["after_utf8"].encode();y=e["before_utf8"].encode();assert f.count(x)==1;f=f.replace(x,y,1)
assert f==a
miv=json.loads(files["REQUEST_LAUNCH_INVERSES.json"])
for key,oldn,newn in(("request","BUILD_REQUEST.original.json","BUILD_REQUEST.json"),("launch","LAUNCH.original.json","LAUNCH.json")):
 r=miv[key];old=files[oldn];new=files[newn];assert old.decode()==r["before_utf8"]and new.decode()==r["after_utf8"]and pin(old)==r["before"]and pin(new)==r["after"]
 v=json.loads(old);expected=json.loads(new)
 for e in r["fields"]:
  k=e["key"];assert(k in v)==e["before_present"]and(not e["before_present"]or v[k]==e["before"])
  if e["after_present"]:v[k]=e["after"]
  else:del v[k]
 assert v==expected
 for e in reversed(r["fields"]):
  k=e["key"];assert(k in v)==e["after_present"]and(not e["after_present"]or v[k]==e["after"])
  if e["before_present"]:v[k]=e["before"]
  else:del v[k]
 assert v==json.loads(old)
q=json.loads(files["BUILD_REQUEST.json"]);pq=json.loads(files["PREFLIGHT_REQUEST.json"]);launch=json.loads(files["LAUNCH.json"])
assert pin(b)=={k:q["controller"][k]for k in("bytes","sha256")}and q["controller"]["path"]==str(C/"DIAGNOSTIC_BUILD.py")
assert launch["args"]==["-I","-S","-B","-c",b.decode()]and launch["stdin"]==files["BUILD_REQUEST.json"].decode()and launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["host"]=="ai395"
v=dict(q);v["output"]=pq["output"];assert v==pq and pq["output"]!=q["output"]
projection=json.loads(files["PREFLIGHT_EXACT_PROJECTION.json"]);prefix=b[:projection["prefix_end_utf8_byte"]]
assert pin(prefix)==projection["prefix_before_audit"]and prefix.decode()==projection["full_original_source_prefix_utf8"]and b[len(prefix):].startswith(b" def audit(event,args):")
pr=files["PREFLIGHT.py"];assert pin(pr)==projection["preflight"]
insert=projection["resource_and_no_process_insertion_utf8"].encode();assert pr.count(insert)==1
assert pr.replace(insert,b"",1)==prefix+projection["closing_utf8"].encode()
for n,b in files.items():assert read(C/n)==b
R=dict(schema="r47.complex32-original65-control-materialization.v1",status="PASS_COMPLETE_CONTROLS_AST_AND_ALL_CONTROLLER_REQUEST_PREFIX_INVERSES",controls={n:dict(path=str(C/n),**pin(b))for n,b in files.items()},created=created,reused=reused,controller_edits=len(iv["edits"]),elapsed_seconds=time.monotonic()-start,original65=True,full_SOURCE_admission=None,compiler_executed=False,native_executed=False,budget=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address_space=resource.getrlimit(resource.RLIMIT_AS),wall_alarm_seconds=60,cgroup_claimed=False))
rb=enc(R);write(D/"REQUEST.raw.json",qr);write(D/"REPORT.json",rb)
print(json.dumps(dict(status=R["status"],report=dict(path=str(D/"REPORT.json"),**pin(rb)),elapsed_seconds=R["elapsed_seconds"]),sort_keys=True),flush=True)
