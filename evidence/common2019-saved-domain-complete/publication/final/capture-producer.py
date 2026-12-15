"""Capture the actual two-phase publisher, its outer H authority, and every retained Git step stream."""
import base64,gzip,hashlib,json,stat,sys
from pathlib import Path
req=json.load(sys.stdin)
BASE=Path("/home/qian-qi/heptatorch-1b03-saved-domain-complete-publication-v3")
SRC=BASE/"git-source";OUT=BASE/"final-publication-proof-v1";OUT.mkdir(exist_ok=False)
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return raw
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
captured={}
def keep(name,raw):
 assert name not in captured and not Path(name).is_absolute()and ".."not in Path(name).parts
 captured[name]=dict(pin(raw),base64=base64.b64encode(raw).decode("ascii"))
def document(name,path):
 raw=read(path);keep(name,raw);return json.loads(raw)
a=req["authority"];s=a["status"];v=a["streams"]
assert s["job_id"]==v["job_id"]=="1a27ae15beb-10ced-1e315"
assert s["state"]=="succeeded"and s["exit_code"]==0 and s["output_complete"]and s["output_durable"]
assert not s["timed_out"]and not s["cancelled"]
for ch in("stdout","stderr"):
 row=v[ch];raw=bytes.fromhex(row["bytes_hex"])
 assert row["offset"]==0 and row["eof"]and len(raw)==row["size"]==row["next_offset"]==s["log_bytes"][ch]["seen"]==s["log_bytes"][ch]["stored"]
 assert raw.decode()==row["text"]and not s["log_truncated"][ch]
assert v["stderr"]["size"]==0
assert a["request"]["executable"]==a["launch"]["job"]["executable"]=="/usr/bin/python3.12"
assert a["request"]["args"]==a["launch"]["job"]["args"]==["-I","-S","-B",str(SRC/"publish_two_phases.py")]
assert a["request"]["idempotency_key"]==a["launch"]["job"]["idempotency_key"]=="heptatorch-1b03-saved-domain-complete-evidence-two-phases-publish-v3"
assert a["launch"]["job"]["id"]==s["job_id"]
for key,x in a.items():keep("authority/"+key+".json",(json.dumps(x,sort_keys=True,indent=2)+"\n").encode())
stage=json.loads(read(SRC/"source-stage.json"))
assert stage["status"]=="PASS_COMPLETE_PUBLICATION_SOURCE_AND_MANIFEST_STAGING"
for name,row in stage["files"].items():assert pin(read(SRC/name))==row
expected_names=set(stage["files"])|{"source-stage.json","publication-driver-report.json"}
for i in(1,2):expected_names|={f"phase-{i}.stdout",f"phase-{i}.stderr",f"phase-{i}-process.json"}
assert {p.name for p in SRC.iterdir()}==expected_names
for name in sorted(expected_names):keep("source/"+name,read(SRC/name))
driver=json.loads(read(SRC/"publication-driver-report.json"))
branch="codex/hia-common2019-saved-domain-raw-20261215"
assert driver["status"]=="PASS_BOTH_COMPLETE_SAVED_DOMAIN_PUBLICATION_PHASES"and driver["branch"]==branch
assert driver["parent"]=="ac94a27244a28bddcc5751f41a3b687aa9271bc0"and len(driver["phases"])==2
assert driver["complete_archive_and_manifest_published"]and driver["source_index_and_worktree_unchanged"]and not driver["new_native_or_Torch_executed"]
parent=driver["parent"];combined_stdout=b"";published={};commands=0;streams=0;rows=[]
for index,expected in enumerate(driver["phases"],1):
 assert expected["phase"]==index
 directory=BASE/("publication-phase-"+str(index))
 report=document(f"phase-{index}/report.json",directory/"report.json")
 prepared=document(f"phase-{index}/prepared.json",directory/"prepared.json")
 manifest=json.loads(read(SRC/f"manifest-phase-{index}.json"))
 process=json.loads(read(SRC/f"phase-{index}-process.json"))
 argv=["/usr/bin/python3.12","-I","-S","-B",str(SRC/"publisher.py"),
 "--repository","/home/qian-qi/heptatorch-1b03-run/repo",
 "--manifest",str(SRC/f"manifest-phase-{index}.json"),"--output",str(directory),
 "--objects",str(BASE/f"git-objects-phase-{index}"),"--parent",parent,"--branch",branch,
 "--message","Publish Saved field supplement complete original evidence phase "+str(index)]
 if index==1:argv.append("--create-branch")
 assert process["argv"]==argv and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]
 for ch in("stdout","stderr"):assert pin(read(SRC/f"phase-{index}.{ch}"))==process[ch]
 stdout=read(SRC/f"phase-{index}.stdout");stderr=read(SRC/f"phase-{index}.stderr")
 assert stderr==b"";combined_stdout+=stdout
 assert report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
 assert report["commit"]==report["remote_readback"]==expected["commit"]and report["tree"]==expected["tree"]
 assert report["branch"]==branch and report["parent"]==parent and report["push_exit_code"]==0
 assert report["checkout_head_before"]==report["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"
 assert report["real_index_before"]==report["real_index_after"]
 assert report["real_index_after"]["sha256"]=="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
 assert report["shared_worktree_not_modified"]and not report["saved_domain_supplement_qualified_by_publisher"]
 assert report["files"]==manifest["files"]and report["staged"]==expected["files"]
 assert report["manifest"]==pin(read(SRC/f"manifest-phase-{index}.json"))
 assert report["publisher"]==pin(read(SRC/"publisher.py"))
 assert prepared["status"]=="PREPARED_EXACT_FILES_COMMIT"
 for k in("commit","tree","parent","branch","files","staged","publisher","manifest"):assert prepared[k]==report[k]
 assert prepared["steps"]==report["steps"][:-3]
 assert expected["report"]==pin(read(directory/"report.json"))and expected["process"]==process
 summary=json.loads(stdout)
 assert summary==dict(status=report["status"],commit=report["commit"],tree=report["tree"],branch=branch,
 files=len(manifest["files"]),bytes=sum(x["bytes"]for x in manifest["files"]),
 shared_head=report["checkout_head_after"],shared_index_sha256=report["real_index_after"]["sha256"])
 expected_streams=set()
 for i,step in enumerate(report["steps"]):
  assert step["exit_code"]==0
  for ch in("stdout","stderr"):
   name=f"{i:03d}.{ch}";expected_streams.add(name);raw=read(directory/"git-streams"/name)
   assert pin(raw)==dict(bytes=step[ch+"_bytes"],sha256=step[ch+"_sha256"])
   keep(f"phase-{index}/git-streams/"+name,raw);streams+=1
 assert {p.name for p in(directory/"git-streams").iterdir()}==expected_streams
 commands+=len(report["steps"])
 assert len(report["staged"])==len(manifest["files"])
 for original,item in zip(manifest["files"],report["staged"]):
  assert {k:item[k]for k in original}==original
  assert set(item)=={"path","source","bytes","sha256","git_blob_sha1"}
  raw=read(item["source"]);assert pin(raw)=={k:item[k]for k in("bytes","sha256")}
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==item["git_blob_sha1"]
  assert item["path"]not in published;published[item["path"]]=item
 parent=report["commit"];rows.append(dict(commit=parent,tree=report["tree"],phase=index))
assert parent==driver["final_commit"]=="509522d02f47a1d7d3c4115f35579a684c31db2d"
final=dict(status=driver["status"],branch=branch,final_commit=parent,phases=2)
assert combined_stdout+(json.dumps(final,sort_keys=True)+"\n").encode()==bytes.fromhex(v["stdout"]["bytes_hex"])
keep("capture_producer.py",req["producer_source"].encode())
payload=dict(schema="heptatorch.saved-domain.two-phase-complete-publication-proof.v1",
 status="PASS_ALL_TWO_PHASE_PUBLICATION_AUTHORITY_AND_RAW_GIT_STREAMS",branch=branch,commit=parent,
 tree=rows[-1]["tree"],phases=rows,published_files=published,captured_files=captured,
 git_commands=commands,git_streams=streams,complete_raw_file_bytes_retained=True,
 recorded_git_steps_only=True,bootstrap_rev_parse_calls_per_phase=2,
 bootstrap_rev_parse_stdout_stderr_were_not_saved_by_original_publisher=True,
 shared_checkout_and_index_unchanged=True,native_or_Torch_executed=False)
raw=(json.dumps(payload,sort_keys=True,separators=(",",":"))+"\n").encode()
packed=gzip.compress(raw,compresslevel=9,mtime=0);assert gzip.decompress(packed)==raw
for name,data in[("proof.json",raw),("proof.json.gz",packed),("proof.base64",base64.b64encode(packed))]:
 with(OUT/name).open("xb")as f:f.write(data)
receipt=dict(status=payload["status"],branch=branch,commit=parent,tree=rows[-1]["tree"],
 git_commands=commands,git_streams=streams,published_files=len(published),captured_files=len(captured),
 uncompressed=pin(raw),gzip=pin(packed),gzip_git_blob_sha1=hashlib.sha1(b"blob "+str(len(packed)).encode()+b"\0"+packed).hexdigest(),
 base64_bytes=len(base64.b64encode(packed)),all_raw_file_bytes_retained=True)
with(OUT/"receipt.json").open("x")as f:json.dump(receipt,f,sort_keys=True,indent=2);f.write("\n")
print(json.dumps(receipt,sort_keys=True),flush=True)
