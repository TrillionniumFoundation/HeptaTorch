"""Read every Unary1552 publication stream and all remote blob bytes in a fresh object store."""
import hashlib,json,os,stat,subprocess,sys,time
from pathlib import Path
P=json.load(sys.stdin)
BASE=Path("/data/heptatorch-1b03-half-unary1552-complete-publication-v1")
OUT=BASE/"publication-proof-v2"
REPO=Path("/home/qian-qi/heptatorch-1b03-run/repo")
HEAD="9417890f015a84467737e4565abf0b009487eeeb"
INDEX="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
PARENT="3a1d5aa6d8e89814b7a3afebf633658bb7d07f20"
COMMITS=("2e7e1a58c66c834aad11767abf34e56596b3e5ad","b79800666445587bff2c2650cb04785d848df5a4")
TREES=("01b9d8cd6c87bc435f5fcc34aa4a881556328942","27b2d318edfccbd78f783cd57949df69822035be")
BRANCH="codex/hia-common2019-half-unary1552-raw-20261215"
PREFIX="evidence/common2019-half-unary1552-complete/"
REPORT_SHAS=("0efe7537fa331726da1d6d625abc340f2063ddd1f991e75492023099044f5cd8","3f9935d7bbb9a2a2ea40a619b4cbd83e67ab84bb1f9c1be18c68093978148891")
def need(v,m):
 if not v:raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary full file "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable complete file")
 return raw
def pin(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw))
def write(path,raw):
 with Path(path).open("xb")as f:f.write(raw)
 need(read(path)==raw,"written full evidence readback")
def dump(path,v):write(path,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"complete enabled predicates")
fs=os.statvfs(BASE);need(fs.f_bavail*fs.f_frsize>=10*(1<<30)+1024*(1<<20),"fresh remote objects/streams plus10GiB reserve")
need(not OUT.exists(),"new immutable independent reader");OUT.mkdir();write(OUT/"readback.py",P["self_source"].encode())
for label,key in(("status","authority_status_text"),("streams","authority_streams_text")):write(OUT/("publisher-authority-"+label+".json"),P[key].encode())
a=json.loads(P["authority_status_text"]);streams=json.loads(P["authority_streams_text"])
need(a["job_id"]==streams["job_id"]=="1a27be80335-10ced-1eb7b"and a["state"]=="succeeded"and a["exit_code"]==0
 and a["output_complete"]and a["output_durable"]and not a["timed_out"],"actual complete successful publisher")
for channel in("stdout","stderr"):
 row=streams[channel];raw=bytes.fromhex(row["bytes_hex"])
 need(row["offset"]==0 and row["eof"]and row["size"]==row["next_offset"]==len(raw)and raw==row["text"].encode(),"full authority stream")
 need(a["log_bytes"][channel]["seen"]==a["log_bytes"][channel]["stored"]==len(raw)and a["log_synced"][channel]
  and not a["log_truncated"][channel]and not a["log_errors"][channel],"fully durable original stream")
need(streams["stdout"]["size"]==1783 and streams["stderr"]["size"]==0,"exact outer full streams")
summary_raw=read(BASE/"publication-summary.json");summary=json.loads(summary_raw)
need(sha(summary_raw)=="6c6165541193282e867c8bc121fb1ac2e3065ccb1092075c6fe3556f7e1c2dec","whole original summary")
need(summary["status"]=="PASS_COMPLETE_ARCHIVE_AND_METADATA_PUBLISHED"and summary["final_commit"]==COMMITS[1]
 and summary["parts"]==13 and summary["total_published_files"]==22 and summary["total_published_bytes"]==96546471,"exact full original population")
lines=[json.loads(s)for s in streams["stdout"]["text"].splitlines()]
need(len(lines)==3 and lines[2]==summary,"whole outer stdout equals actual summary");write(OUT/"publication-summary.json",summary_raw)
all_files=[];original_steps=[];all_paths=set()
for number in range(2):
 directory=BASE/("publication-%03d"%number);raw=read(directory/"report.json");r=json.loads(raw)
 need(sha(raw)==REPORT_SHAS[number]and r["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"
  and r["commit"]==r["remote_readback"]==COMMITS[number]and r["tree"]==TREES[number]
  and r["parent"]==(PARENT if number==0 else COMMITS[0])and r["expected_remote"]==(None if number==0 else COMMITS[0]),
  "whole exact two-publication chain and leases")
 need(r["branch"]==BRANCH and r["push_exit_code"]==0 and r["checkout_head_before"]==r["checkout_head_after"]==HEAD
  and r["real_index_before"]==r["real_index_after"]and r["real_index_after"]["sha256"]==INDEX
  and r["shared_worktree_not_modified"]and not r["half_cohort_native_qualified_by_publisher"],"original checkout and publisher scope")
 need(lines[number]==dict(commit=COMMITS[number],files=16 if number==0 else 6,segment=number,status=r["status"],tree=TREES[number]),"entire per-publication stdout")
 need(len(r["steps"])==(44 if number==0 else 24)and len(r["staged"])==len(r["files"])==(16 if number==0 else 6),"whole original command/file population")
 expected_streams=set()
 for index,step in enumerate(r["steps"]):
  need(step["exit_code"]==0,"all original Git commands completed0")
  item=dict(publication=number,index=index,argv=step["argv"],exit_code=0,channels={})
  for channel in("stdout","stderr"):
   name="%03d.%s"%(index,channel);expected_streams.add(name);data=read(directory/"git-streams"/name)
   need(len(data)==step[channel+"_bytes"]and sha(data)==step[channel+"_sha256"],"all complete original recorded Git bytes")
   item["channels"][channel]=dict(bytes=len(data),sha256=sha(data),bytes_hex=data.hex())
  original_steps.append(item)
 need({p.name for p in(directory/"git-streams").iterdir()}==expected_streams,"no missing or extra recorded Git stream")
 for row,item in zip(r["staged"],r["files"]):
  need(row["path"]not in all_paths and row["path"].startswith(PREFIX),"unique complete exact scope");all_paths.add(row["path"])
  data=read(row["source"])
  need(len(data)==row["bytes"]==item["bytes"]and sha(data)==row["sha256"]==item["sha256"]
   and row["path"]==item["path"]and row["source"]==item["source"],"every complete original staged file")
  need(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==row["git_blob_sha1"],"complete original Git blob")
  all_files.append(row)
 path=BASE/"git-source"/("publisher-%03d-process.json"%number);process=json.loads(read(path))
 need(process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"],"actual complete original child")
 for channel in("stdout","stderr"):
  source=BASE/"git-source"/("publisher-%03d.%s"%(number,channel));need(pin(source)==process[channel],"complete child stream")
  write(OUT/("publisher-%03d.%s"%(number,channel)),read(source))
 need(read(BASE/"git-source"/("publisher-%03d.stderr"%number))==b"","whole child stderr empty")
 write(OUT/("publication-%03d-report.json"%number),raw);write(OUT/("publisher-%03d-process.json"%number),read(path))
need(len(all_files)==22 and len(original_steps)==68,"entire two-segment corpus")
dump(OUT/"all-original-recorded-git-streams.json",dict(steps=original_steps,complete_streams=136,
 bootstrap_rev_parse_commands_per_publication=2,bootstrap_raw_streams_claimed_available=False))
env=dict(os.environ)
for k in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):env.pop(k,None)
env["GIT_TERMINAL_PROMPT"]="0"
commands=[];command_directory=OUT/"remote-command-streams";command_directory.mkdir()
def command(argv,timeout=1800):
 index=len(commands);out=command_directory/("%03d.stdout"%index);err=command_directory/("%03d.stderr"%index);start=time.monotonic()
 with out.open("xb")as stdout,err.open("xb")as stderr:p=subprocess.run(argv,stdout=stdout,stderr=stderr,env=env,timeout=timeout)
 row=dict(index=index,argv=argv,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,
  stdout=pin(out),stderr=pin(err),stdout_path=str(out),stderr_path=str(err),stdout_EOF=True,stderr_EOF=True)
 commands.append(row);dump(OUT/("remote-command-%03d.json"%index),row)
 need(p.returncode==0,"actual complete readonly command failed: "+str(index))
 return read(out)
def shared(*args):return command(["git","-C",str(REPO),*args],120)
need(shared("rev-parse","HEAD").decode().strip()==HEAD and sha(read(REPO/".git/index"))==INDEX,"real frozen checkout before independent remote fetch")
remote=OUT/"remote-read.git";command(["git","init","--bare","--initial-branch=unused",str(remote)])
def git(*args,timeout=1800):return command(["git","-c","maintenance.auto=false","-c","gc.auto=0","-C",str(remote),*args],timeout)
git("remote","add","origin","https://github.com/TrillionniumFoundation/HeptaTorch.git")
git("config","remote.origin.promisor","true");git("config","remote.origin.partialclonefilter","blob:none")
need(not(remote/"objects/info/alternates").exists()and not list((remote/"objects/pack").iterdir()),"fresh empty object database without alternates")
remote_before=git("ls-remote","--heads","origin","refs/heads/"+BRANCH,timeout=120)
need(remote_before.decode()==COMMITS[1]+"\trefs/heads/"+BRANCH+"\n","actual exact remote ref before download")
git("fetch","--no-write-fetch-head","--depth=1","--filter=blob:none","--no-tags","origin",COMMITS[1])
header=git("cat-file","commit",COMMITS[1]).decode().split("\n\n",1)[0].splitlines()
need("tree "+TREES[1]in header and [s for s in header if s.startswith("parent ")]==["parent "+COMMITS[0]],"actual downloaded commit parent/tree")
tree=git("ls-tree","-r","--full-tree",COMMITS[1],"--",PREFIX.rstrip("/"));actual={}
for line in tree.decode().splitlines():
 fields,path=line.split("\t");mode,kind,oid=fields.split()
 need(mode=="100644"and kind=="blob"and path not in actual,"exact complete regular remote tree");actual[path]=oid
need(actual=={r["path"]:r["git_blob_sha1"]for r in all_files},"entire remote subtree equals all22 files")
remote_files={}
for row in all_files:
 data=git("cat-file","blob",row["git_blob_sha1"])
 need(len(data)==row["bytes"]and sha(data)==row["sha256"]and data==read(row["source"]),"every actual complete remote file byte")
 need(hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==row["git_blob_sha1"],"complete downloaded blob SHA")
 remote_files[row["path"]]=dict(command_index=commands[-1]["index"],bytes=len(data),sha256=sha(data),git_blob_sha1=row["git_blob_sha1"])
 print(json.dumps(dict(phase="remote-blob",file=row["path"],bytes=len(data),status="PASS_FULL_BYTES")),flush=True)
parts=json.loads(read(BASE/"archive-parts.json"));need(parts["complete_byte_reconstruction_equal"]and parts["bytes_omitted"]==0,"all original partition bytes")
need(len(parts["ordered_parts"])==13 and [r["number"]for r in parts["ordered_parts"]]==list(range(13)),"all exact ordered parts")
digest=hashlib.sha256();cursor=0
with(OUT/"remote-complete.tar.xz").open("xb")as merged:
 for row in parts["ordered_parts"]:
  need(row["offset"]==cursor and row["path"]in remote_files,"entire ordered remote interval")
  received=remote_files[row["path"]];data=read(command_directory/("%03d.stdout"%received["command_index"]))
  need(len(data)==row["bytes"]and sha(data)==row["sha256"]and received["git_blob_sha1"]==row["git_blob_sha1"],"every whole remote piece")
  merged.write(data);cursor+=len(data);digest.update(data)
need(cursor==81507944 and digest.hexdigest()=="ea1807822f6827551bbb87ae507091896d58499463309665c670c92297fd10f3"
 and read(OUT/"remote-complete.tar.xz")==read(BASE/"complete.tar.xz"),"whole remotely reconstructed archive equals original all-member-verified archive")
need(git("ls-remote","--heads","origin","refs/heads/"+BRANCH,timeout=120)==remote_before,"same exact final remote ref")
need(shared("rev-parse","HEAD").decode().strip()==HEAD and sha(read(REPO/".git/index"))==INDEX,"shared checkout remained unchanged")
for row in all_files:need(pin(row["source"])=={k:row[k]for k in("bytes","sha256")},"all original source evidence unchanged")
need(not(remote/"objects/info/alternates").exists(),"no local alternate used for any remote blob")
dump(OUT/"all-readonly-command-receipts.json",dict(commands=commands))
proof=dict(schema="heptatorch.unary1552.complete-remote-publication-proof.v2",
 status="PASS_ALL_ORIGINAL_GIT_STREAMS_AND_ALL_REMOTE_BLOB_BYTES",branch=BRANCH,commit=COMMITS[1],tree=TREES[1],
 publication_commits=list(COMMITS),original_recorded_git_steps=68,original_complete_recorded_streams=136,
 original_unrecorded_bootstrap_rev_parse_commands=4,bootstrap_raw_streams_claimed_available=False,
 files=all_files,remote_files=remote_files,remote_command_count=len(commands),original_files=37989,original_bytes=574760611,
 archive_bytes=cursor,archive_sha256=digest.hexdigest(),all22_remote_file_bytes_SHA256_and_Git_blob_SHA_read=True,
 exact_remote_entire_subtree_and_ref=True,fresh_empty_remote_object_database_without_alternates=True,
 whole_archive_reconstructed_from_remote_parts=True,every_member_previously_verified_archive_is_byte_identical=True,
 original_inputs_and_shared_HEAD_index_unchanged=True,native_qualification_inferred_from_transport=False)
dump(OUT/"proof.json",proof)
print(json.dumps(dict(status=proof["status"],commit=proof["commit"],files=22,original_git_steps=68,
 remote_commands=len(commands),proof=pin(OUT/"proof.json")),sort_keys=True),flush=True)
