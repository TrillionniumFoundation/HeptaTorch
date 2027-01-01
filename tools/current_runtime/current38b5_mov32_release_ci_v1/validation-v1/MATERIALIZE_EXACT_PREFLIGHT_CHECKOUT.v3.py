#!/usr/bin/env python3
"""Materialize exact committed-input bytes into a new local preflight-only Git identity."""
import argparse,hashlib,json,os,resource,signal,stat,subprocess,time
from pathlib import Path,PurePosixPath
CONTROLS=Path("/workspace/library-files/heptatorch-execution-cp175/source/current38b5-mov32-release-actions-v1")
ORIGINAL_RELEASE=Path("/workspace/library-files/heptatorch-execution-cp175/integration38b5-mov32-v1/release-v1")
ORIGINAL_SHARED=Path("/workspace/library-files/heptatorch-execution-cp175/source/compact-constant-emitter-v1/actions-local-checkout-v1/actual/repository")
PREFIX="tools/current_runtime/current38b5_mov32_release_ci_v1"
RELEASE="runtime/current38b5_mov32_release_v1"
WORKFLOW=".github/workflows/heptatorch-current38b5-mov32-release-four-stage-once-v1.yml"
EXPECTED_MANIFEST={"bytes":28209,"sha256":"c519c977795b959c4ec890244a154cd622559c328731df88b61af72a0a6e7650"}
EXPECTED_WORKFLOW={"bytes":11449,"sha256":"d77280d1ca413aec7bdc1a43e20cc8223ed070006c4134469d375be84f6fd411"}
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 p=Path(os.path.abspath(p));need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary input path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"ordinary input");b=f.read();z=os.fstat(f.fileno())
 need(fields(a)==fields(z)==fields(p.stat())and len(b)==a.st_size,"complete stable EOF")
 r={"path":str(p),**pin(b),"physical_fields":fields(a)}
 if w:
  for k in("bytes","sha256","git_blob_sha"):
   if k in w:need(r[k]==w[k],"whole fixed "+k+" "+str(p))
 return b,r
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"create-only whole output")
 p.chmod(0o644);raw,r=read(p);need(raw==b,"whole output readback");return r
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"original60CPU90wall512MiB/nice19")
 signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);repo=out/"repository";repo.mkdir()
 mb,mr=read(CONTROLS/"CONTROL_INPUTS.json",EXPECTED_MANIFEST);m=json.loads(mb);need(len(m["files"])==88,"all88 fixed inputs")
 rows=[]
 for w in m["files"]:
  n=w["path"];q=PurePosixPath(n);need(q.as_posix()==n and not q.is_absolute()and".."not in q.parts,"safe input path")
  if n.startswith(PREFIX+"/"):source=CONTROLS/n[len(PREFIX)+1:]
  elif n.startswith(RELEASE+"/"):source=ORIGINAL_RELEASE/n[len(RELEASE)+1:]
  else:source=ORIGINAL_SHARED/n
  b,r=read(source,w);target=put(repo/n,b);rows.append({"committed_path":n,"original":r,"local_copy":target})
 put(repo/PREFIX/"CONTROL_INPUTS.json",mb)
 wb,wr=read(CONTROLS/Path(WORKFLOW).name,EXPECTED_WORKFLOW);put(repo/WORKFLOW,wb)
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null"}
 receipts=[]
 def git(args):
  cmd=["/usr/bin/git","-c","core.hooksPath=/dev/null","-C",str(repo),*args]
  r=subprocess.run(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,env=env);receipts.append({"argv":cmd,"exit_code":r.returncode,"stdout":pin(r.stdout),"stdout_utf8":None if"cat-file"in args else r.stdout.decode(),"stderr_utf8":r.stderr.decode()});need(r.returncode==0,"local Git only");return r.stdout
 git(["init","--initial-branch=source-only-preflight"]);git(["add","--all"]);git(["-c","user.name=HeptaTorch Source Preflight","-c","user.email=source-preflight@local.invalid","commit","-m","Freeze exact38b5 release CI source-only preflight inputs"])
 head=git(["rev-parse","HEAD"]).decode().strip()
 for row in rows:
  b,r=read(row["local_copy"]["path"],row["local_copy"]);need(r==row["local_copy"],"local copy identity")
  body=git(["cat-file","blob",head+":"+row["committed_path"]]);need(body==b,"entire locally committed fixed bytes")
  need(read(row["original"]["path"],row["original"])[1]==row["original"],"entire original input unchanged")
 need(read(CONTROLS/"CONTROL_INPUTS.json",EXPECTED_MANIFEST)[1]==mr and read(CONTROLS/Path(WORKFLOW).name,EXPECTED_WORKFLOW)[1]==wr,"whole manifest/workflow unchanged")
 result={"schema":"heptatorch.current38b5-mov32.local-preflight-checkout.v1","status":"PASS_COMPLETE88_INPUTS_AND_MANIFEST_WORKFLOW_LOCAL_COMMIT","head":head,"repository":str(repo),"manifest":mr,"workflow":wr,"complete88_files":rows,"local_git_receipts":receipts,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"main_or_remote_ref_changed":False,"remote_Git_tree_qualification":False,"native_or_model_executed":False,"full_SOURCE_admission":None,"runtime_qualified":False}
 # Do not duplicate all binary object contents in the report's command receipts.
 for r in result["local_git_receipts"]:
  if "cat-file"in r["argv"]:
   r["whole_stdout_preserved_in_exact_committed_input"]=True;r["stdout_utf8"]=None
 need(result["CPU_seconds"]<=60 and result["wall_seconds"]<=90,"whole actual bounded source preparation")
 rr=put(out/"REPORT.json",enc(result));signal.alarm(0);print(json.dumps({"status":result["status"],"head":head,"repository":str(repo),"report":rr,"CPU_seconds":result["CPU_seconds"],"wall_seconds":result["wall_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
