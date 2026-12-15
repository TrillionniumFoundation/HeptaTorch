import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path("/data/heptatorch-1b03-owned-sgd2191-publication-v1")
ARCHIVE=Path("/data/heptatorch-1b03-owned-sgd2191-complete-archive-v1")
WORK=Path("/data/heptatorch-1b03-owned-sgd2191-v1")
REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
BRANCH="codex/hia-owned-sgd2191-complete-20261214"
payload=json.loads(sys.stdin.buffer.read());os.umask(0o077)
def need(v,m):
 if not v:raise AssertionError(m)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary exact publication input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable publication input")
 return b
def ident(p):
 b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def dump(p,v):
 with Path(p).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def unpack(v):
 if isinstance(v,dict)and v.get("status")=="fulfilled":return unpack(v["value"])
 if isinstance(v,dict)and v.get("structuredContent")is not None:return v["structuredContent"]
 if isinstance(v,dict)and isinstance(v.get("content"),list):return json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text"))
 return v
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated exact publisher coordinator")
for role,job in(("native","1a27980c9f2-10ced-1d462"),("archive","1a27992b9a0-10ced-1d557")):
 a,s=unpack(payload[role+"_authority"]),unpack(payload[role+"_streams"])
 need(a["job_id"]==s["job_id"]==job and a["state"]=="succeeded"and a["exit_code"]==0
      and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]
      and not a["cancelled"]and not a["timed_out"],"complete actual "+role)
 for channel in("stdout","stderr"):
  r=s[channel];need(r["offset"]==r["next_offset"]==r["size"]==0 and r["eof"]and r["text"]==r["bytes_hex"]=="","whole actual quiet "+role)
receipt_path=ARCHIVE/"archive-readback.json";receipt=json.loads(read(receipt_path))
need(ident(receipt_path)["sha256"]=="6ab504cfb667a123882665d7fa98818f5f3c54406e46c1b74c54130028717c31","fixed entire archive receipt")
need(receipt["status"]=="PASS_COMPLETE_OWNED_SGD21_ALL42_WORKERS_RAW_ARCHIVE_BYTE_REPLAY"
     and receipt["regular_files"]==6093 and receipt["members"]==6567 and receipt["original_file_bytes"]==782490857,"full actual raw archive")
need(receipt["archive"]["bytes"]==87605936 and receipt["archive"]["sha256"]=="25f3a54b258820ca8355487c182349fadd5ba6017aa84fc078338bd59123a144","whole frozen archive")
need(len(receipt["upload_parts"])==2 and [p["bytes"]for p in receipt["upload_parts"]]==[67108864,20497072],"two complete upload parts")
publisher=ROOT/"source/publish.py"
need(ident(publisher)["sha256"]=="61f36b1e9ceaaa89405911101a61cee24d23e620ea163022c22564a3700b097c","entire frozen publisher")
control=ROOT/"native-control";control.mkdir(exist_ok=False)
for fd,name in((1,"stdout"),(2,"stderr")):
 f=os.open(str(control/name),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.dup2(f,fd);os.close(f)
dump(control/"payload.json",payload);(control/"bootstrap.py").write_text(payload["source"])
authorities=ROOT/"native-authorities";authorities.mkdir(exist_ok=False)
for role in("native","archive"):
 for kind in("authority","streams"):dump(authorities/(role+"-"+kind+".json"),payload[role+"_"+kind])
intent=dict(schema="heptatorch.owned-sgd2191.complete-raw-publication-intent.v1",
 archive=receipt["archive"],upload_parts=receipt["upload_parts"],manifest=receipt["manifest"],
 regular_files=6093,members=6567,original_file_bytes=782490857,all_original21_and42_workers_passed=True,
 raw_publication_pending=True,initial_parent=payload["parent"],branch=BRANCH)
dump(authorities/"publication-intent.json",intent)
extra=[("manifest.json",ARCHIVE/"manifest.json"),("archive-readback.json",receipt_path),
       ("COMPRESSED_SHA256SUMS",ARCHIVE/"COMPRESSED_SHA256SUMS"),
       ("outer-report.json",WORK/"execution/native/report.json"),("original-report.json",WORK/"native/report.json"),
       ("complete42-worker-receipts.json",WORK/"execution/native/complete42-worker-receipts.json")]
extra.extend((p.name,p)for p in sorted(authorities.iterdir()))
batches=[]
for part in receipt["upload_parts"]:
 p=Path(part["path"]);pin=ident(p);need(all(pin[k]==part[k]for k in("bytes","sha256")),"whole exact archive part")
 selected=[(p.name,p)]+(extra if part["index"]==0 else [])
 files=[dict(path="evidence/owned-sgd2191-complete/native/"+name,source=str(q),**ident(q))for name,q in selected]
 need(sum(x["bytes"]for x in files)<80000000,"bounded complete explicit publication batch")
 manifest=ROOT/("native-part%04d-manifest.json"%part["index"])
 dump(manifest,dict(schema="heptatorch.owned-sgd2191.complete-raw-publication-batch.v1",files=files,archive_part=part["index"],all_parts=2))
 batches.append(dict(index=part["index"],manifest=manifest,files=files))
result=dict(schema="heptatorch.owned-sgd2191.complete-raw-publication.v1",status="RUNNING",initial_parent=payload["parent"],
 branch=BRANCH,archive=receipt["archive"],batches=[],native_source_unchanged=True)
parent=payload["parent"]
try:
 for batch in batches:
  index=batch["index"];out=ROOT/("native-part%04d-upload"%index)
  argv=["/usr/bin/python3.12","-I","-S","-B",str(publisher),"--repository",str(REPO),"--manifest",str(batch["manifest"]),
        "--output",str(out),"--objects",str(ROOT/"objects"),"--parent",parent,"--branch",BRANCH,
        "--message","evidence: preserve complete owned SGD2191 native raw archive part %d of 2"%(index+1)]
  process=dict(argv=argv,started=False,exit_code=None,stdout_EOF=False,stderr_EOF=False,timed_out=False,
               inherited_normal_operator_environment=True,original_test_supervisor_used=False)
  start=time.monotonic();stdout=stderr=b""
  try:
   # Publication inherits the ordinary authorized operator environment. No native
   # or private-oracle supervisor wraps Git or changes authentication state.
   r=subprocess.run(argv,capture_output=True,timeout=3600,check=False)
   stdout,stderr=r.stdout,r.stderr;process.update(started=True,exit_code=r.returncode,stdout_EOF=True,stderr_EOF=True)
  except subprocess.TimeoutExpired as error:
   stdout,stderr=error.stdout or b"",error.stderr or b""
   process.update(started=True,timed_out=True,error=repr(error));raise
  finally:
   for channel,raw in(("stdout",stdout),("stderr",stderr)):
    (control/("part%04d.publisher."%index+channel)).write_bytes(raw)
    process[channel]=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
   process["elapsed_seconds"]=time.monotonic()-start
   dump(control/("part%04d-process.json"%index),process)
  need(process["exit_code"]==0,"preserve exact prepared commit/lease; reconcile remote before any retry")
  report=json.loads(read(out/"report.json"))
  need(report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and report["parent"]==parent
       and report["remote_readback"]==report["commit"]and report["shared_worktree_not_modified"],"complete actual exact publication")
  need(report["files"]==batch["files"]and all(ident(Path(x["source"]))=={k:x[k]for k in("bytes","sha256","git_blob_sha1")}for x in batch["files"]),"all original evidence unchanged")
  parent=report["commit"];result["batches"].append(dict(index=index,commit=parent,tree=report["tree"],parent=report["parent"],
       report=ident(out/"report.json"),manifest=ident(batch["manifest"]),files=len(batch["files"]),bytes=sum(x["bytes"]for x in batch["files"])))
  dump(control/("part%04d-complete.json"%index),result["batches"][-1])
 result.update(status="PASS_BOTH_EXACT_NATIVE_RAW_PARTS_PUSHED_AND_READ_BACK",final_commit=parent,
               entire_archive_publication_complete=True,raw_qualification_claimed_by_publisher=False)
except BaseException as error:
 result.update(status="FAIL_OR_INDETERMINATE_RAW_PUBLICATION",error_type=type(error).__name__,error=str(error));raise
finally:dump(control/"report.json",result)
print(json.dumps(result,sort_keys=True))
