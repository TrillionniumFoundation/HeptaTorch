"""Reconcile only an exact already-prepared Index866 or BF16copy280 evidence commit."""
import hashlib,json,os,stat,subprocess,sys,time,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary explicit file");b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete input");return b
def ident(p):
 b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated nonoptimized interpreter")
c=json.loads(read(sys.argv[1]));out=Path(c["output"]);out.mkdir(exist_ok=False);os.umask(0o077)
repo=Path("/home/qian-qi/heptatorch-1b03-run/repo")
old=Path(c["original"]);prepared_raw=read(old/"prepared.json");failure_raw=read(old/"report.json")
need(hashlib.sha256(prepared_raw).hexdigest()==c["prepared_sha256"]and hashlib.sha256(failure_raw).hexdigest()==c["failure_sha256"],"exact retained original prepared and failed reports")
p=json.loads(prepared_raw);f=json.loads(failure_raw)
need(p["status"]=="PREPARED_EXACT_FILES_COMMIT"and f["status"]=="FAIL_OR_INDETERMINATE_PUBLICATION","original status identities")
for k in("commit","tree","parent","branch","files","private_object_directory","read_only_alternate_object_directory","real_index_before","checkout_head_before"):
 need(p[k]==f[k],"matching unchanged prepared identity "+k)
need((p["commit"],p["parent"],p["branch"])==(c["commit"],c["parent"],c["branch"]),"explicit prepared commit and original lease")
need(p["branch"]in("codex/hia-index866-full-raw-20261215","codex/hia-bf16copy280-full-raw-20261215"),"two task-owned namespaces only")
need(p["expected_remote"]==p["parent"]and len(p["files"])==1,"one already-prepared missing archive part")
need(p["checkout_head_before"]=="9417890f015a84467737e4565abf0b009487eeeb"and p["real_index_before"]==dict(bytes=3667361,sha256="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"),"unchanged shared frozen checkout")
need(ident(c["publisher"])==p["publisher"],"exact existing publisher source")
old_inputs={}
for q in sorted(old.iterdir()):
 need(q.is_file()and not q.is_symlink(),"ordinary original publisher files");old_inputs[q.name]=ident(q)
for step in f["steps"]:
 for ch in("stdout","stderr"):
  need(old_inputs[step[ch+"_file"]]==dict(bytes=step[ch+"_bytes"],sha256=step[ch+"_sha256"]),"complete original Git streams")
pushes=[x for x in f["steps"]if x["argv"][0]=="push"];need(len(pushes)==1 and pushes[0]["exit_code"]!=0,"retained failed first push")
push_argv=pushes[0]["argv"]
need(push_argv==["push","--porcelain","--force-with-lease=refs/heads/"+p["branch"]+":"+p["parent"],"origin",p["commit"]+":refs/heads/"+p["branch"]],"exact original push and lease, no changed commit")
for x in p["files"]:
 b=read(x["source"]);need(len(b)==x["bytes"]and hashlib.sha256(b).hexdigest()==x["sha256"]and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==x["git_blob_sha1"],"complete original archive part")
env=dict(os.environ)
for name in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(name,None)
env.update(GIT_INDEX_FILE=str(out/"unused-private-index"),GIT_OBJECT_DIRECTORY=p["private_object_directory"],GIT_ALTERNATE_OBJECT_DIRECTORIES=p["read_only_alternate_object_directory"],GIT_TERMINAL_PROMPT="0")
need(Path(p["private_object_directory"]).is_dir()and Path(p["read_only_alternate_object_directory"]).resolve()==repo/".git/objects","existing isolated objects and read-only alternate")
steps=[];report=dict(status="RUNNING",commit=p["commit"],parent=p["parent"],tree=p["tree"],branch=p["branch"],original_prepared=ident(old/"prepared.json"),original_failure=ident(old/"report.json"),original_publisher_files=old_inputs,original_failed_push_retained=True,prepared_commit_rebuilt=False,push_argument_bytes_unchanged=True,steps=steps,application_qualification_claimed=False,native_executed=False,Torch_executed=False)
dump(out/"report.json",report)
def git(*argv,check=True):
 cmd=["git","-c","maintenance.auto=false","-c","gc.auto=0","-c","pack.threads=1","-c","http.version=HTTP/1.1","-c","http.postBuffer=67108864","-C",str(repo),*argv]
 r=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=1800)
 n=len(steps);row=dict(argv=list(argv),full_argv=cmd,exit_code=r.returncode)
 for ch in("stdout","stderr"):
  b=getattr(r,ch);name="git-%03d.%s"%(n,ch);(out/name).write_bytes(b);row.update({ch+"_file":name,ch+"_bytes":len(b),ch+"_sha256":hashlib.sha256(b).hexdigest()})
 steps.append(row);dump(out/"report.json",report)
 if check:need(r.returncode==0,"Git operation failed; complete streams retained")
 return r
def text(*a):return git(*a).stdout.decode("ascii").strip()
def remote():
 raw=text("ls-remote","--heads","origin","refs/heads/"+p["branch"]);w=raw.split();need(len(w)==2 and w[1]=="refs/heads/"+p["branch"],"exact existing remote ref");return w[0]
failed=None
try:
 need(text("rev-parse","HEAD")==p["checkout_head_before"],"shared HEAD before")
 need(ident(repo/".git/index")==p["real_index_before"],"whole real index before")
 commit_raw=git("cat-file","commit",p["commit"]).stdout
 need(hashlib.sha1(b"commit "+str(len(commit_raw)).encode()+b"\0"+commit_raw).hexdigest()==p["commit"],"existing original complete commit object")
 headers=commit_raw.split(b"\n\n",1)[0].splitlines()
 need([x for x in headers if x.startswith(b"tree ")]==[("tree "+p["tree"]).encode()]and [x for x in headers if x.startswith(b"parent ")]==[("parent "+p["parent"]).encode()],"unchanged exact tree and single parent")
 for x in p["files"]:
  b=git("cat-file","blob",p["commit"]+":"+x["path"]).stdout;need(b==read(x["source"]),"whole prepared blob equals original archive part")
 before=remote();report["remote_before"]=before
 need(before in(p["parent"],p["commit"]),"remote neither exact original lease nor already-prepared commit; stop")
 if before==p["parent"]:
  pushed=git(*push_argv,check=False);report["recovery_push_exit_code"]=pushed.returncode
 else:report["recovery_push_not_needed"]=True
 after=remote();report["remote_after"]=after;need(after==p["commit"],"exact original prepared commit remote readback")
 need(text("rev-parse","HEAD")==p["checkout_head_before"]and ident(repo/".git/index")==p["real_index_before"],"shared checkout and whole index unchanged")
 need({q.name:ident(q)for q in sorted(old.iterdir())}==old_inputs,"every original failed publication file unchanged")
 for x in p["files"]:need(ident(x["source"])=={k:x[k]for k in("bytes","sha256")},"complete archive part unchanged")
 report.update(status="PASS_EXACT_PREPARED_COMMIT_RECOVERED_AND_REMOTE_REF_READ_BACK",shared_checkout_and_index_unchanged=True,all_original_failure_files_unchanged=True,remote_whole_blob_range_readback_pending=True)
except BaseException as e:
 failed=e;report.update(status="FAIL_RETAINED",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:dump(out/"report.json",report)
print(json.dumps({k:report.get(k)for k in("status","commit","parent","remote_before","remote_after","recovery_push_exit_code","error")},sort_keys=True),flush=True)
raise SystemExit(0 if failed is None else 1)
