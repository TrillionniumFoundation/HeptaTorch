#!/usr/bin/env python3
"""Materialize the fixed68 and run the actual unchanged-size checkout gate. No ref writes."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
P="tools/current_runtime/currentaf72_native22_once_v1"
def need(v,m):
 if not v:raise AssertionError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def gh(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:need(f.write(raw)==len(raw),"whole copy")
 need(path.read_bytes()==raw,"whole copy reread")
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for k in("original","candidate","output"):ap.add_argument("--"+k,type=Path,required=True)
 a=ap.parse_args();need(not a.output.exists(),"fresh local checkout");a.output.mkdir(parents=True);repo=a.output/"repository";repo.mkdir();start=time.monotonic();rows=[]
 raw=(a.candidate/P/"BUNDLE_INPUTS.v2.json").read_bytes();need(pin(raw)=={"bytes":20086,"sha256":"dc8de978804c845a8cba2a9201155a29e4200fbfc6511da8c46ad8d820016f72"},"exact new68 manifest");spec=json.loads(raw);need(len(spec["files"])==68,"all68")
 wanted=list(spec["files"])
 for rel in(P+"/BUNDLE_INPUTS.v2.json",P+"/TRIGGER.v2.json",spec["workflow"]):
  b=(a.candidate/rel).read_bytes();wanted.append({"path":rel,**pin(b),"git_blob_sha":gh(b)})
 for row in wanted:
  path=a.candidate/row["path"]
  if not path.exists():path=a.original/row["path"]
  if "git_blob_sha"not in row:
   fixed="176c556375d643ca850ea80e71c72d4680b9ba82";q=subprocess.run(["/usr/bin/git","-C",str(a.original),"show",fixed+":"+row["path"]],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=3)
   need(q.returncode==0 and pin(q.stdout)=={k:row[k]for k in("bytes","sha256")},"exact existing committed original toolchain body");row={**row,"git_blob_sha":gh(q.stdout),"git_body_source_commit":fixed}
  b=path.read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")}and gh(b)==row["git_blob_sha"],"whole same required body "+row["path"]);put(repo/row["path"],b);rows.append(row)
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C","GIT_AUTHOR_NAME":"HeptaTorch fixed checkout audit","GIT_AUTHOR_EMAIL":"fixture@example.invalid","GIT_COMMITTER_NAME":"HeptaTorch fixed checkout audit","GIT_COMMITTER_EMAIL":"fixture@example.invalid","GIT_AUTHOR_DATE":"2000-01-01T00:00:00Z","GIT_COMMITTER_DATE":"2000-01-01T00:00:00Z"}
 def git(args,data=None):
  p=subprocess.run(["/usr/bin/git","-C",str(repo),*args],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=3);need(p.returncode==0,"actual local Git process");return p.stdout
 git(["init","-q"])
 def tree(d):
  items=[]
  for f in sorted(d.iterdir(),key=lambda x:x.name):
   if f.name==".git":continue
   if f.is_dir():items.append("040000 tree "+tree(f)+"\t"+f.name+"\n")
   else:items.append("100644 blob "+git(["hash-object","-w","--stdin"],f.read_bytes()).decode().strip()+"\t"+f.name+"\n")
  return git(["mktree"],"".join(items).encode()).decode().strip()
 head=git(["commit-tree",tree(repo)],b"Complete additive v2 fixed68 preflight; no ref update.\n").decode().strip();need(git(["for-each-ref"])==b"","no local or remote ref mutation")
 argv=[sys.executable,"-I","-S","-B",str(repo/P/"VERIFY_CHECKOUT.v2.py"),"--repo",str(repo),"--head",head,"--output",str(a.output/"actual-preflight"),"--manifest-bytes",str(len(raw)),"--manifest-sha256",hashlib.sha256(raw).hexdigest()]
 t=time.monotonic();p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20,env={"PATH":"/usr/bin:/bin","LC_ALL":"C"});put(a.output/"stdout.bin",p.stdout);put(a.output/"stderr.bin",p.stderr)
 need(p.returncode==0 and p.stderr==b"","actual fixed preflight successful terminal")
 report=json.loads((a.output/"actual-preflight/REPORT.json").read_bytes());need(report["status"]=="PASS_WHOLE_FIXED_CHECKOUT_AND_ALL_AST_ONLY"and report["files"]==68 and report["complete_AST_files"]==42,"full unchanged population preflight")
 result={"status":"PASS_ALL68_WHOLE_SAME_COMMIT_CHECKOUT_AND_ACTUAL_PREFLIGHT_V2","files":rows,"new_local_unreferenced_commit":head,"no_ref_update":True,"actual_argv":argv,"exit_code":p.returncode,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(p.stdout),"stderr":pin(p.stderr),"preflight_wall_seconds":time.monotonic()-t,"total_wall_seconds":time.monotonic()-start,"source_VM_or_native_executed":False,"cgroup_qualification":False,"new_CI_started":False}
 put(a.output/"REPORT.json",enc(result));print(json.dumps({"status":result["status"],"report":pin(enc(result)),"head":head,"whole_files":len(rows)},sort_keys=True))
if __name__=="__main__":main()

