import ast,contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o077)
OUT=Path("/data/heptatorch-1b03-add2281-entry-allocation-publication-v1");OUT.mkdir(exist_ok=False)
(OUT/"controller.py").write_text(sys.argv[1]);payload=sys.stdin.buffer.read();(OUT/"authority-input.json").write_bytes(payload);data=json.loads(payload)
ARCH=Path("/data/heptatorch-1b03-add2281-entry-allocation-cas-writer-v1")
def sha(b):return hashlib.sha256(b).hexdigest()
def fact(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();z=p.lstat();assert(a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_mode,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return dict(bytes=len(b),sha256=sha(b))
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
s=json.loads(data["archive_status"]);streams=json.loads(data["archive_streams"])
assert s["job_id"]=="1a27bcb8e97-10ced-1ea6b"and s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]
for name in("stdout","stderr"):
 q=streams[name];assert q["offset"]==0 and q["eof"]and q["size"]==q["next_offset"]==s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]
 assert bytes.fromhex(q["bytes_hex"])==q["text"].encode()
report_raw=(ARCH/"report.json").read_bytes();assert sha(report_raw)=="d48d1e4d6ec12e4ae0402a0fb16f041122ad3fd23cd2029d978cf048193a88c9"
archive_report=json.loads(report_raw)
assert archive_report["status"]=="PASS_COMPLETE_CAS_ARCHIVE_ALL_ORIGINAL_PATH_BYTES_AND_XZ_READBACK"
assert archive_report["original_files"]==7029 and archive_report["original_bytes"]==972601066 and archive_report["missing_inputs"]==[]
assert fact(ARCH/"all-original-paths.tar.xz")==dict(bytes=21696076,sha256="43d5edb5cd3bd5d992f3c43f381408b2c145cffaf3d3f7162506a996bfd17601")
chunks_raw=(ARCH/"chunks.json").read_bytes();assert sha(chunks_raw)=="408ca865c1f120187edc63f12e5c38aac19e77312d586f8d48d5539ce430d987"
chunks=json.loads(chunks_raw);assert len(chunks)==4
original=Path("/home/qian-qi/heptatorch-1b03-forward462-publication-v1/serial-http11-v2/publisher.py").read_bytes()
assert sha(original)=="70be276aab27720a596fe16b978da086b9be85d2d196376b1a24be4053f0c574"
changes=[
 (b'codex/hia-forward462-full-raw-',b'codex/hia-add2281-entry-allocation-full-raw-',1),
 (b'/home/qian-qi/heptatorch-1b03-forward462-publication-v1',b'/data/heptatorch-1b03-add2281-entry-allocation-publication-v1',2),
 (b'evidence/common2019-forward462-complete/',b'evidence/add2281-entry-allocation-complete/',1)]
new=original
for before,after,count in changes:
 assert new.count(before)==count;new=new.replace(before,after)
inverse=new
for before,after,count in reversed(changes):
 assert inverse.count(after)==count;inverse=inverse.replace(after,before)
assert inverse==original;ast.parse(new)
(OUT/"original-publisher.py").write_bytes(original);publisher=OUT/"publisher.py";publisher.write_bytes(new)
save(OUT/"publisher-derivation.json",dict(original_sha256=sha(original),current_sha256=sha(new),changes=[dict(before=b.decode(),after=a.decode(),count=n)for b,a,n in changes],
 complete_original_inverse=True,all_content_index_lease_remote_checks_unchanged=True,original_git_timeout_seconds=1800,original_phase_timeout_seconds=3600))
sup_source=Path("/home/qian-qi/heptatorch-1b03-forward462-publication-v1/concurrent-v1/process.py").read_bytes()
assert sha(sup_source)=="5ec0face333b9ca5659285d2e3c26875352f18355a6ffdcfd3c1b3b2e887025e"
sup=OUT/"process.py";sup.write_bytes(sup_source)
spec=importlib.util.spec_from_file_location("add2281_original_transport_supervisor",sup);process=importlib.util.module_from_spec(spec);exec(compile(sup_source,str(sup),"exec"),process.__dict__)
prefix="evidence/add2281-entry-allocation-complete/"
phases=[];expected=[];rejoined=hashlib.sha256();total=0
for i,c in enumerate(chunks):
 b=Path(c["path"]).read_bytes()
 assert len(b)==c["bytes"]and sha(b)==c["sha256"]and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==c["git_blob_sha1"]
 rejoined.update(b);total+=len(b)
 row=dict(path=prefix+"transport6/complete.tar.xz.part-%03d"%i,source=c["path"],bytes=c["bytes"],sha256=c["sha256"],git_blob_sha1=c["git_blob_sha1"])
 manifest=OUT/("phase-%02d.json"%i);save(manifest,dict(files=[row]))
 phases.append(dict(phase=i,manifest=str(manifest),files=1,bytes=len(b)));expected.append(row)
assert total==21696076 and rejoined.hexdigest()==archive_report["archive"]["sha256"]
metadata=OUT/"metadata";metadata.mkdir();rows=[];names=set()
for item in data["metadata"]:
 name=Path(item["path"]).name;assert name not in names and name not in("..",".");names.add(name)
 p=metadata/name;p.write_text(item["content"])
 rows.append(dict(path=prefix+"metadata/"+name,source=str(p),**fact(p)))
assert len(rows)==13
for name in("controller.py","authority-input.json","original-publisher.py","publisher.py","publisher-derivation.json","process.py"):
 p=OUT/name;rows.append(dict(path=prefix+"publication-source/"+name,source=str(p),**fact(p)))
manifest=OUT/"phase-04.json";save(manifest,dict(files=rows));expected.extend(rows)
phases.append(dict(phase=4,manifest=str(manifest),files=len(rows),bytes=sum(x["bytes"]for x in rows)))
assert len(expected)==len({x["path"]for x in expected})==23
save(OUT/"plan.json",dict(phases=phases,expected_files=23,total_bytes=sum(x["bytes"]for x in expected),archive_sha256=archive_report["archive"]["sha256"]))
parent="d855592510799cda8f28d59e9c466d474b167d27";branch="codex/hia-add2281-entry-allocation-full-raw-20261215-v1"
report=dict(status="RUNNING",phases=[],staged=[],archive_sha256=archive_report["archive"]["sha256"],full_pytorch_rewrite_complete=False,whole_remote_bytes_readback_complete=False)
save(OUT/"report.json",report)
lockpath=Path("/data/heptatorch-1b03-publication-http11.lock")
lockfd=os.open(lockpath,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600);ls=os.fstat(lockfd)
assert stat.S_ISREG(ls.st_mode)and ls.st_nlink==1 and ls.st_size==0 and stat.S_IMODE(ls.st_mode)==0o600
try:
 for i,item in enumerate(phases):
  assert os.statvfs(OUT).f_bavail*os.statvfs(OUT).f_frsize>=8<<30
  d=OUT/("phase-%02d"%i);d.mkdir()
  argv=[sys.executable,"-I","-S","-B",str(publisher),"--repository","/home/qian-qi/heptatorch-1b03-run/repo","--manifest",item["manifest"],
   "--output",str(d/"git"),"--objects",str(OUT/"objects"),"--parent",parent,"--branch",branch,"--message","Publish complete Add2281 entry-allocation raw archive phase %02d"%i]
  if i==0:argv.append("--create-branch")
  save(d/"request.json",dict(argv=argv,phase_budget_seconds=3600,coordinated_push_lock=str(lockpath)))
  fcntl.flock(lockfd,fcntl.LOCK_EX)
  try:
   assert lockpath.stat().st_dev==ls.st_dev and lockpath.stat().st_ino==ls.st_ino and os.fstat(lockfd).st_nlink==1
   with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
    receipt=process.execute(argv,d,3600,cwd="/home/qian-qi/heptatorch-1b03-run/repo",mirror_stderr=False)
  finally:fcntl.flock(lockfd,fcntl.LOCK_UN)
  for channel in("stdout","stderr"):
   b=(d/("runner."+channel)).read_bytes();assert len(b)==receipt[channel+"_bytes"]and sha(b)==receipt[channel+"_sha256"]
  assert receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt.get("timed_out")and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]
  r=json.loads((d/"git/report.json").read_bytes())
  assert r["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and r["parent"]==parent and r["branch"]==branch and r["remote_readback"]==r["commit"]
  assert len(r["staged"])==item["files"]and sum(x["bytes"]for x in r["staged"])==item["bytes"]
  parent=r["commit"];report["staged"].extend(r["staged"])
  report["phases"].append(dict(phase=i,commit=parent,report=str(d/"git/report.json"),report_identity=fact(d/"git/report.json")))
  report["head"]=parent;save(OUT/"report.json",report)
  print(json.dumps(dict(phase=i,status="PUSHED_COMPLETE_ORIGINAL_ARCHIVE_PART",commit=parent)),flush=True)
 got={x["path"]:x for x in report["staged"]}
 assert len(got)==len(report["staged"])==len(expected)==23 and len(report["phases"])==5
 for item in expected:
  actual=got[item["path"]];assert all(actual[k]==item[k]for k in("path","source","bytes","sha256"))
  assert fact(item["source"])=={k:item[k]for k in("bytes","sha256")}
 assert (ARCH/"report.json").read_bytes()==report_raw and (ARCH/"chunks.json").read_bytes()==chunks_raw
 assert publisher.read_bytes()==new and sup.read_bytes()==sup_source
 save(OUT/"complete-staged.json",sorted(report["staged"],key=lambda x:x["path"]))
 report.update(status="PASS_ALL_COMPLETE_ADD2281_ALLOCATION_ARCHIVE_FILES_PUSHED",complete_staged=fact(OUT/"complete-staged.json"),files=23,bytes=sum(x["bytes"]for x in expected))
except BaseException as ex:
 report.update(status="FAIL_PARTIAL_PUBLICATION_RETAINED",error_type=type(ex).__name__,error=str(ex),traceback=traceback.format_exc());raise
finally:save(OUT/"report.json",report);os.close(lockfd)
print(json.dumps({k:report[k]for k in("status","head","files","bytes")}),flush=True)
