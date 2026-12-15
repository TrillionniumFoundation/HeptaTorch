import ast,hashlib,json,os,stat,subprocess,sys
from pathlib import Path
payload=json.load(sys.stdin)
base=Path("/home/qian-qi/heptatorch-1b03-numeric485-current2019-src-v2/repository")
root=Path("/home/qian-qi/heptatorch-1b03-signbit97-original-src-v1")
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
git("fetch-original",["fetch","--no-write-fetch-head","--filter=blob:none","--no-tags","origin",payload["git_commit"]])
old={}
for p in sorted(base.rglob("*")):
 if p.is_dir():assert not p.is_symlink();continue
 b,pin=read(p);name=p.relative_to(base).as_posix();old[name]=pin
 dest=root/"repository"/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);dest.chmod(pin["mode"])
assert len(old)==494
files={k:dict(**v,source="frozen-numeric485-common2019-source-profile")for k,v in old.items()}
raw=git("batch-source-identities",["cat-file","--batch-check=%(objectname) %(objecttype) %(objectsize)"],"".join(payload["git_commit"]+":"+n+"\n"for n in payload["paths"]).encode())
identities=raw.decode().splitlines();assert len(identities)==len(payload["paths"])
overlays=[]
for i,(name,identity)in enumerate(zip(payload["paths"],identities)):
 fields=identity.split();assert len(fields)==3 and fields[1]=="blob",identity
 expected,size=fields[0],int(fields[2]);b=git("source-"+str(i).zfill(3),["cat-file","blob",expected])
 assert len(b)==size and hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==expected
 if name in payload["pins"]:
  pin=payload["pins"][name];assert len(b)==pin["bytes"] and sha(b)==pin["sha256"],name
 if name in payload["known_blobs"]:assert expected==payload["known_blobs"][name],name
 p=Path(name);assert not p.is_absolute() and ".."not in p.parts and p.as_posix()==name
 dest=root/"repository"/name
 if name in files:overlays.append(dict(path=name,old=files[name],bytes_changed=read(dest)[0]!=b))
 dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);dest.chmod(0o644)
 files[name]=dict(**read(dest)[1],git_blob_sha1=expected,source=payload["git_commit"])
for name,row in old.items():assert read(base/name)[1]==row
syntax=0
for name,row in files.items():
 b,pin=read(root/"repository"/name);assert pin=={k:row[k]for k in("bytes","sha256","mode")}
 if name.endswith(".py"):ast.parse(b,filename=name);syntax+=1
assert git("99-head-after",["rev-parse","HEAD"])==head and read(gitdir/"index")[0]==index_before
report=dict(status="PASS_SIGNBIT97_IMMUTABLE_SOURCE_RECOVERY_NOT_RUNTIME",git_commit=payload["git_commit"],files=files,source_files=len(files),base_files=old,base_files_unchanged=True,overlays=overlays,git_steps=steps,shared_head=head.decode().strip(),shared_index_unchanged=True,source_changes_for_runtime=0,native_executed=False,Torch_executed=False,python_sources_parsed=syntax)
b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(root/"staging.json").write_bytes(b)
print(json.dumps(dict(status=report["status"],files=len(files),staging_sha256=sha(b),staging_bytes=len(b),original_git_paths=len(payload["paths"]),all_git_commands_recorded=len(steps)),sort_keys=True))
