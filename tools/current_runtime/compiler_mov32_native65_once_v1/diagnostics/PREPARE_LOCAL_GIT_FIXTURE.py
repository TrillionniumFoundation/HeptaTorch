#!/usr/bin/env python3
"""Create a new local Git fixture from whole fixed inputs; this does not alter or publish any repository ref."""
from pathlib import Path
import argparse,ast,hashlib,json,os,subprocess,sys,time,types
BASE=Path("/workspace/library-files/heptatorch-execution-cp175/source/compact-constant-emitter-v1")
OWN=BASE/"actions-v1"
PREFIX="tools/current_runtime/compiler_mov32_native65_once_v1"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def main():
 start=time.monotonic();cpu=time.process_time()
 a=argparse.ArgumentParser(allow_abbrev=False);a.add_argument("--output",type=Path,required=True);x=a.parse_args();out=x.output.absolute();out.mkdir(parents=True,exist_ok=False);repo=out/"repository";repo.mkdir()
 driver=(OWN/"MOV32_CI.py").read_bytes();need(pin(driver)=={"bytes":15859,"sha256":"173717e02bc1da223c9e6a7046c3ed789f3c5234d0370e7ab398e10d88019e69"},"whole fixed driver")
 M=types.ModuleType("_exact_local_checkout");M.__file__=str(OWN/"MOV32_CI.py");exec(compile(driver,M.__file__,"exec"),M.__dict__);C=M.C
 raw,mr=C.read(OWN/"CONTROL_INPUTS.json",{"bytes":24213,"sha256":"19a80409007ee9000c9903d179692ba3568e29191a7ff108e44b9effa5c32d9d"});manifest=C.parse(raw)
 release=Path("/workspace/library-files/heptatorch-execution-cp175/integration88f4-v1/release-v1")
 tool_repo=Path("/workspace/library-files/heptatorch-execution-cp175/owner/strict-ci-checkout-independent-v1/repository")
 rows=[];watched=[]
 for item in manifest["files"]:
  n=item["path"]
  if n.startswith(PREFIX+"/"):p=OWN/n[len(PREFIX)+1:]
  elif n.startswith("runtime/current88f4_release_v1/"):p=release/n[len("runtime/current88f4_release_v1/"):]
  else:p=tool_repo/n
  b,r=C.read(p,item);watched.append(r);target=C.put(repo/n,b);rows.append({"source":r,"target":target,"commit_path":n})
 C.put(repo/PREFIX/"CONTROL_INPUTS.json",raw)
 w,wr=C.read(OWN/"heptatorch-88f4-mov32-native65-once-v1.yml",{"bytes":10481,"sha256":"5a58b48ba8e8df390b1089b45c830d4392d077cf3318dc5f4154f7b60375a93e"});C.put(repo/".github/workflows/heptatorch-88f4-mov32-native65-once-v1.yml",w);watched.extend([mr,wr])
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C","GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":"/dev/null","GIT_AUTHOR_NAME":"HeptaTorch local source fixture","GIT_AUTHOR_EMAIL":"local-fixture@example.invalid","GIT_COMMITTER_NAME":"HeptaTorch local source fixture","GIT_COMMITTER_EMAIL":"local-fixture@example.invalid"}
 commands=[]
 def run(argv):
  q=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30,env=env)
  commands.append({"argv":argv,"exit_code":q.returncode,"stdout_utf8":q.stdout.decode(),"stderr_utf8":q.stderr.decode()});need(q.returncode==0,"local Git fixture command");return q.stdout
 run(["/usr/bin/git","init","--quiet",str(repo)])
 run(["/usr/bin/git","-C",str(repo),"add","--all"])
 run(["/usr/bin/git","-C",str(repo),"-c","commit.gpgsign=false","commit","--quiet","-m","Exact MOV32 CI local control and source fixture"])
 head=run(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"]).decode().strip()
 for row in rows:
  n=row["commit_path"];b,r=C.committed(repo,head,n,row["target"]);need(b==C.read(Path(row["source"]["path"]),row["source"])[0],"new local committed exact copy");row["actual_fixture_commit"]=r
 for r in watched:C.same(r)
 result={"schema":"heptatorch.mov32.complete-local-checkout-fixture.v1","status":"PASS_COMPLETE78_NEW_LOCAL_GIT_INPUTS","repo":str(repo),"head":head,"official_remote_head_inherited":False,"main_ref_changed":False,"files":rows,"manifest":mr,"workflow":wr,"actual_git_commands":commands,"elapsed_seconds":time.monotonic()-start,"process_cpu_seconds":time.process_time()-cpu,"compiler_or_linker_executed":False,"full_SOURCE_admission":None,"runtime_qualified":False}
 rr=C.dump(out/"REPORT.json",result);print(json.dumps({"status":result["status"],"report":rr,"head":head,"repo":str(repo)},sort_keys=True))
if __name__=="__main__":main()
