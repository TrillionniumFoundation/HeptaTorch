#!/usr/bin/env python3
"""Read both exact raw publications, preserve all 100 Git streams, and qualify custody."""
import hashlib,json,os,stat,sys
from pathlib import Path
R=Path("/data/heptatorch-1b03-owned-sgd2191-publication-v1")
A=Path("/data/heptatorch-1b03-owned-sgd2191-complete-archive-v1")
W=Path("/data/heptatorch-1b03-owned-sgd2191-v1")
O=R/"native-final-proof-v1"
COMMITS=["ccf173160a32107cc52b8c1c7407cf26d85a72f2","ed4ee1219e02a70817c69401a07e639526bebe4d"]
def need(v,m):
 if not v:raise AssertionError(m)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary exact evidence")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable file")
 return b
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def obj(p):return json.loads(read(p))
def dump(p,v):
 with Path(p).open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def unpack(v):
 if isinstance(v,dict)and v.get("status")=="fulfilled":return unpack(v["value"])
 if isinstance(v,dict)and v.get("structuredContent")is not None:return unpack(v["structuredContent"])
 if isinstance(v,dict)and isinstance(v.get("content"),list):return json.loads("".join(x["text"]for x in v["content"]if x["type"]=="text"))
 if isinstance(v,dict)and isinstance(v.get("content"),str):return json.loads(v["content"])
 return v
def authority(a,s,job):
 a,s=unpack(a),unpack(s)
 need(a["job_id"]==s["job_id"]==job and a["state"]=="succeeded"and a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]and not a["timed_out"]and not a["cancelled"],"actual complete terminal authority")
 for c in("stdout","stderr"):
  r=s[c];b=bytes.fromhex(r["bytes_hex"])
  need(r["offset"]==0 and r["next_offset"]==r["size"]==len(b)and r["eof"]and b.decode()==r["text"]and a["log_bytes"][c]["seen"]==a["log_bytes"][c]["stored"]==len(b)and a["log_synced"][c]and not a["log_truncated"][c]and a["log_errors"][c]is None,"all authoritative stream bytes and EOF")
 return dict(job_id=job,exit_code=0,complete_streams=True)
def main():
 p=json.loads(sys.stdin.buffer.read());need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated actual proof")
 need(sys.orig_argv[sys.orig_argv.index("-c")+1]==p["source"],"whole actual producer");os.umask(0o077);O.mkdir(exist_ok=False)
 for fd,name in((1,"stdout"),(2,"stderr")):
  f=os.open(str(O/name),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.dup2(f,fd);os.close(f)
 (O/"producer.py").write_text(p["source"]);dump(O/"input.json",p)
 authorities={role:authority(p[role+"_authority"],p[role+"_streams"],job)for role,job in(
 ("native","1a27980c9f2-10ced-1d462"),("archive","1a27992b9a0-10ced-1d557"),("publication","1a279967877-10ced-1d585"))}
 remote=unpack(p["remote"]);need(remote["ref"]=="refs/heads/codex/hia-owned-sgd2191-complete-20261214"and remote["object"]["sha"]==COMMITS[-1],"independent official remote")
 rows=unpack(p["official_files"]);need(len(rows)==13 and all(x["type"]=="file"for x in rows),"all13 official files")
 official={x["path"]:x for x in rows};need(len(official)==13,"unique official files")
 outer=obj(W/"execution/native/report.json")
 need(outer["status"]=="PASS_COMPLETE_OWNED_SGD21_ALL42_WORKERS_ACTUAL_TORCH_AND_FULL_CUSTODY"and outer["complete_workers"]==42 and outer["complete_300_prefix_case"]and not outer["errors"]and outer["all_private_bytes_modes_and_physical_metadata_unchanged"]and outer["complete_private_installation_before_after_verified"],"full original numerical and custody qualification")
 need(outer["counts"]==dict(family_zero_observations=33074,frames=16138,full_Owner_captures=33099,native_children=21,original16=16,schedule5=5,steps=288)and outer["source_before"]==outer["source_after"]and outer["build_before"]==outer["build_after"],"entire original denominators/source/build")
 arch=obj(A/"archive-readback.json")
 need(arch["status"]=="PASS_COMPLETE_OWNED_SGD21_ALL42_WORKERS_RAW_ARCHIVE_BYTE_REPLAY"and arch["regular_files"]==6093 and arch["members"]==6567 and arch["original_file_bytes"]==782490857 and arch["every_member_compared_byte_for_byte_to_original"]and arch["whole_gzip_stream_compared_byte_for_byte"]and arch["entire_ordered_upload_parts_compared_byte_for_byte"],"every original archive member")
 need(arch["archive"]["bytes"]==87605936 and arch["archive"]["sha256"]=="25f3a54b258820ca8355487c182349fadd5ba6017aa84fc078338bd59123a144","entire exact archive")
 files={};published={};batches=[];parent="c6ee39a99672b253fb3936ba99d824511f2858ea";total=0
 def keep(path):
  b=read(path);files[str(Path(path).relative_to(R))]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),text=b.decode())
 for i,wanted in enumerate(COMMITS):
  root=R/("native-part%04d-upload"%i);report=obj(root/"report.json");process_path=R/("native-control/part%04d-process.json"%i);process=obj(process_path)
  need(report["status"]=="PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"and report["commit"]==report["remote_readback"]==wanted and report["parent"]==parent and report["push_exit_code"]==0 and report["shared_worktree_not_modified"],"exact leased publication chain")
  need(report["checkout_head_before"]==report["checkout_head_after"]=="9417890f015a84467737e4565abf0b009487eeeb"and report["real_index_before"]==report["real_index_after"]and report["real_index_before"]["sha256"]=="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128","unchanged complete shared checkout/index")
  need(process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and not process["timed_out"]and process["inherited_normal_operator_environment"]and not process["original_test_supervisor_used"],"entire actual publisher process")
  for c in("stdout","stderr"):
   path=R/("native-control/part%04d.publisher."%i+c);b=read(path);need(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())==process[c],"whole publisher stream");keep(path)
  for n,step in enumerate(report["steps"]):
   need(step["exit_code"]==0,"every actual Git command exit0")
   for c in("stdout","stderr"):
    path=root/("git-step-%04d."%n+c);b=read(path);need(len(b)==step[c+"_bytes"]and hashlib.sha256(b).hexdigest()==step[c+"_sha256"],"every complete Git stream");keep(path)
  pushes=[x for x in report["steps"]if x["argv"][0]=="push"]
  need(len(pushes)==1 and pushes[0]["argv"]==["push","--porcelain","--force-with-lease=refs/heads/codex/hia-owned-sgd2191-complete-20261214:"+parent,"origin",wanted+":refs/heads/codex/hia-owned-sgd2191-complete-20261214"],"exact original push and parent lease")
  need(report["files"]==report["staged"],"same entire staged/source file census")
  for item in report["files"]:
   need(item["path"]not in published and item["path"]in official,"unique complete official member")
   actual=pin(item["source"]);need(actual=={k:item[k]for k in("bytes","sha256","git_blob_sha1")},"all original bytes unchanged")
   need(official[item["path"]]["sha"]==actual["git_blob_sha1"]and official[item["path"]]["size"]==actual["bytes"],"official full Git blob and size")
   published[item["path"]]=dict(**actual,source=item["source"])
  for path in(root/"report.json",root/"prepared.json",process_path,R/("native-part%04d-manifest.json"%i)):keep(path)
  batches.append(dict(index=i,commit=wanted,parent=parent,files=len(report["files"]),git_steps=len(report["steps"]),report=pin(root/"report.json")));total+=len(report["steps"]);parent=wanted
 need(set(published)==set(official)and total==50,"all13 exact published files and50 commands")
 for name in("native-control/report.json","native-control/bootstrap.py","native-control/payload.json","native-control/stdout","native-control/stderr","source/publish.py"):keep(R/name)
 count=0;digest=hashlib.sha256()
 with Path(arch["archive"]["path"]).open("rb")as original:
  for part in arch["upload_parts"]:
   need(part["offset"]==count,"contiguous complete parts")
   with Path(part["path"]).open("rb")as f:
    for b in iter(lambda:f.read(1<<20),b""):need(b==original.read(len(b)),"every uploaded part byte");digest.update(b);count+=len(b)
  need(not original.read(1)and count==87605936 and digest.hexdigest()==arch["archive"]["sha256"],"whole archive reconstruction EOF")
 proof=dict(schema="heptatorch.owned-sgd2191.complete-native-publication-proof.v1",status="PASS_COMPLETE_RAW_PUBLICATION_ALL_GIT_STREAMS_AND_OFFICIAL_BLOBS",final_commit=COMMITS[-1],official_remote=p["remote"],official_file_census=p["official_files"],actual_authorities={r:dict(authority=p[r+"_authority"],streams=p[r+"_streams"])for r in authorities},batches=batches,published_files=published,git_steps=total,complete_raw_git_streams=2*total,files=files,original_archive_receipt_unchanged=pin(A/"archive-readback.json"),native_or_reference_execution_repeated=False)
 dump(O/"complete-proof.json",proof)
 result=dict(schema="heptatorch.owned-sgd2191.complete-publication-qualification.v1",status="PASS_ORIGINAL_OWNED_SGD21_ALL42_ACTUAL_TORCH_FULL_CUSTODY_FULL_RAW_PUBLISHED",source_sha256=outer["source_sha256"],native_sha256=outer["native_sha256"],counts=outer["counts"],complete_workers=42,complete300_prefix=True,numeric_queries=outer["numeric_queries"],compared_values=outer["compared_values"],max_absolute_error=outer["max_absolute_error"],private_files=17482,immutable_wheel_members=12567,full_source_files=554,full_fresh_build_files=527,all_original_numeric_metadata_Version_Owner_lifetime_predicates_preserved=True,original_historical_custody_fields_rewritten=False,actual_terminal_processes=authorities,raw_archive=arch["archive"],raw_regular_files=6093,raw_tar_members=6567,raw_original_file_bytes=782490857,reference_raw_commit="3a095a1de8d558941477c1b085ad53c186b65307",native_raw_part_commits=COMMITS,all13_official_remote_blobs_checked=True,all50_Git_commands_and100_complete_streams=True,complete_publication_proof=pin(O/"complete-proof.json"),github_publication_pending=False,typed_sgd120_acceptance_inherited=False,full_original35_acceptance=False,cross_family_graph_qualified=False,full_pytorch_rewrite_complete=False)
 dump(O/"qualification.json",result);print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
