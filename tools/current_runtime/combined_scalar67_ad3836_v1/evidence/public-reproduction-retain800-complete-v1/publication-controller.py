import base64,hashlib,json,os,stat,subprocess,sys,traceback
from pathlib import Path
R=Path("/tmp/HeptaTorch-joint3836-retain800-public-reproduction-publication-v1");R.mkdir(exist_ok=False)
G=Path("/tmp/HeptaTorch-joint3836-retain800-public-Make-v1/repository")
E=Path("/tmp/HeptaTorch-joint3836-retain800-public-reproduce-complete-evidence-v1")
W=Path("/tmp/HeptaTorch-joint3836-retain800-public-reproduce-v1")
prefix="tools/current_runtime/combined_scalar67_ad3836_v1/evidence/public-reproduction-retain800-complete-v1"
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
 report=json.loads(stable(E/"report.json"));need(report["status"]=="PASS_ALL_PUBLIC_REPRODUCTION_ORIGINALS_ARCHIVED_AND_INDEPENDENTLY_VERIFIED"and report["files"]==5267 and report["total_file_bytes"]==1095584628,"complete archived workbench")
 need(pin(stable(E/"complete-index.json"))==report["index"],"whole original index")
 transport_raw=stable(E/"transport-index.json");transport=json.loads(transport_raw)
 need(transport["archive"]==report["archive"]and transport["index"]==report["index"]and len(transport["parts"])==167,"entire archive binding")
 chunks=[];offset=0
 for item in transport["parts"]:
  raw=stable(E/item["path"]);need(pin(raw)==item["encoded"]and item["offset"]==offset,"whole encoded archive part")
  decoded=base64.b64decode(raw.strip(),validate=True);need(pin(decoded)==item["decoded"],"whole decoded archive part")
  chunks.append(decoded);offset+=len(decoded)
 complete=b"".join(chunks);need(pin(complete)==report["archive"],"whole 87360268-byte archive")
 need(complete==stable(E/"complete-originals.tar.xz"),"complete original archive bytes")
 del chunks,complete
 for path in sorted(E.rglob("*")):
  if path.is_file()and path.name!="complete-originals.tar.xz":add(path.relative_to(E).as_posix(),stable(path))
 reports={
 "reports/public-reproduction.json":W/"report.json",
 "reports/whole-reproduction.json":W/"actual/report.json",
 "reports/portable-build.json":W/"actual/build/report.json",
 "reports/matrix-inputs.json":W/"actual/matrix-inputs/report.json",
 "reports/all-five.json":W/"actual/regressions/report.json",
 "reports/complete-inputs.json":W/"actual/build/inputs/report.json",
 "reports/source-admission.json":W/"actual/build/source/source-admission.json",
 "reports/outer-native.json":W/"actual/build/native/report.json",
 "reports/paired-native.json":W/"actual/build/native/build/paired.json",
 "reports/native-first.json":W/"actual/build/native/build/native-first/build.json",
 "reports/native-second.json":W/"actual/build/native/build/native-second/build.json"}
 for name in("public48","wide8","beta27","f32step16","boundary88"):
  reports["reports/"+name+"-native.json"]=W/"actual/regressions"/(name+"-native")/"report.json"
  reports["reports/"+name+"-pure.json"]=W/"actual/regressions"/(name+"-pure")/"report.json"
 for name,path in reports.items():add(name,stable(path))
 for label,job_id in (("public-reproduction","1a28e3902f0-774e-8873"),("archive","1a28e515b73-774e-898e")):
  job=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/job_id
  terminal=json.loads(stable(job/"exit.json"));need(terminal["exit_code"]==0 and not terminal.get("timed_out")and not terminal.get("cancelled"),"actual completed owned producer")
  for name in("request.json","started.json","exit.json","exit.witness.json","stdout.log","stderr.log"):add("process/"+label+"/"+name,stable(job/name))
 for name,text in payload["extra"].items():add(name,text.encode("utf-8"))
 manifest=dict(schema="heptatorch.immutable-publication-manifest.v1",scope="Complete fresh public Make retained800 reproduction: all5267 originals,1095584628 bytes, both actual cold builds, all five complete frozen matrices and all original references; independent unchanged full restorer; no full35 or full PyTorch qualification transfer",files=rows.copy())
 add("publication-manifest.json",dump(manifest))
 need(len({r["path"]for r in rows})==len(rows),"unique complete paths")
 git(["fetch","--filter=blob:none","--no-tags","--depth=1","origin","main"])
 parent=git(["rev-parse","FETCH_HEAD"]).stdout.decode().strip()
 absent=git(["cat-file","-e",parent+":"+prefix],allow_failure=True);need(absent.returncode!=0,"new publication prefix only")
 git(["read-tree",parent])
 index=b"".join(("100644 "+r["git_blob"]+"\t"+r["path"]+"\n").encode()for r in rows)
 git(["update-index","--index-info"],index)
 tree=git(["write-tree","--missing-ok"]).stdout.decode().strip()
 commit=git(["commit-tree",tree,"-p",parent],b"Archive complete fresh public Make build and five-matrix reproduction originals\n").stdout.decode().strip()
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
