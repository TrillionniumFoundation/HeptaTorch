import hashlib,json,os,pathlib,resource,signal,stat,time
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path
root=P("/home/qq/HeptaTorch-work/r47-getw25-component-apply-numeric-v1");out=root/"timeout-diagnostic-v1";out.mkdir(exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
start=time.monotonic();rows=[]
for p in sorted((root/"proposal-v1").rglob("*")):
 assert not p.is_symlink();s=p.lstat();assert stat.S_ISDIR(s.st_mode)or stat.S_ISREG(s.st_mode)
 if p.is_file():
  with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
  assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
  rows.append({"path":str(p),"relative":p.relative_to(root/"proposal-v1").as_posix(),**pin(b),"inode":s.st_ino,"mtime_ns":s.st_mtime_ns,"ctime_ns":s.st_ctime_ns})
a=(root/"actual-component-v1/ACTUAL.json").read_bytes();v=json.loads(a)
assert v["exit_code"]==-9 and v["timed_out"]is True and v["output_complete"]is True
r={"schema":"r47.getw25.component-timeout-output-census.v1","status":"PASS_READONLY_FAILURE_CENSUS","elapsed_seconds":time.monotonic()-start,"original_actual":pin(a),"actual_whole_utf8":a.decode(),"files":rows,"files_count":len(rows),"total_bytes":sum(x["bytes"]for x in rows),"first_mtime_ns":min([x["mtime_ns"]for x in rows],default=None),"last_mtime_ns":max([x["mtime_ns"]for x in rows],default=None),"output_modified":False,"component_reexecuted":False,"native_executed":False}
b=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode();p=out/"REPORT.json"
with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==b
print(json.dumps({"report":{"path":str(p),**pin(b)},"count":len(rows),"total_bytes":r["total_bytes"],"last":rows[-3:]},sort_keys=True))
