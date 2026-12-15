import ast,hashlib,importlib.util,json,os,stat,subprocess,sys
from pathlib import Path
payload=json.load(sys.stdin)
base=Path("/data/heptatorch-1b03-unified2191-layout-src-v2")
root=Path("/data/heptatorch-1b03-unified2191-fresh44-src-v1")
assert not root.exists();root.mkdir();(root/"staging-program.py").write_text(sys.argv[1])
(root/"staging-inputs.json").write_text(json.dumps(payload,sort_keys=True,indent=2)+"\n")
recovery=root/"git-recovery";recovery.mkdir();objects=recovery/"objects";objects.mkdir()
repo=Path("/home/qian-qi/heptatorch-1b03-run/repo");gitdir=repo/".git"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
index_before=read(gitdir/"index")[0];assert sha(index_before)=="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
env=dict(os.environ)
for key in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(key,None)
env.update(GIT_OPTIONAL_LOCKS="0",GIT_OBJECT_DIRECTORY=str(objects),GIT_ALTERNATE_OBJECT_DIRECTORIES=str(gitdir/"objects"),GIT_TERMINAL_PROMPT="0",PYTHONDONTWRITEBYTECODE="1")
steps=[]
def git(label,args,data=None):
 p=subprocess.run(["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",str(repo),*args],env=env,input=data,capture_output=True,timeout=1200)
 row=dict(label=label,argv=args,exit_code=p.returncode)
 for k in("stdout","stderr"):
  b=getattr(p,k);f=recovery/(label+"."+k);f.write_bytes(b);row[k]=dict(path=str(f),bytes=len(b),sha256=sha(b))
 steps.append(row);(recovery/"steps.json").write_text(json.dumps(steps,sort_keys=True,indent=2)+"\n")
 assert p.returncode==0,(label,p.stderr[-2000:])
 return p.stdout
head=git("00-head-before",["rev-parse","HEAD"]);assert head.strip()==b"9417890f015a84467737e4565abf0b009487eeeb"
for i,commit in enumerate((payload["git_commit"],payload["ci_main_commit"])):
 git("fetch-"+str(i),["fetch","--no-write-fetch-head","--filter=blob:none","--no-tags","origin",commit])
raw,base_id=read(base/"unified2191-layout-staging.json");assert sha(raw)=="82eb3ad4c1a60b9fbae497dbf6975c42cc617d23c9dae54033a510a30398cec7"
old=json.loads(raw)["files"];assert len(old)==491
files={}
for name,row in old.items():
 raw,current=read(base/name);assert current=={k:row[k]for k in("bytes","sha256","mode")},name
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(current["mode"])
 files[name]=dict(**current,source="complete_immutable_unified2191_layout_stage")
(root/"base-layout-staging.json").write_bytes(read(base/"unified2191-layout-staging.json")[0])
overlays=[]
for i,entry in enumerate(payload["files"]):
 name=entry["path"];p=Path(name);assert not p.is_absolute() and ".."not in p.parts and p.as_posix()==name
 raw=git("source-"+str(i).zfill(3),["cat-file","blob",payload["git_commit"]+":"+name])
 assert len(raw)==entry["bytes"],name
 if "sha256"in entry:assert sha(raw)==entry["sha256"],name
 blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest();assert blob==entry["git_blob_sha1"],name
 dest=root/name
 if name in files:overlays.append(dict(path=name,prior=files[name],changed=read(dest)[0]!=raw))
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);dest.chmod(0o644)
 files[name]=dict(**read(dest)[1],git_blob_sha1=blob,source=payload["git_commit"])
syntax=0
for name in files:
 if name.endswith(".py"):ast.parse(read(root/name)[0],filename=name);syntax+=1
checks=[]
for name in("tests/unified_autograd_fresh_v1/collect.py","tests/unified_autograd_fresh_v1/reference.py","tests/unified_autograd_fresh_v1/run.py","tests/unified_autograd_recorded_v1/run.py","tests/layout_autograd_v1/run.py"):
 p=subprocess.run([sys.executable,"-I","-S","-B",str(root/name),"--help"],cwd=root,capture_output=True,timeout=60,env=env)
 label="help-"+str(len(checks));d=root/"stage-checks";d.mkdir(exist_ok=True)
 for k in("stdout","stderr"):(d/(label+"."+k)).write_bytes(getattr(p,k))
 checks.append(dict(path=name,exit_code=p.returncode,stdout_bytes=len(p.stdout),stdout_sha256=sha(p.stdout),stderr_bytes=len(p.stderr),stderr_sha256=sha(p.stderr)))
 assert p.returncode==0 and not p.stderr,(name,p.stderr)
deps=payload["ci_paths"];check=git("ci-main-dependencies",["cat-file","--batch-check=%(objectname) %(objecttype) %(objectsize)"],"".join(payload["ci_main_commit"]+":"+p+"\n"for p in deps).encode())
lines=check.decode().splitlines();assert len(lines)==len(deps)
ci_deps=[dict(path=p,git_result=line)for p,line in zip(deps,lines)]
missing=[x for x in ci_deps if x["git_result"].endswith(" missing")]
assert git("99-head-after",["rev-parse","HEAD"])==head and read(gitdir/"index")[0]==index_before
for name,row in old.items():assert read(base/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
for name,row in files.items():assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
report=dict(status="PASS_COMPLETE_UNIFIED2191_FRESH44_SOURCE_STAGE",git_commit=payload["git_commit"],base_stage=base_id,base_source_files=491,source_files=len(files),files=files,published_input_files=len(payload["files"]),overlays=overlays,python_sources_parsed=syntax,help_checks=checks,base_all_files_unchanged=True,native_executed=False,canonical_default_runtime_changed=False,full_pytorch_rewrite_complete=False,shared_head=head.decode().strip(),shared_index_unchanged=True,git_steps=steps,ci_dependency_check=dict(commit=payload["ci_main_commit"],paths=ci_deps,missing=missing))
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(root/"unified2191-fresh44-staging.json").write_bytes(raw)
print(json.dumps(dict(status=report["status"],files=len(files),staging_bytes=len(raw),staging_sha256=sha(raw),python_sources_parsed=syntax,help_checks=len(checks),base_all_files_unchanged=True,ci_missing_paths=missing),sort_keys=True))
