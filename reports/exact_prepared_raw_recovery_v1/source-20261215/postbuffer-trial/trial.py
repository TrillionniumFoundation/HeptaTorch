import hashlib,json,os,shutil,stat,subprocess,sys,time,traceback
from pathlib import Path
OUT=Path("/home/qian-qi/heptatorch-1b03-transport-postbuffer-v1")
REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
def need(x,m):
 if not x:raise ValueError(m)
def ident(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary source");b=p.read_bytes();z=p.lstat()
 k=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_size,q.st_mtime_ns,q.st_ctime_ns,q.st_nlink)
 need(k(a)==k(z)and len(b)==a.st_size,"full stable bytes");return b
def save(p,x):
 with p.open("x")as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated process")
 need(shutil.disk_usage(OUT.parent).free>1024**3,"trial budget");OUT.mkdir(exist_ok=False)
 source=sys.orig_argv[-1].encode();(OUT/"trial.py").write_bytes(source)
 tasks=[
 dict(name="f64",root="/home/qian-qi/heptatorch-1b03-f64-evidence-v1",old="raw-publication-v4",report_sha="3473ff05e8c01c274a34daff695b594e0b0f72ee7ea0f16c6a414b420ab58490",branch="codex/hia-common2019-originalf64view-raw-20261215-recovery-v4-missing",parent="87600f00e67019d50bd8cf8f045510bd7c69dd0b",commit="4614bd4d9a59c8b220623b538ec06f0a7242bc98",index=162,alternates=["raw-publication-v4","raw-publication-v3","raw-publication-v2"]),
 dict(name="public192",root="/home/qian-qi/heptatorch-1b03-public192-evidence-v1",old="raw-publication-v2",report_sha="958003a93c0b882a36d476ecdddc57b39e9ed332d3d10655ff81d0e19d462088",branch="codex/hia-common2019-public-f64-logical192-raw-20261215",parent="cf5f8479bb3eb1e41229ca0905fcec9d2ea3bb49",commit="c761a42a6473bcde8475bc1564406e5a0fb5b62b",index=3,alternates=["raw-publication-v2"])]
 results=[]
 for t in tasks:
  root=Path(t["root"]);old=root/t["old"];out=OUT/t["name"];out.mkdir();(out/"git").mkdir();(out/"objects").mkdir()
  original=read(old/"report.json");need(ident(original)["sha256"]==t["report_sha"],"exact failed report");data=json.loads(original)
  row=json.loads(read(old/("batch-%04d-actual.json"%t["index"])))
  need(row["commit"]==t["commit"]and row["remote_readback"]==row["expected_remote"]==t["parent"]and len(row["attempts"])==4 and all(a["push_exit_code"]==1 for a in row["attempts"]),"original four failures")
  before=read(REPO/".git/index");need(ident(before)["sha256"]=="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128","shared index")
  env=dict(os.environ)
  for k in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(k,None)
  env.update(GIT_INDEX_FILE=str(out/"index"),GIT_OBJECT_DIRECTORY=str(out/"objects"),GIT_ALTERNATE_OBJECT_DIRECTORIES=os.pathsep.join([str(root/n/"objects")for n in t["alternates"]]+[str(REPO/".git/objects")]),GIT_TERMINAL_PROMPT="0")
  ops=[]
  def git(*args):
   cmd=["git","-c","maintenance.auto=false","-c","gc.auto=0","-c","pack.threads=1","-c","http.postBuffer=67108864","-C",str(REPO),*args];start=time.time_ns();timed=False
   try:p=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=900)
   except subprocess.TimeoutExpired as e:timed=True;p=subprocess.CompletedProcess(cmd,124,e.stdout or b"",e.stderr or b"")
   stem=out/"git"/("%03d"%len(ops));stem.with_suffix(".stdout").write_bytes(p.stdout);stem.with_suffix(".stderr").write_bytes(p.stderr)
   ops.append(dict(argv=cmd,started_ns=start,finished_ns=time.time_ns(),exit_code=p.returncode,timed_out=timed,stdout=ident(p.stdout),stderr=ident(p.stderr)));return p
  def text(*args):
   p=git(*args);need(p.returncode==0,"trial Git read");return p.stdout.decode().strip()
  def remote():
   w=text("ls-remote","--heads","origin","refs/heads/"+t["branch"]).split();need(len(w)==2 and w[1]=="refs/heads/"+t["branch"],"exact own remote");return w[0]
  report=dict(schema="heptatorch.exact-failed-commit-transport-trial.v1",status="NOT_COMPLETED",source=ident(source),task=t,operations=ops,original_failure_relabelled=False,numeric_qualification_transferred=False,full_archive_remote_qualified=False,transport_change_only="per-command http.postBuffer=67108864; same prior commit and expected ref")
  try:
   need(text("rev-parse","HEAD")=="9417890f015a84467737e4565abf0b009487eeeb","shared HEAD")
   need(remote()==t["parent"],"failed head before trial")
   need(text("rev-list","--parents","-n","1",t["commit"])==t["commit"]+" "+t["parent"],"same commit and parent")
   diff=text("diff-tree","--no-commit-id","--name-status","-r",t["parent"],t["commit"]).splitlines();need(len(diff)==1 and diff[0].startswith("A\t"),"exact one new raw file")
   path=diff[0].split("\t",1)[1];items=[x for x in data["staged"]if x["path"]==path];need(len(items)==1,"same staged file");item=items[0]
   raw=read(Path(item["source"]));oid=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
   need(ident(raw)=={k:item[k]for k in("bytes","sha256")}and oid==item["git_blob_sha1"]and len(raw)==6291456,"entire original6MiB")
   need(text("rev-parse",t["commit"]+":"+path)==oid,"same object");p=git("cat-file","blob",oid);need(p.returncode==0 and p.stdout==raw,"full blob bytes")
   need(remote()==t["parent"],"immediate lease")
   p=git("push","--porcelain","--force-with-lease=refs/heads/"+t["branch"]+":"+t["parent"],"origin",t["commit"]+":refs/heads/"+t["branch"])
   actual=remote();need(actual in(t["parent"],t["commit"]),"no unrelated mutation")
   report.update(status="PASS_SAME_EXACT_FAILED_COMMIT_NOW_REACHABLE"if actual==t["commit"]else"FAIL_SAME_COMMIT_TRANSPORT",original_blob=item,push_exit_code=p.returncode,remote_readback=actual,complete_same_commit_reachable=actual==t["commit"])
  except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
  finally:
   report["shared_index_unchanged"]=read(REPO/".git/index")==before;report["whole_failed_report_unchanged"]=read(old/"report.json")==original
   report["shared_head_unchanged"]=text("rev-parse","HEAD")=="9417890f015a84467737e4565abf0b009487eeeb"
   need(report["shared_index_unchanged"]and report["whole_failed_report_unchanged"]and report["shared_head_unchanged"],"all original files preserved")
   save(out/"report.json",report);results.append(dict(name=t["name"],status=report["status"],report=ident(read(out/"report.json")),remote_readback=report.get("remote_readback")))
 save(OUT/"report.json",dict(schema="heptatorch.two-exact-failed-commit-transport-trials.v1",results=results,source=ident(source),numeric_qualification_transferred=False));print(json.dumps(results,sort_keys=True))
 need(all(x["status"]=="PASS_SAME_EXACT_FAILED_COMMIT_NOW_REACHABLE"for x in results),"one or both exact-commit trials failed")
main()
