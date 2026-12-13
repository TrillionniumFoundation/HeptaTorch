#!/usr/bin/env python3
"""Read back a published commit using normal Git and an isolated scratch index."""
import argparse,hashlib,json,os,re,shutil,stat,subprocess,sys,time,traceback,urllib.parse
from pathlib import Path,PurePosixPath
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";O=None;WATCH={};PROCESSES=[];GIT=None;ENV=None;PLAN=None;COMMIT=None
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def read(path,pin=None,amount=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable complete regular input "+str(path))
 need(pin is None or sha(raw)==pin,"complete SHA256 "+str(path));need(amount is None or len(raw)==amount,"complete size "+str(path))
 value=dict(bytes=len(raw),sha256=sha(raw));need(str(path)not in WATCH or WATCH[str(path)]==value,"one frozen input identity")
 WATCH[str(path)]=value;return raw
def write(path,raw):
 with path.open("xb")as f:f.write(raw)
def save(path,value):write(path,(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def git(label,args,data=None,timeout=120,check=True,env=None):
 command=[GIT,*args];started=time.monotonic();record=dict(label=label,argv=command,timeout_seconds=timeout,stdin_bytes=0 if data is None else len(data),stdin_sha256=None if data is None else sha(data))
 try:
  process=subprocess.run(command,input=data,capture_output=True,cwd=R,env=env or ENV,timeout=timeout)
  stdout,stderr=process.stdout,process.stderr;record.update(exit_code=process.returncode,timed_out=False)
 except subprocess.TimeoutExpired as error:
  stdout,stderr=error.stdout or b"",error.stderr or b"";record.update(exit_code=None,timed_out=True)
  write(O/(label+".stdout"),stdout);write(O/(label+".stderr"),stderr);record.update(stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr),seconds=time.monotonic()-started);PROCESSES.append(record);raise
 write(O/(label+".stdout"),stdout);write(O/(label+".stderr"),stderr)
 record.update(stdout_bytes=len(stdout),stdout_sha256=sha(stdout),stderr_bytes=len(stderr),stderr_sha256=sha(stderr),seconds=time.monotonic()-started);PROCESSES.append(record)
 if check:need(process.returncode==0,"ordinary git failed: "+label)
 return process.returncode,stdout,stderr
def ref(label,branch):
 code,out,err=git(label,["ls-remote","--heads","origin","refs/heads/"+branch],timeout=90)
 rows=out.decode().splitlines();need(len(rows)==1,"one exact remote branch")
 pieces=rows[0].split();need(len(pieces)==2 and re.fullmatch("[0-9a-f]{40}",pieces[0])and pieces[1]=="refs/heads/"+branch,"exact remote reference")
 return pieces[0]
def tree_rows(raw):
 rows={}
 for record in raw.split(b"\0"):
  if not record:continue
  meta,path=record.split(b"\t",1);mode,kind,digest=meta.decode().split();name=path.decode()
  need(name not in rows,"unique complete Git tree entry");rows[name]=dict(mode=mode,type=kind,sha=digest)
 return rows
def main():
 global O,GIT,ENV,PLAN,COMMIT
 ap=argparse.ArgumentParser();ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--expected-plan-sha256",required=True);ap.add_argument("--expected-self-sha256",required=True);ap.add_argument("--expected-published-commit",required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args();COMMIT=args.expected_published_commit;need(re.fullmatch("[0-9a-f]{40}",COMMIT),"actual published commit")
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated publisher")
 self_raw=read(Path(__file__).resolve(),args.expected_self_sha256);plan_raw=read(args.plan,args.expected_plan_sha256);plan=json.loads(plan_raw);PLAN=plan
 need(plan["schema"]=="heptatorch.verified-ordinary-git-publication-plan.v1"and plan["repository_full_name"]=="TrillionniumFoundation/HeptaTorch"and plan["repository_root"]==str(R),"explicit repository plan")
 need(plan["branch"]=="codex/hia-native-20261210-closure"and plan["push_authorized"]is True and plan["force"]is False and plan["main_worktree_and_index_must_remain_unchanged"]is True,"authorized nonforced branch and isolated index")
 O=args.output;need(O.parent==B/"publication-git","bounded publication output");O.mkdir(parents=True,exist_ok=False)
 write(O/"complete-plan.json",plan_raw);write(O/"complete-publisher.py",self_raw)
 GIT=shutil.which("git");need(GIT is not None,"installed Git")
 ENV=dict(os.environ);ENV.update(GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="Never",GIT_OPTIONAL_LOCKS="0")
 for key in ("GIT_TRACE","GIT_TRACE_CURL","GIT_CURL_VERBOSE","GIT_TRACE_PACKET"):ENV.pop(key,None)
 if "GIT_SSH_COMMAND"not in ENV:ENV["GIT_SSH_COMMAND"]="ssh -oBatchMode=yes -oConnectTimeout=10"

 origin=subprocess.run([GIT,"config","--get","remote.origin.url"],cwd=R,env=ENV,capture_output=True,timeout=15)
 need(origin.returncode==0,"existing origin required");url=origin.stdout.decode().strip()
 if "://"in url:
  parsed=urllib.parse.urlsplit(url);need(parsed.scheme=="https"and parsed.hostname=="github.com"and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment,"ordinary credential-free configured GitHub origin URL")
  remote_path=parsed.path.lstrip("/")
 else:
  endpoint,remote_path=url.split(":",1);need(endpoint in ("git@github.com","github.com"),"existing normal Git SSH origin")
 need(remote_path.removesuffix(".git")=="TrillionniumFoundation/HeptaTorch","origin is requested repository")
 git("git-version",["--version"]);initial_head=git("local-head-before",["rev-parse","--verify","HEAD"])[1].decode().strip()
 main_index_path=Path(git("main-index-path",["rev-parse","--git-path","index"])[1].decode().strip())
 if not main_index_path.is_absolute():main_index_path=R/main_index_path
 original_index=main_index_path.read_bytes()if main_index_path.exists()else None
 def index_preserved():
  now=main_index_path.read_bytes()if main_index_path.exists()else None
  return now==original_index
 entries=plan["entries"];need(entries and len(entries)<=4096,"bounded explicit publication leaves")
 declared={};payload={}
 for e in entries:
  path=e["path"];relative=PurePosixPath(path)
  need(isinstance(path,str)and str(relative)==path and not relative.is_absolute()and ".."not in relative.parts and ".git"not in relative.parts and not any(c in path for c in "\0\n\r\t"),"canonical published path")
  need(path not in declared and e["type"]=="blob"and e["mode"]in ("100644","100755")and type(e["bytes"])is int and e["bytes"]>=0,"unique ordinary blob leaf")
  need(("input_path"in e)!=("content"in e),"exactly one complete payload source")
  raw=read(Path(e["input_path"]),e["sha256"],e["bytes"])if"input_path"in e else e["content"].encode()
  need(len(raw)==e["bytes"]and sha(raw)==e["sha256"]and blob(raw)==e["git_blob_sha1"],"whole original bytes and Git identity "+path)
  declared[path]=e;payload[path]=raw
 represented=set()
 for package in plan["package_roots"]:
  root=Path(package["root"]);need(root.is_absolute()and str(root).startswith(str(B)+"/"),"declared package root")
  manifest=json.loads(read(Path(package["manifest_path"]),package["manifest_sha256"]))
  tree=json.loads(read(Path(package["tree_path"]),package["tree_sha256"]))
  rows=manifest[package["manifest_files_key"]];need(len(rows)==len(tree)==package["payload_count"],"complete package manifest/tree census")
  manifest_by_path={m["path"]:m for m in rows};need(len(manifest_by_path)==len(rows),"unique complete manifest")
  for item in tree:
   path=item["path"];need(path in manifest_by_path and path in declared and path not in represented,"one complete packaged leaf")
   e=declared[path];m=manifest_by_path[path]
   need(e.get("input_path")==str(root/"payload"/path),"explicit physical package path")
   need(item["mode"]==e["mode"]and item["type"]==e["type"],"exact package tree mode/type")
   need(all(m[k]==e[k]for k in ("path","mode","bytes","sha256","git_blob_sha1")),"whole manifest leaf commitment")
   if "content"in item:need(item["content"].encode()==payload[path],"entire inline tree payload")
   else:need(item["sha"]==e["git_blob_sha1"],"binary tree payload Git SHA")
   represented.add(path)
 # Direct source manifests bind existing source paths without copying the package.
 # Their complete identities are reviewed separately and pinned in this plan.
 for direct in plan.get("direct_source_manifests", []):
  manifest_path = Path(direct["manifest_path"])
  need(manifest_path.is_absolute() and str(manifest_path).startswith(str(B) + "/continuation-inputs/"), "bounded direct source manifest")
  manifest = json.loads(read(manifest_path, direct["manifest_sha256"], direct["manifest_bytes"]))
  need(manifest["schema"] == "heptatorch.direct-physical-publication-sources.v1", "explicit direct source schema")
  rows = manifest["files"]
  need(len(rows) == direct["payload_count"] and len({m["path"] for m in rows}) == len(rows), "complete unique direct source population")
  for m in rows:
   path = m["path"]
   need(path in declared and path not in represented, "one complete direct source leaf")
   e = declared[path]; source_path = Path(m["source_path"])
   need(source_path.is_absolute() and str(source_path).startswith(str(B) + "/") and source_path.resolve(strict=True) == source_path, "bounded ordinary direct source path")
   need(e.get("input_path") == str(source_path), "exact reviewed direct source path")
   need(all(m[k] == e[k] for k in ("path", "mode", "type", "bytes", "sha256", "git_blob_sha1")), "complete direct source commitment")
   need(stat.S_IMODE(source_path.lstat().st_mode) == m["source_mode"], "exact reviewed source physical mode")
   represented.add(path)
 need(represented=={e["path"]for e in entries if"input_path"in e},"all physical inputs are in complete reviewed packages or direct source manifests")
 save(O/"verified-payloads.json",[{k:e[k]for k in ("path","mode","bytes","sha256","git_blob_sha1")}for e in entries])
 branch=plan["branch"];parent=plan["expected_parent"]
 need(ref("remote-before-fetch",branch)==COMMIT,"actual published remote reference")
 need(shutil.disk_usage(R).free>2*(1<<30),"at least2GiB remaining before ordinary Git transfer")
 print(json.dumps(dict(stage="ordinary-git-fetch-reviewed-parent",parent=parent,leaves=len(entries))),flush=True)
 git("fetch-reviewed-parent",["fetch","--no-tags","--no-write-fetch-head","--negotiation-tip="+parent,"origin","refs/heads/"+branch],timeout=1800)
 actual_tree=git("parent-tree",["rev-parse",parent+"^{tree}"])[1].decode().strip()
 need(actual_tree==plan["expected_base_tree"],"complete original parent tree")
 original_tree=tree_rows(git("whole-parent-tree",["ls-tree","-r","-z",actual_tree])[1])
 ENV["GIT_INDEX_FILE"]=str(O/"publication.index")
 git("isolated-index-read-parent",["read-tree",parent])
 for number,e in enumerate(entries):
  actual=git("blob-%04d"%number,["cat-file","blob",e["git_blob_sha1"]])[1]
  need(actual==payload[e["path"]]and sha(actual)==e["sha256"]and blob(actual)==e["git_blob_sha1"],"whole actual published blob "+e["path"])
 index_data=b"".join((e["mode"]+" "+e["git_blob_sha1"]+"\t"+e["path"]).encode()+b"\0"for e in entries)
 git("isolated-index-add-reviewed-leaves",["update-index","-z","--index-info"],data=index_data)
 result_tree=git("write-exact-result-tree",["write-tree"])[1].decode().strip()
 need(result_tree==plan["expected_result_tree"],"entire independently computed result tree")
 candidate_tree=tree_rows(git("whole-result-tree",["ls-tree","-r","-z",result_tree])[1])
 expected=dict(original_tree)
 for e in entries:expected[e["path"]]=dict(mode=e["mode"],type="blob",sha=e["git_blob_sha1"])
 need(candidate_tree==expected,"every entire unchanged sibling and all selected leaves preserved")
 need(index_preserved(),"shared index bytes remain unchanged")

 commit_raw=git("complete-published-commit",["cat-file","commit",COMMIT])[1]
 need(hashlib.sha1(("commit %d\0"%len(commit_raw)).encode()+commit_raw).hexdigest()==COMMIT,"whole actual published commit Git identity")
 need(commit_raw.startswith(("tree "+result_tree+"\nparent "+parent+"\n").encode())and commit_raw.split(b"\n\n",1)[0].count(b"\nparent ")==1,"exact published tree and sole original parent")
 need(commit_raw.split(b"\n\n",1)[1]==plan["commit_message"].encode(),"complete literal commit message")
 save(O/"published-commit.json",dict(commit=COMMIT,parent=parent,tree=result_tree,full_commit_sha256=sha(commit_raw)))
 changed=git("exact-change-census",["diff-tree","--no-commit-id","--name-only","-r","-z",parent,COMMIT])[1]
 changed_names={p.decode()for p in changed.split(b"\0")if p}
 need(changed_names and changed_names<=set(declared),"only reviewed paths changed")
 confirmed=ref("remote-after-complete-readback",branch);code=None
 need(confirmed==COMMIT,"remote head stable through complete readback")
 need(index_preserved(),"shared index unchanged")
 need(git("local-head-after-readback",["rev-parse","--verify","HEAD"])[1].decode().strip()==initial_head,"shared local HEAD unchanged")
 for path,entry in list(WATCH.items()):need(len(read(Path(path),entry["sha256"],entry["bytes"]))==entry["bytes"],"all approved source inputs unchanged")
 save(O/"complete-inputs.json",WATCH);save(O/"complete-processes.json",PROCESSES)
 report=dict(status="PASS_COMPLETE_PUBLISHED_GIT_OBJECT_READBACK",repository=plan["repository_full_name"],branch=branch,parent=parent,tree=result_tree,commit=COMMIT,remote_ref_readback=confirmed,push_client_exit=code,force=False,leaves=len(entries),changed_paths=sorted(changed_names),all_complete_payload_sha256_and_git_identities_verified=True,entire_original_and_result_trees_compared=True,all_unchanged_siblings_preserved=True,main_index_bytes_unchanged=True,main_local_HEAD_unchanged=True,working_tree_checkout_requested=False,credentials_or_configuration_changed_by_controller=False,complete_inputs_unchanged=True,inputs=WATCH,processes=PROCESSES,source_gate_results_reused_only_from_bound_actual_receipts=True)
 save(O/"report.json",report);print(json.dumps({k:report[k]for k in ("status","commit","parent","tree","leaves","push_client_exit","main_index_bytes_unchanged","main_local_HEAD_unchanged")}),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O is not None and O.exists():
   if not(O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL_PUBLICATION_READBACK_RETAINED",created_commit=COMMIT,traceback=traceback.format_exc(),processes=PROCESSES,automatic_retry=False))
  raise
