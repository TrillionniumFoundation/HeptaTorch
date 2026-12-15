import hashlib,json,os,stat,sys
from pathlib import Path
os.umask(0o077)
P=Path("/data/heptatorch-1b03-backward221-complete2069-publication-v1")
def need(v,m):
 if not v:raise ValueError(m)
def unpack(v):
 if isinstance(v,dict)and v.get("status")=="fulfilled":return unpack(v["value"])
 if isinstance(v,dict)and v.get("structuredContent")is not None:return v["structuredContent"]
 if isinstance(v,dict)and isinstance(v.get("content"),list):return json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text"))
 return v
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary source")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))and len(b)==a.st_size,"stable complete source")
 return b
def identity(p):
 b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def save(p,v):
 with Path(p).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
payload=json.loads(sys.stdin.buffer.read());out=P/"audit-v1";out.mkdir(exist_ok=False)
save(out/"input.json",payload);(out/"source.py").write_text(payload["audit_source"])
result=dict(schema="heptatorch.typed-backward221.complete2069-git-flow-readback.v1",status="RUNNING")
try:
 a=unpack(payload["publication_authority"]);s=unpack(payload["publication_complete_streams"])
 need(a["job_id"]==s["job_id"]=="1a2794793c9-10ced-1d1d6"and a["state"]=="succeeded"and a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]and not a["timed_out"]and not a["cancelled"],"actual original publication terminal authority")
 for c in("stdout","stderr"):
  b=bytes.fromhex(s[c]["bytes_hex"]);need(s[c]["eof"]and s[c]["offset"]==0 and s[c]["next_offset"]==s[c]["size"]==len(b)and b==s[c]["text"].encode(),"whole original outer stream")
  need(a["log_bytes"][c]["seen"]==a["log_bytes"][c]["stored"]==len(b)and a["log_synced"][c]and not a["log_truncated"][c]and a["log_errors"][c]is None,"complete durable original stream")
 need(not s["stderr"]["text"],"original publisher stderr empty")
 stdout=json.loads(s["stdout"]["text"])
 root=P/"publish-00";report=json.loads(read(root/"report.json"));prepared=json.loads(read(root/"prepared.json"))
 manifest=json.loads(read(P/"prepared-inputs-v1/manifest-00.json"));plan=json.loads(read(P/"prepared-inputs-v1/plan.json"))
 need(identity(root/"report.json")["sha256"]=="ec53be67d35b38e301e022ef81930886391f6b88d1d8705d94e7126798fdbde4","original whole report")
 need(identity(root/"prepared.json")["sha256"]=="d56cda577c4bb7f4097743c03d390d2bf60232c8dc178b2b9616ce4bdba48b81","original whole prepared identity")
 commit="623a57247728960f2d519f42b34bc68f147c0b63";tree="200e295a3f5887ffce253e764cb4d248c4744c7c"
 need(report["status"]==stdout["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and report["push_exit_code"]==0,"actual publication success")
 need(report["commit"]==report["remote_readback"]==prepared["commit"]==stdout["commit"]==commit and report["tree"]==prepared["tree"]==stdout["tree"]==tree,"same original prepared and remote commit")
 need(report["parent"]==prepared["parent"]==plan["first_parent"]=="e58b560cd627f2fd1378e897df3d768f730b3ac8"and report["expected_remote"]is None,"original explicit parent and empty lease")
 need(report["branch"]==stdout["branch"]==plan["branch"]=="codex/hia-backward221-complete2069-20261214","single explicit branch")
 need(report["checkout_head_before"]==report["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"and report["real_index_before"]==report["real_index_after"]and report["real_index_after"]["sha256"]=="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"and report["shared_worktree_not_modified"],"original shared checkout and index unchanged")
 need(report["files"]==manifest["files"]and report["staged"]==prepared["staged"]and prepared["status"]=="PREPARED_EXACT_FILES_COMMIT","whole original manifest and prepared file population")
 need(len(report["steps"])==58 and report["steps"][:len(prepared["steps"])]==prepared["steps"],"complete recorded command prefix and final population")
 expected={"git-index","prepared.json","report.json"};text_files=[]
 for index,step in enumerate(report["steps"]):
  need(step["exit_code"]==0,"every recorded Git command actually exit0")
  for channel in("stdout","stderr"):
   name="git-step-%04d."%index+channel;expected.add(name);p=root/name;b=read(p);b.decode("utf-8",errors="strict")
   need(len(b)==step[channel+"_bytes"]and hashlib.sha256(b).hexdigest()==step[channel+"_sha256"],"every complete recorded Git stream")
   text_files.append(dict(relative="publication/original/"+name,source=str(p),**identity(p)))
 need({p.name for p in root.iterdir()}==expected,"complete original publisher output census including private index")
 for row in report["staged"]:
  observed=identity(row["source"]);need(observed=={k:row[k]for k in("bytes","sha256","git_blob_sha1")},"each originally published full source still identical")
 need(len(report["staged"])==23 and sum(r["bytes"]for r in report["staged"])==67977727,"complete explicit publication denominator")
 for rel,p in(("publication/original/report.json",root/"report.json"),("publication/original/prepared.json",root/"prepared.json"),("publication/original/manifest.json",P/"prepared-inputs-v1/manifest-00.json"),("publication/original/plan.json",P/"prepared-inputs-v1/plan.json"),("publication/readback/source.py",out/"source.py"),("publication/readback/input.json",out/"input.json")):
  read(p).decode("utf-8",errors="strict");text_files.append(dict(relative=rel,source=str(p),**identity(p)))
 save(out/"text-files.json",text_files)
 result.update(status="PASS_COMPLETE_ORIGINAL_PUBLICATION_AND_ALL_RECORDED_GIT_STREAMS",commit=commit,tree=tree,branch=report["branch"],original_publication_job=a["job_id"],recorded_git_commands=58,complete_recorded_git_streams=116,all_recorded_commands_exit_zero=True,original_text_files=text_files,all23_published_sources_rehashed_and_git_blob_equal=True,private_index_identity=identity(root/"git-index"),private_index_bytes_not_part_of_text_transport=True,original_report=identity(root/"report.json"),archive=next(r for r in report["staged"]if r["path"].endswith(".tar.gz")),archive_github_upload_pending=False,shared_checkout_and_index_unchanged=True)
except BaseException as e:
 result.update(status="FAIL_COMPLETE2069_PUBLICATION_READBACK",error=type(e).__name__+": "+str(e));raise
finally:save(out/"report.json",result)
print(json.dumps(dict(status=result["status"],commit=result["commit"],recorded_git_commands=58,complete_recorded_git_streams=116,text_files=len(result["original_text_files"]),report=identity(out/"report.json"),text_manifest=identity(out/"text-files.json")),sort_keys=True))
