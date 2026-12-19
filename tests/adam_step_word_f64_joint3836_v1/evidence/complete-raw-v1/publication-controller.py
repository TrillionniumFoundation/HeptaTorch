import base64,hashlib,json,os,stat,subprocess,sys,traceback,zlib
from pathlib import Path
R=Path("/tmp/HeptaTorch-F64-step16-joint3836-raw-publication-v1");R.mkdir(exist_ok=False)
G=Path("/tmp/HeptaTorch-joint3836-retain800-public-Make-v1/repository")
E=Path("/tmp/HeptaTorch-F64-step16-joint3836-raw-readback-H-v1/complete")
W=E.parent
prefix="tests/adam_step_word_f64_joint3836_v1/evidence/complete-raw-v1"
payload=json.load(sys.stdin)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(value,message):
 if not value:raise ValueError(message)
def stable(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink(),"whole regular input")
 b=path.read_bytes();t=path.lstat()
 need(all(getattr(s,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns"))and len(b)==s.st_size,"whole stable input")
 return b
env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GIT_INDEX_FILE=str(R/"publication.index"),GIT_AUTHOR_NAME="HeptaTorch workspace agent",GIT_AUTHOR_EMAIL="heptatorch-agent@users.noreply.github.com",GIT_COMMITTER_NAME="HeptaTorch workspace agent",GIT_COMMITTER_EMAIL="heptatorch-agent@users.noreply.github.com")
counter=0
def git(args,raw=None,allow_failure=False):
 global counter
 counter+=1
 proc=subprocess.run(["git",*args],cwd=G,env=env,input=raw,capture_output=True,timeout=1200)
 if proc.returncode or args[0]in("fetch","push","ls-remote"):
  tag="%04d-%s"%(counter,args[0]);(R/(tag+".stdout")).write_bytes(proc.stdout);(R/(tag+".stderr")).write_bytes(proc.stderr)
  (R/(tag+".json")).write_bytes(dump(dict(argv=["git",*args],exit_code=proc.returncode,stdout=pin(proc.stdout),stderr=pin(proc.stderr))))
 if not allow_failure:need(proc.returncode==0,"git phase failed: "+args[0]+"; exact streams retained")
 return proc
rows=[];stage=R/"stage";stage.mkdir()
def add(name,raw):
 relative=Path(name);need(not relative.is_absolute()and".."not in relative.parts,"safe publication member")
 target=stage/relative;target.parent.mkdir(parents=True,exist_ok=True)
 with target.open("xb")as f:f.write(raw)
 target.chmod(0o644)
 oid=git(["hash-object","-w","--stdin"],raw).stdout.decode().strip();need(len(oid)==40,"complete Git blob identity")
 rows.append(dict(path=prefix+"/"+relative.as_posix(),**pin(raw),git_blob=oid,mode="100644"))
try:
 ib=stable(E/"archive-index.json");need(pin(ib)=={'bytes': 133036, 'sha256': 'f536ad56baa13bf50ebde7dab3da51933ecb17f1152c39ac18c1d5e915418453'},"complete fixed original index");idx=json.loads(ib)
 need(idx["file_count"]==208 and idx["blob_count"]==150 and len(idx["parts"])==6,"all complete original scopes")
 chunks=[];offset=0
 for part in idx["parts"]:
  text=stable(E/part["path"]);need(pin(text)==part["encoded"]and text.endswith(b"\n"),"entire encoded original chunk");raw=base64.b64decode(text[:-1],validate=True);need(pin(raw)==part["raw"]and part["offset"]==offset,"entire contiguous original chunk");chunks.append(raw);offset+=len(raw)
 compressed=b"".join(chunks);need(pin(compressed)==idx["archive"],"whole fixed gzip archive")
 decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw=decoder.decompress(compressed)+decoder.flush();need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(raw)==idx["uncompressed"],"whole gzip CRC EOF and all original bytes")
 data=json.loads(raw);need(set(data)=={"schema","files","blobs"}and data["schema"]=="heptatorch.complete-original-deduplicated-files.v1"and data["files"]==idx["files"]and len(data["blobs"])==150,"complete original file table")
 need(len({r["path"]for r in data["files"]})==208 and {r["sha256"]for r in data["files"]}==set(data["blobs"]),"whole file/blob closure")
 blobs={sha:base64.b64decode(value,validate=True)for sha,value in data["blobs"].items()}
 for sha,value in blobs.items():need(hashlib.sha256(value).hexdigest()==sha,"every complete original blob")
 for row in data["files"]:need(pin(blobs[row["sha256"]])=={k:row[k]for k in("bytes","sha256")},"each complete original file")
 need(sum(r["bytes"]for r in data["files"])==idx["materialized_bytes"],"entire materialized byte count")
 report=dict(status="PASS_COMPLETE208_RAW_ARCHIVE_CONTENTS",files=208,total_file_bytes=idx["materialized_bytes"],archive=idx["archive"],index=pin(ib),Torch_executed=False,native_executed=False)
 for name in ["archive-index.json"]+[p["path"]for p in idx["parts"]]:add(name,stable(E/name))
 add("complete-content-verification.json",dump(report));add("collector-report.json",stable(W/"report.json"))
 for label,job_id in (("collector","1a28e5044f6-774e-897e"),):
  job=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/job_id
  terminal=json.loads(stable(job/"exit.json"));need(terminal["exit_code"]==0 and not terminal.get("timed_out")and not terminal.get("cancelled"),"actual completed owned producer")
  for name in("request.json","started.json","exit.json","exit.witness.json","stdout.log","stderr.log"):add("process/"+label+"/"+name,stable(job/name))
 for name,text in payload["extra"].items():add(name,text.encode("utf-8"))
 verify_args=[sys.executable,"-I","-S","-B",str(stage/"restore.py"),"--index",str(stage/"archive-index.json"),"--package",str(stage),"--output",str(R/"independent-restoration"),"--index-sha256",pin(ib)["sha256"]]
 verified=subprocess.run(verify_args,capture_output=True,timeout=1200)
 need(verified.returncode==0 and not verified.stderr,"actual entire independent raw restoration")
 vraw=stable(R/"independent-restoration/restoration-report.json");v=json.loads(vraw);need(v["files"]==208 and v["blobs"]==150 and v["archive"]==idx["archive"]and v["materialized_bytes"]==idx["materialized_bytes"],"all208 actual restored complete bytes and modes")
 add("independent-restoration-report.json",vraw);add("independent-restoration.stdout",verified.stdout);add("independent-restoration.stderr",verified.stderr);add("independent-restoration-process.json",dump(dict(argv=verify_args,exit_code=verified.returncode,stdout=pin(verified.stdout),stderr=pin(verified.stderr),timeout_seconds=1200)))
 manifest=dict(schema="heptatorch.immutable-publication-manifest.v1",scope="Complete final b689 F64 step16: all208 raw originals and150 blobs, explicit complete restoration; exact original654 cold join is separately committed; no inherited physical identities or full35 qualification",files=rows.copy())
 add("publication-manifest.json",dump(manifest))
 need(len({r["path"]for r in rows})==len(rows),"unique complete paths")
 git(["fetch","--filter=blob:none","--no-tags","--depth=1","origin","main"])
 parent=git(["rev-parse","FETCH_HEAD"]).stdout.decode().strip()
 absent=git(["cat-file","-e",parent+":"+prefix],allow_failure=True);need(absent.returncode!=0,"new publication prefix only")
 git(["read-tree",parent])
 index=b"".join(("100644 "+r["git_blob"]+"\t"+r["path"]+"\n").encode()for r in rows)
 git(["update-index","--index-info"],index)
 tree=git(["write-tree","--missing-ok"]).stdout.decode().strip()
 commit=git(["commit-tree",tree,"-p",parent],b"Archive and independently restore complete final F64 step16 public traffic\n").stdout.decode().strip()
 changed=git(["diff-tree","--no-commit-id","--name-only","-r",parent,commit]).stdout.decode().splitlines()
 need(set(changed)=={r["path"]for r in rows}and len(changed)==len(rows),"only exact approved publication paths changed")
 for row in rows:
  raw=git(["cat-file","blob",commit+":"+row["path"]]).stdout
  need(pin(raw)=={k:row[k]for k in("bytes","sha256")}and raw==stable(stage/row["path"][len(prefix)+1:]),"whole committed readback "+row["path"])
 (R/"prepared.json").write_bytes(dump(dict(parent=parent,commit=commit,files=len(rows),manifest=pin(dump(manifest)),all_complete_committed_blobs_verified=True,normal_fast_forward_required=True)))
 print(json.dumps(dict(phase="complete-commit-readback",parent=parent,commit=commit,files=len(rows))),flush=True)
 push=git(["push","--porcelain","origin",commit+":refs/heads/main"])
 remote=git(["ls-remote","origin","refs/heads/main"]).stdout.decode().split()
 need(remote==[commit,"refs/heads/main"],"exact remote main after normal nonforce push")
 final=dict(status="PASS_COMPLETE_ORIGINALS_COMMITTED_AND_NORMAL_FAST_FORWARD_PUSHED",parent=parent,commit=commit,files=len(rows),archive=report["archive"],originals=report["files"],original_bytes=report["total_file_bytes"],publication_manifest=pin(dump(manifest)),full_commit_readbacks=len(rows),push_stdout=pin(push.stdout),push_stderr=pin(push.stderr),forced=False,worktree_modified=False,source_execution_originals_modified=False)
 (R/"report.json").write_bytes(dump(final));print(json.dumps(final,sort_keys=True),flush=True)
except BaseException:
 (R/"failure.json").write_bytes(dump(dict(status="FAIL_PUBLICATION",error=traceback.format_exc(),prepared_rows=len(rows))))
 raise
