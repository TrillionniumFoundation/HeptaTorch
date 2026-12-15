"""Read every published source and recorded Git stream without repeating a push."""
import hashlib,json,os,stat,subprocess,sys
from pathlib import Path
P=json.load(sys.stdin)
BASE=Path("/data/heptatorch-1b03-half-shared-reference-publication-v3")
OUT=BASE/"publication-proof-v1";assert not OUT.exists();OUT.mkdir()
REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
HEAD="9417890f015a84467737e4565abf0b009487eeeb"
INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
COMMIT="73dc31ea9c3810cc60eaa68168149bd8c1bc7946"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink()
 raw=p.read_bytes();b=p.lstat()
 assert all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 return raw
def dump(path,v):
 with path.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def pin(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw))
(OUT/"readback.py").write_text(P["self_source"])
a=P["authority"]
assert a["status"]["state"]=="succeeded"and a["status"]["exit_code"]==0
assert a["status"]["output_complete"]and a["status"]["output_durable"]
assert a["streams"]["stdout"]["eof"]and a["streams"]["stderr"]["eof"]and a["streams"]["stderr"]["size"]==0
report_raw=read(BASE/"publication/report.json");r=json.loads(report_raw)
assert sha(report_raw)=="ec099c7c031782e0a58806759643dfe3ea02b3a5463f39ecd50791228bcb5241"
assert r["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and r["commit"]==r["remote_readback"]==COMMIT
assert r["checkout_head_before"]==r["checkout_head_after"]==HEAD
assert r["real_index_before"]==r["real_index_after"]and r["real_index_after"]["sha256"]==INDEX
assert r["shared_worktree_not_modified"]and r["push_exit_code"]==0
streams=[]
expected=set()
for index,step in enumerate(r["steps"]):
 row=dict(index=index,argv=step["argv"],exit_code=step["exit_code"],channels={})
 assert step["exit_code"]==0
 for name in("stdout","stderr"):
  filename=str(index).zfill(3)+"."+name;expected.add(filename)
  raw=read(BASE/"publication/git-streams"/filename)
  assert len(raw)==step[name+"_bytes"]and sha(raw)==step[name+"_sha256"]
  row["channels"][name]=dict(bytes=len(raw),sha256=sha(raw),bytes_hex=raw.hex())
 streams.append(row)
assert {p.name for p in(BASE/"publication/git-streams").iterdir()}==expected
for row in r["staged"]:
 raw=read(row["source"]);assert len(raw)==row["bytes"]and sha(raw)==row["sha256"]
 oid=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
 assert oid==row["git_blob_sha1"]
environment=dict(os.environ)
for key in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):environment.pop(key,None)
environment.update(GIT_OBJECT_DIRECTORY=str(BASE/"git-objects"),
 GIT_ALTERNATE_OBJECT_DIRECTORIES=str(REPO/".git/objects"),GIT_TERMINAL_PROMPT="0")
readonly=[]
def git(*args):
 p=subprocess.run(["git","-C",str(REPO),*args],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=environment,timeout=120)
 readonly.append(dict(argv=list(args),exit_code=p.returncode,stdout_hex=p.stdout.hex(),stderr_hex=p.stderr.hex(),
                      stdout_sha256=sha(p.stdout),stderr_sha256=sha(p.stderr)))
 assert p.returncode==0
 return p.stdout
assert git("rev-parse","HEAD").decode().strip()==HEAD
assert sha(read(REPO/".git/index"))==INDEX
assert git("ls-remote","--heads","origin","refs/heads/"+r["branch"]).decode()==COMMIT+"\trefs/heads/"+r["branch"]+"\n"
tree=git("ls-tree","-r","--full-tree",COMMIT,"--","evidence/common2019-half-shared-reference-complete")
actual={}
for line in tree.decode().splitlines():
 left,path=line.split("\t");mode,kind,oid=left.split();assert mode=="100644"and kind=="blob"
 assert path not in actual;actual[path]=oid
assert actual=={x["path"]:x["git_blob_sha1"]for x in r["staged"]}
assert git("rev-parse","HEAD").decode().strip()==HEAD and sha(read(REPO/".git/index"))==INDEX
process_raw=read(BASE/"git-source/publisher-process.json");process=json.loads(process_raw)
assert process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]
for name in("stdout","stderr"):
 raw=read(BASE/("git-source/publisher."+name));assert pin(BASE/("git-source/publisher."+name))==process[name]
 assert raw==bytes.fromhex(a["streams"][name]["bytes_hex"])
(OUT/"publication-report.json").write_bytes(report_raw);(OUT/"publisher-process.json").write_bytes(process_raw)
dump(OUT/"authority.json",a);dump(OUT/"all-recorded-git-streams.json",dict(steps=streams,readonly_rechecks=readonly))
proof=dict(schema="heptatorch.half4066.complete-publication-proof.v1",status="PASS_ALL_RECORDED_GIT_STREAMS_AND_REMOTE_OBJECTS",
 commit=COMMIT,tree=r["tree"],branch=r["branch"],files=r["staged"],original_files=9508,
 recorded_git_steps=len(streams),complete_original_recorded_streams=2*len(streams),
 additional_readonly_commands=len(readonly),all_declared_file_bytes_SHA256_and_git_blob_identities_rechecked=True,
 exact_remote_ref_and_entire_subtree_rechecked=True,shared_HEAD_and_real_index_unchanged=True,
 bootstrap_rev_parse_calls_outside_original_recording=2,bootstrap_raw_streams_claimed_available=False,
 native_qualification_inferred=False)
dump(OUT/"proof.json",proof)
print(json.dumps(dict(status=proof["status"],commit=COMMIT,recorded_git_steps=len(streams),
 files={p.name:pin(p)for p in sorted(OUT.iterdir())if p.is_file()}),sort_keys=True),flush=True)
