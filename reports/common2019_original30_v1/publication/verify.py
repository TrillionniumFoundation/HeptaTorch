"""Read all original30 publication streams and bind the exact official remote commit."""
import hashlib,json,stat,sys
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-original30-complete-publication-v3")
OUT=ROOT/"publication-verified-v1";assert not OUT.exists();OUT.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 b=p.read_bytes();t=p.lstat()
 assert all(getattr(s,k)==getattr(t,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 assert expected is None or sha(b)==expected,str(p)
 return b
def pin(p):b=read(p);return dict(bytes=len(b),sha256=sha(b))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
payload=json.load(sys.stdin);(OUT/"verify.py").write_text(sys.argv[1]);dump(OUT/"inputs.json",payload)
status=json.loads(payload["h_status_raw"]);streams=json.loads(payload["h_streams_raw"])
assert status["job_id"]==streams["job_id"]=="1a27a2c0dd6-10ced-1da03"
assert status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]and status["output_durable"]and not status["timed_out"]
assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0
report_path=ROOT/"git-publication-v1/report.json";report=json.loads(read(report_path,"11f6cb1f81fd9bf27a16f9c4a1c64ebb69ec28760d41185ac2e856a20327109d"))
assert report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and report["push_exit_code"]==0
assert report["commit"]==report["remote_readback"]=="7bb38550f8d5899f47e5079fcc6328ef1ecb1501"
assert report["checkout_head_before"]==report["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"
assert report["real_index_before"]==report["real_index_after"]==dict(bytes=3667361,sha256="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128")
public=json.loads(streams["stdout"]["text"]);assert public["commit"]==report["commit"]and public["files"]==3 and public["bytes"]==24800478
assert bytes.fromhex(streams["stdout"]["bytes_hex"])==streams["stdout"]["text"].encode()
records={}
for i,step in enumerate(report["steps"]):
 assert step["exit_code"]==0
 for channel in("stdout","stderr"):
  p=ROOT/"git-publication-v1/git-streams"/(str(i).zfill(3)+"."+channel)
  raw=read(p,step[channel+"_sha256"]);assert len(raw)==step[channel+"_bytes"]
  records[p.name]=dict(bytes=len(raw),sha256=sha(raw),hex=raw.hex(),text=raw.decode())
assert len(report["steps"])==18 and len(records)==36 and sum(v["bytes"]for v in records.values())==979
ref=json.loads(payload["official_ref_raw"]);commit=json.loads(payload["official_commit_raw"])
assert ref["object"]["sha"]==commit["sha"]==report["commit"]
assert [x["sha"]for x in commit["parents"]]==[report["parent"]]
assert len(commit["files"])==3 and all(x["status"]=="added"for x in commit["files"])
assert {x["filename"]:x["sha"]for x in commit["files"]}=={x["path"]:x["git_blob_sha1"]for x in report["staged"]}
for row in report["staged"]:
 raw=read(row["source"],row["sha256"]);assert len(raw)==row["bytes"]
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
qpath=ROOT/"publication-inputs/qualification.json"
q=json.loads(read(qpath,"ec0b5f02fcef177f59287907547acc845b0ab63f6ee2dd9a3fe8023d7e9362f4"))
assert q["status"]=="PASS_FULL_ORIGINAL30_ON_COMMON2019"and q["original_groups"]==3 and q["original_cases"]==30
assert q["all_complete117_and_ancestry_unchanged"]and q["source_before"]==q["source_after"]
assert not q["fresh_Torch_executed"]and not q["independent_CI_executed"]and q["raw_publication_pending"]
assert q["gates"]["cat4"]["counts"]["cases"]==4 and q["gates"]["metadata10"]["counts"]["cases"]==10
assert q["gates"]["asstrided16"]["counts"]["cases"]==16
assert q["gates"]["asstrided16"]["counts"]["assertions"]==10272
dump(OUT/"git-streams.json",records)
q["status"]="PASS_FULL_ORIGINAL30_ON_COMMON2019_AND_COMPLETE_RAW_PUBLICATION"
q["raw_publication_pending"]=False
q["prepared_qualification"]=pin(qpath)
q["raw_publication"]=dict(commit=report["commit"],branch=report["branch"],report=pin(report_path),
 recorded_git_commands=18,recorded_git_streams=36,recorded_git_stream_bytes=979,
 auxiliary_read_only_path_discoveries_not_in_stream_set=2,all_recorded_original_streams_verified=True,
 files=report["staged"],official_ref_and_three_added_blobs_verified=True,shared_checkout_head_and_index_unchanged=True,
 h_job=status["job_id"])
q["complete_target_denominators"]=dict(native_declarations=2590,derivative_contracts=688,subsystems=17)
q["full_target_closed"]=dict(native_declarations=0,derivative_contracts=0,subsystems=0)
dump(OUT/"qualification.json",q)
print(json.dumps(dict(status=q["status"],qualification=pin(OUT/"qualification.json"),streams=pin(OUT/"git-streams.json"),cases=30,groups=3,raw_commit=report["commit"]),sort_keys=True))
