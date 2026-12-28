import hashlib,json,os,pathlib,resource,signal,stat,time,traceback
P=pathlib.Path
QP="/home/qq/HeptaTorch-work/r47-cfg344-current-nine-recovery-v1-REQUEST.json"
QH={"bytes":43975,"sha256":"e27d577c7047d1c7e84af1d6426142fa97747ab67d96771cd98fa3a7d1dcc374","git_blob_sha1":"2b23dd19f6d01a7995474c1346aae186c5957988"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
def phys(s):return {"device":s.st_dev,"inode":s.st_ino,"bytes":s.st_size,"mode":s.st_mode,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns,"nlink":s.st_nlink}
def read(e):
 p=P(e["path"]);s=p.lstat();assert stat.S_ISREG(s.st_mode)
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as f:
  assert phys(s)==phys(os.fstat(f.fileno()));b=f.read()
  assert phys(s)==phys(os.fstat(f.fileno()))==phys(p.lstat())
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},e["path"]
 return b,phys(s)
qb,_=read(dict(path=QP,**QH));q=json.loads(qb)
resource.setrlimit(resource.RLIMIT_AS,(536870912,)*2);resource.setrlimit(resource.RLIMIT_CPU,(30,31))
def alarm(sig,frame):raise TimeoutError("exact recovery limit")
signal.signal(signal.SIGALRM,alarm);signal.alarm(60)
start=time.monotonic();out=P(q["output"]);out.mkdir(parents=True,exist_ok=False);created=[];existing=[];sources=[];error=None
try:
 failed,_=read(q["failed_preflight"]);f=json.loads(failed)
 small,_=read(q["failures_file"]);ff=json.loads(small)
 assert f["required_failures"]==ff["required_failures"]and len(ff["required_failures"])==9
 assert [x["entry"]for x in ff["required_failures"]]==[x["target"]for x in q["entries"]]
 ib,ip=read(q["source_index"]);I=json.loads(ib)
 for row in q["entries"]:
  e=row["target"]
  if "source"in row:
   assert row["source"]==I["source82"][row["member"]]
   b,sp=read(row["source"]);sources.append({"entry":row["source"],"physical":sp})
   provenance={"kind":"exact-current-source82-compiler-stdin-copy","source":row["source"],"source_index":q["source_index"],"member":row["member"]}
  else:
   b=row["whole_utf8"].encode()
   assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
   provenance={"kind":"complete-cached-published-control","git_blob_sha1":row["git_blob_sha1"]}
  assert pin(b)=={k:e[k]for k in("bytes","sha256")}
  p=P(e["path"]);p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists():
   b2,s=read(e);assert b2==b;existing.append({"entry":e,"physical":s,"provenance":provenance});continue
  fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  with os.fdopen(fd,"wb")as g:g.write(b);g.flush();os.fsync(g.fileno())
  b2,s=read(e);assert b2==b;created.append({"entry":e,"physical":s,"provenance":provenance})
 for row in q["entries"]:read(row["target"])
 for row in sources:
  b,s=read(row["entry"]);assert s==row["physical"]
 assert read(q["source_index"])==(ib,ip)
except BaseException as e:error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()}
finally:signal.alarm(0)
r={"schema":"r47.cfg344.actual-current-nine-exact-recovery.v1","status":"PASS_EXACT_NINE_CURRENT_INPUT_RECOVERY"if error is None else"FAIL_EXACT_NINE_CURRENT_INPUT_RECOVERY","request":{"path":QP,**pin(qb)},"source_index":q["source_index"],"failed_preflight_preserved":q["failed_preflight"],"created":created,"already_identical":existing,"created_count":len(created),"existing_count":len(existing),"elapsed_seconds":time.monotonic()-start,"error":error,"source_executed":False,"compiler_executed":False,"native_executed":False,"old_physical_stats_reused":False}
b=enc(r);p=out/"REPORT.json"
with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==b
print(json.dumps({"status":r["status"],"created":len(created),"already":len(existing),"error":error,"elapsed_seconds":r["elapsed_seconds"],"report":{"path":str(p),**pin(b)}},sort_keys=True),flush=True)
raise SystemExit(0 if error is None else 1)
