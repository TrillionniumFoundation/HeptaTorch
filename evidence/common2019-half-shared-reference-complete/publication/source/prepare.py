import ast,hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
P=json.load(sys.stdin)
BASE=Path("/data/heptatorch-1b03-half-shared-reference-publication-v3")
S=BASE/"git-source";assert not S.exists();S.mkdir()
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return raw
def pin(p):
 r=read(p);return dict(bytes=len(r),sha256=hashlib.sha256(r).hexdigest())
def dump(p,v):
 with Path(p).open("x")as f:json.dump(v,f,indent=2,sort_keys=True,allow_nan=False);f.write("\n")
for name,key in(("publisher.py","publisher"),("original_publisher.py","original_publisher"),("prepare.py","self_source")):
 raw=P[key].encode();ast.parse(raw);(S/name).write_bytes(raw)
assert pin(S/"publisher.py")["sha256"]==P["inverse"]["current_sha256"]
restored=P["publisher"]
for before,after in reversed(P["inverse"]["substitutions"]):restored=restored.replace(after,before)
assert restored==P["original_publisher"] and hashlib.sha256(restored.encode()).hexdigest()==P["inverse"]["original_sha256"]
dump(S/"publisher-scope-inverse.json",P["inverse"]);dump(S/"archive-authority.json",P["authority"])
a=P["authority"];assert a["status"]["state"]=="succeeded"and a["status"]["exit_code"]==0 and a["status"]["output_complete"]and a["status"]["output_durable"]
assert a["streams"]["stdout"]["eof"]and a["streams"]["stderr"]["eof"]and a["streams"]["stderr"]["size"]==0
declared=[
 ("complete.tar.xz",BASE/"archive/complete.tar.xz",16088552,"bccaa2f5c0417a18ac5b5ea001471845a3852112d61767356ed1306ae8160e56"),
 ("files.json",BASE/"archive/files.json",3306974,"eddb1b1b346753238dd72ee710dccaf5a6f9b169de5ee6499bd77deb039b878f"),
 ("archive-receipt.json",BASE/"archive/archive-receipt.json",1076,"9c597a442946f5ee0a12da09fbe391c5de1207bf6a7c3828e59776f51aa1a14d")]
files=[]
for target,path,size,digest in declared:
 assert pin(path)==dict(bytes=size,sha256=digest)
 files.append(dict(path="evidence/common2019-half-shared-reference-complete/"+target,source=str(path),bytes=size,sha256=digest))
summary=BASE/"qualification-summary.json"
assert pin(summary)["sha256"]=="4828fa218559c2860907dd1a11f9923ed75866c79ddfd8f46b13084e689073cf"
files.append(dict(path="evidence/common2019-half-shared-reference-complete/qualification-summary.json",source=str(summary),**pin(summary)))
for path in sorted(S.iterdir()):
 if path.is_file():files.append(dict(path="evidence/common2019-half-shared-reference-complete/publication/source/"+path.name,source=str(path),**pin(path)))
dump(S/"manifest.json",dict(schema="heptatorch.explicit-files.v1",files=files))
argv=[sys.executable,"-I","-S","-B",str(S/"publisher.py"),"--repository","/home/qian-qi/heptatorch-1b03-run/repo",
 "--manifest",str(S/"manifest.json"),"--output",str(BASE/"publication"),"--objects",str(BASE/"git-objects"),
 "--parent","11cfdacc7e20305f33943d5e1676fc73cde73ff2","--branch","codex/hia-common2019-half-shared-reference-raw-20261215",
 "--message","Publish complete original4066 shared Half reference evidence and retained archive failures","--create-branch"]
start=time.monotonic();proc=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
(S/"publisher.stdout").write_bytes(proc.stdout);(S/"publisher.stderr").write_bytes(proc.stderr)
dump(S/"publisher-process.json",dict(argv=argv,exit_code=proc.returncode,elapsed_seconds=time.monotonic()-start,
 stdout=pin(S/"publisher.stdout"),stderr=pin(S/"publisher.stderr"),stdout_EOF=True,stderr_EOF=True))
assert proc.returncode==0,(proc.returncode,proc.stderr.decode("utf8","replace"))
report=json.loads(read(BASE/"publication/report.json"))
assert report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and report["remote_readback"]==report["commit"]
assert report["checkout_head_before"]==report["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"
assert report["real_index_before"]==report["real_index_after"]and report["shared_worktree_not_modified"]
print(proc.stdout.decode(),end="",flush=True)
