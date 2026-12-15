import ast,hashlib,importlib.util,json,stat,subprocess,sys
from pathlib import Path
payload=json.load(sys.stdin)
base=Path("/data/heptatorch-1b03-unified2191-src-v1")
root=Path("/data/heptatorch-1b03-unified2191-layout-src-v2")
assert not root.exists();root.mkdir();(root/"staging-program.py").write_text(sys.argv[1])
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p)
 b=p.read_bytes();t=p.lstat()
 assert(s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
 return b,dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(s.st_mode))
raw,identity=read(base/"unified2191-staging.json");assert identity["sha256"]=="24f40639704172082827541fdfe186023b2329cc714416dabb2fbd054f5bb03c"
old=json.loads(raw)["files"];assert len(old)==488
files={};overlays=[]
for name,row in old.items():
 raw,current=read(base/name);assert current=={k:row[k]for k in("bytes","sha256","mode")},name
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);p.chmod(current["mode"])
 files[name]=dict(**current,source="complete_immutable_unified2191_build_stage")
(root/"base2191-staging.json").write_bytes(read(base/"unified2191-staging.json")[0])
for entry in payload["files"]:
 name=entry["path"];p=Path(name);assert not p.is_absolute()and".."not in p.parts and p.as_posix()==name
 raw=entry["content"].encode();blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
 assert blob==entry["git_blob_sha1"],name
 destination=root/name
 if name in files:overlays.append(dict(path=name,prior=files[name],changed=read(destination)[0]!=raw))
 destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(raw);destination.chmod(0o644)
 files[name]=dict(**read(destination)[1],git_blob_sha1=blob,source="published_git_input")
assert len(files)==491
syntax=0
for name in files:
 if name.endswith(".py"):ast.parse(read(root/name)[0],filename=name);syntax+=1
checks=[]
for name in("tests/rankn_expand_v1/run.py","tests/rankn_expand_v1/owner_replay.py","tests/rankn_expand_v1/reference.py","tests/rankn_expand_v1/review.py","tests/rankn_repeat_v1/reference.py","tests/rankn_repeat_v1/native.py","tests/repeat_empty_guard_v1/reference.py","tests/repeat_empty_guard_v1/native.py","tests/rankn_unfold_v1/native.py","tests/rankn_unfold_v1/reference.py","tests/unified_autograd_isolation_v1/run.py"):
 p=subprocess.run([sys.executable,"-I","-S","-B",str(root/name),"--help"],cwd=root,capture_output=True,timeout=60)
 checks.append(dict(path=name,exit_code=p.returncode,stdout_bytes=len(p.stdout),stdout_sha256=sha(p.stdout),stderr=p.stderr.decode()))
 assert p.returncode==0 and not p.stderr,(name,p.stderr)
reference_sources={}
for package in("rankn_expand_v1","rankn_unfold_v1"):
 p=root/"tests"/package/"reference.py";spec=importlib.util.spec_from_file_location("stage_"+package,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 reference_sources[package]=m.source_identities(root)if package=="rankn_expand_v1"else m.source_identities()
for name,row in old.items():assert read(base/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
for name,row in files.items():assert read(root/name)[1]=={k:row[k]for k in("bytes","sha256","mode")}
report=dict(status="PASS_COMPLETE_UNIFIED2191_LAYOUT_SOURCE_STAGE",git_commit=payload["git_commit"],base_stage=identity,base_source_files=488,source_files=len(files),files=files,published_input_files=len(payload["files"]),overlays=overlays,python_sources_parsed=syntax,help_checks=checks,reference_sources=reference_sources,base_all_files_unchanged=True,native_executed=False,canonical_default_runtime_changed=False,full_pytorch_rewrite_complete=False)
raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(root/"unified2191-layout-staging.json").write_bytes(raw)
print(json.dumps(dict(status=report["status"],files=len(files),staging_bytes=len(raw),staging_sha256=sha(raw),python_sources_parsed=syntax,help_checks=len(checks),base_all_files_unchanged=True),sort_keys=True))
