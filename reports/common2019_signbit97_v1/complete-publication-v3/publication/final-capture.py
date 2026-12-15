import sys,json,hashlib,stat,os
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-signbit97-publication-v1")
TAIL=ROOT/"remainder12-v1";OUT=ROOT/"closure-v3"
AUTH=ROOT/"closure-v3-authorities.json"
assert hashlib.sha256(AUTH.read_bytes()).hexdigest()=="732bb6c28dfe29010d5b61f5e56637e96e036b904d5bc2d4d1283567e7fc499e"
states=json.loads(AUTH.read_bytes())["states"]
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o077);OUT.mkdir(exist_ok=False);(OUT/"capture.py").write_bytes(Path(__file__).read_bytes())
files={};facts={};commands=0;streams=0;preflights=0;staged=[];chain=[]
def raw(path):
 path=Path(path);a=path.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink()
 b=path.read_bytes();z=path.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return b
def identity(path):
 b=raw(path);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def add(path,name):
 b=raw(path);assert name not in files;t=b.decode();assert t.encode()==b
 files[name]=t;facts[name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def control(name,text):
 assert name not in files;b=text.encode();files[name]=text;facts[name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def document(path):return json.loads(raw(path))
def h_authority(label,job,expected):
 wrapped=states[label];assert wrapped["job_id"]==job and wrapped["expected_exit"]==expected
 result=wrapped["status"];assert not result.get("isError");state=result.get("structuredContent")or json.loads(next(x["text"]for x in result["content"]if x["type"]=="text"))
 assert state["job_id"]==job and state["exit_code"]==expected and state["state"]==("succeeded"if expected==0 else"failed")
 assert state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]and not state["cancelled"]and not state["timed_out"]
 base=Path("/home/qian-qi/.local/state/hepta-runtime-mac-worker/jobs")/job
 request=document(base/"request.json");ended=document(base/"exit.json");witness=document(base/"exit.witness.json")
 start=document(base/"started.json");owner=document(base/"owner-intent.json");child=document(base/"child.json");launch=document(base/"launch.json")
 assert request["job_id"]==ended["job_id"]==witness["job_id"]==start["job_id"]==owner["job_id"]==job
 assert request["launch_nonce"]==ended["launch_nonce"]==witness["launch_nonce"]==start["launch_nonce"]==owner["launch_nonce"]==state["launch_nonce"]
 assert request["env"]=={}and request["executable"]=="/usr/bin/python3.12"and request["job_dir"]==str(base)
 assert request["unit"]==launch["unit"]=="hepta-runtime-job-"+job and start["supervisor_pid"]==owner["supervisor_pid"]and child["pid"]>0
 assert witness["exit_sha256"]==identity(base/"exit.json")["sha256"]and witness["terminal_publication_protocol"]==ended["terminal_publication_protocol"]==1
 for key,value in ended.items():assert state[key]==value
 for ch in("stdout","stderr"):
  b=raw(base/(ch+".log"));assert state["log_bytes"][ch]==dict(seen=len(b),stored=len(b))
  assert state["log_synced"][ch]and not state["log_truncated"][ch]and state["log_errors"][ch]is None
 for name in("request.json","exit.json","exit.witness.json","started.json","owner-intent.json","child.json","launch.json","stdout.log","stderr.log"):
  add(base/name,"publication/authorities/"+label+"/"+name)
 if "stdin_path"in request:
  assert request["stdin_path"]==str(base/"stdin.bin");add(base/"stdin.bin","publication/authorities/"+label+"/stdin.json")
 control("publication/authorities/"+label+"/external-status.json",json.dumps(result,sort_keys=True,indent=2)+"\n")
 return request
def publisher(directory,manifest,label,parent,count,passed=True):
 global commands,streams,preflights
 r=document(directory/"report.json");p=document(directory/"prepared.json");m=document(manifest)
 assert r["status"]==("PASS_EXACT_FILES_COMMITTED_PUSHED_AND_READ_BACK"if passed else"FAIL_OR_INDETERMINATE_PUBLICATION")
 assert r["branch"]==p["branch"]=="codex/hia-signbit97-full-raw-20261215"and r["parent"]==parent
 assert r["expected_remote"]==(None if parent=="93e99e567d3a66a279872f6078760a69b90693ed"else parent)
 assert p["status"]=="PREPARED_EXACT_FILES_COMMIT"and all(r[k]==p[k]for k in("parent","commit","tree","files","staged","manifest","publisher"))
 assert r["publisher"]==identity(ROOT/"publisher.py")and r["publisher"]["sha256"]=="f83a9c3f508ab1dd09aa5de0bf95fc6ec55b0a34f7a2cca3671577d348d92bd9"
 assert r["checkout_head_before"]=="9417890f015a84467737e4565abf0b009487eeeb"and r["real_index_before"]["sha256"]=="a467ba8843a8e36941ee39f084a4f4ec836adfbd216fc541cc9c35083eac5128"
 if passed:
  assert r["commit"]==r["remote_readback"]and r["checkout_head_after"]==r["checkout_head_before"]and r["real_index_after"]==r["real_index_before"]
  assert r["shared_worktree_not_modified"]and not r["application_qualification_claimed_by_publisher"]
 assert r["files"]==m["files"]and r["manifest"]==identity(manifest)and len(r["staged"])==len(m["files"])==count
 for row,wanted in zip(r["staged"],m["files"],strict=True):
  assert {k:row[k]for k in("path","source","bytes","sha256")}==wanted
  b=raw(row["source"]);assert identity(row["source"])=={k:row[k]for k in("bytes","sha256")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"];staged.append(row)
 required={"common.stdout","common.stderr","real-index.stdout","real-index.stderr","prepared.json","report.json","git-index"}
 assert len(r["steps"])==(12+2*count if passed else 13)
 for i,step in enumerate(r["steps"]):
  for ch in("stdout","stderr"):
   name="git-%03d.%s"%(i,ch);assert step[ch+"_file"]==name
   assert identity(directory/name)==dict(bytes=step[ch+"_bytes"],sha256=step[ch+"_sha256"])
   required.add(name);streams+=1
  assert step["exit_code"]==0 or step["argv"][0]=="push";commands+=1
 assert {p.name for p in directory.iterdir()}==required
 for p in sorted(directory.iterdir()):
  if p.name!="git-index":add(p,"publication/"+label+"/"+p.name)
 add(manifest,"publication/"+label+"/manifest.json");preflights+=4
 return r

authorities={}
for label,job,expected in [
 ("phase00","1a27ac35d01-10ced-1e1ce",0),
 ("phase01-failure","1a27ada9dba-10ced-1e2c5",1),
 ("phase01-reconciliation","1a27af07ecc-10ced-1e390",0),
 ("remainder-preparation","1a27b1bbabe-10ced-1e52f",0),
 ("remainder-coordinator","1a27b1d4192-10ced-1e53b",0),
 ("phase01-history-preflight","1a27ad91cee-10ced-1e2b1",0)]:
 authorities[label]=h_authority(label,job,expected)
add(AUTH,"publication/authorities/all-external-statuses.json")
r0=publisher(ROOT/"run-phase00",ROOT/"phase-00.json","original-phase00","93e99e567d3a66a279872f6078760a69b90693ed",1)
r1=publisher(ROOT/"run-phase01-v2",ROOT/"phase-01.json","original-phase01-failed",r0["commit"],1,False)
assert r0["commit"]=="019cfd342f84c7ccacbb58aca366ea0593f4bad1"and r1["commit"]=="ad41f633b808312d6b102d6b6d1f19e5f3856d2e"
for label,manifest,output,parent in [
 ("phase00",ROOT/"phase-00.json",ROOT/"run-phase00",r0["parent"]),
 ("phase01-failure",ROOT/"phase-01.json",ROOT/"run-phase01-v2",r0["commit"])]:
 a=authorities[label]["args"];assert a[:4]==["-I","-S","-B",str(ROOT/"publisher.py")]
 for option,value in [("--repository","/home/qian-qi/heptatorch-1b03-run/repo"),("--manifest",str(manifest)),("--output",str(output)),("--parent",parent),("--branch","codex/hia-signbit97-full-raw-20261215")]:
  assert a.count(option)==1 and a[a.index(option)+1]==value
assert [x["exit_code"]for x in r1["steps"]]==[0]*11+[1,0]
assert b"HTTP 408"in raw(ROOT/"run-phase01-v2/git-011.stderr")
recdir=ROOT/"reconcile-phase01-v1";rec=document(recdir/"report.json")
assert identity(recdir/"report.json")==dict(bytes=14318,sha256="8737f9761f0afce4c20b4f79acc3e0729562564bbb4efb4c26f262716749b609")
assert rec["status"]=="PASS_EXACT_ORIGINAL_PREPARED_COMMIT_RECONCILED_AND_READ_BACK"
assert rec["commit"]==rec["remote_after"]==r1["commit"]and rec["parent"]==rec["remote_before"]==r0["commit"]and rec["tree"]==r1["tree"]
assert rec["original_failure_not_rewritten"]and rec["push_performed"]and rec["push_exit_code"]==0
assert rec["shared_worktree_not_modified"]and rec["shared_head_before"]==rec["shared_head_after"]==r0["checkout_head_before"]
assert rec["shared_index_before"]==rec["shared_index_after"]==r0["real_index_before"]and rec["staged"]==r1["staged"]
for path,idn in rec["original_control_files"].items():assert identity(path)==idn
assert rec["source"]==dict(bytes=12626,sha256="f685b7f97bdba1cd617b3906edc2bac2663c5e1efd4d11185a4878bc409170a9")
assert len(rec["steps"])==8
expected_files={"report.json"}
for i,step in enumerate(rec["steps"]):
 assert step["exit_code"]==0 and not step["timed_out"]and step["streams_complete"]
 for ch in("stdout","stderr"):
  name="git/%03d.%s"%(i,ch);assert identity(recdir/name)==step[ch];expected_files.add(name);streams+=1
 commands+=1
assert {str(p.relative_to(recdir))for p in recdir.rglob("*")if p.is_file()}==expected_files
for p in sorted(recdir.rglob("*")):
 if p.is_file():add(p,"publication/reconciled-original-phase01/"+str(p.relative_to(recdir)))
for name in("reconcile.py","upstream.py","authority.json","derivation.json"):
 path=Path("/home/qian-qi/heptatorch-1b03-signbit97-phase01-"+name)
 add(path,"publication/reconciled-original-phase01/"+name)
for p in sorted((ROOT/"phase01-unobserved-history-v1").rglob("*")):
 if p.is_file():add(p,"publication/unknown-phase01-history/"+str(p.relative_to(ROOT/"phase01-unobserved-history-v1")))
chain=[dict(phase="original00",parent=r0["parent"],commit=r0["commit"],tree=r0["tree"],actual_status="PASS"),
 dict(phase="original01",parent=r1["parent"],commit=r1["commit"],tree=r1["tree"],actual_status="ORIGINAL_FAIL_RECONCILED_SAME_PREPARED_COMMIT")]
plan=document(TAIL/"manifest-preparation.json");co=document(TAIL/"coordinator-v1/report.json")
assert identity(TAIL/"coordinator-v1/report.json")==dict(bytes=19085,sha256="df8900ff44dba28fdc8ba81d4dfbb5563ffc4cebb8198d2c12ea27fe7f14299a")
assert co["status"]=="PASS_COMPLETE_SEQUENTIAL_SIGNBIT97_REMAINDER_PUBLICATION"and co["phase_count"]==9 and co["files"]==64 and co["bytes"]==103986939
assert co["initial_parent"]==r1["commit"]and co["plan"]==identity(TAIL/"manifest-preparation.json")and co["publisher"]==identity(ROOT/"publisher.py")
assert co["automatic_retry"]is False and co["native_executed"]is False and co["application_qualification_claimed"]is False
assert raw(TAIL/"coordinator.py")==raw(TAIL/"coordinator-v1/producer.py")and co["source"]==identity(TAIL/"coordinator.py")
inverse=raw(TAIL/"coordinator.py").decode();derivation=document(TAIL/"coordinator-derivation.json")
assert derivation["complete_inverse_equal"]and len(derivation["edits"])==13
for edit in reversed(derivation["edits"]):
 for position in reversed(edit["after_positions"]):
  assert inverse[position:position+len(edit["after"])]==edit["after"]
  inverse=inverse[:position]+edit["before"]+inverse[position+len(edit["after"]):]
assert inverse.encode()==raw(TAIL/"upstream-index-coordinator.py")and hashlib.sha256(inverse.encode()).hexdigest()==derivation["upstream_sha256"]=="955df73b6aea256c5913a51dcd922a86e71c80e079dcd868fa41a324fbe78d5b"
parent=r1["commit"]
assert len(co["phases"])==len(plan["phases"])==9
for i,(row,item)in enumerate(zip(co["phases"],plan["phases"],strict=True)):
 manifest=TAIL/("phase-%02d.json"%i);directory=TAIL/("run-phase%02d"%i);cp=TAIL/"coordinator-v1"/("phase-%02d"%i)
 assert row["phase"]==item["phase"]==i and row["parent"]==parent and row["publisher_output"]==str(directory)
 assert row["status"]=="PASS_EXACT_PHASE_AND_REMOTE_READBACK"and row["report"]==identity(directory/"report.json")
 r=publisher(directory,manifest,"remainder-phase%02d"%i,parent,56 if i==8 else 1)
 assert row["commit"]==r["commit"]and row["tree"]==r["tree"]and row["files"]==item["files"]==len(r["files"])and row["bytes"]==item["bytes"]==sum(x["bytes"]for x in r["files"])
 process=document(cp/"process.json");request=document(cp/"request.json");started=document(cp/"started.json")
 assert document(cp/"complete.json")==row and process==row["process"]and row["process_receipt"]==identity(cp/"process.json")
 argv=["/usr/bin/python3.12","-I","-S","-B",str(ROOT/"publisher.py"),"--repository","/home/qian-qi/heptatorch-1b03-run/repo","--manifest",str(manifest),"--output",str(directory),"--objects",str(ROOT/"objects"),"--parent",parent,"--branch","codex/hia-signbit97-full-raw-20261215","--message","Publish Signbit97 unchanged archive remainder phase %02d of09"%i]
 assert process["argv"]==request["argv"]==started["argv"]==argv and process["pid"]==started["pid"]>0
 assert request["cwd"]=="/home/qian-qi/heptatorch-1b03-run/repo"and request["timeout_seconds"]==3300 and request["automatic_retry"]is False and request["expected_parent"]==parent and request["manifest"]==identity(manifest)
 assert started["request"]==identity(cp/"request.json")and process["exit_code"]==0 and process["timed_out"]is False and process["complete_regular_file_streams"]
 assert {p.name for p in cp.iterdir()}=={"request.json","started.json","process.json","complete.json","stdout","stderr"}
 for channel in("stdout","stderr"):assert process[channel]==identity(cp/channel)
 for p in sorted(cp.iterdir()):add(p,"publication/coordinator/phase-%02d/"%i+p.name)
 chain.append(dict(phase="remainder%02d"%i,parent=parent,commit=r["commit"],tree=r["tree"],actual_status="PASS"));parent=r["commit"]
assert parent==co["remote_head"]=="f3fbc700cf4f225b6d525c3a8fe1860587aa28fe"
for name in("coordinator.py","upstream-index-coordinator.py","coordinator-derivation.json","manifest-preparation.json","transport.json","producer.py"):
 add(TAIL/name,"publication/remainder-source/"+name)
for name in("producer.py","report.json"):add(TAIL/"coordinator-v1"/name,"publication/coordinator/"+name)
for name in("publisher.py","source-validation.json"):add(ROOT/name,"publication/original-source/"+name)

assert len(staged)==len({x["path"]for x in staged})==66
assert sum(x["bytes"]for x in staged)==238204667
assert commands==271 and streams==542 and preflights==44 and len(chain)==11
transport=document(TAIL/"transport.json");archive_root=Path("/home/qian-qi/heptatorch-1b03-signbit97-archive-v2")
archive=document(archive_root/"report.json")
assert identity(archive_root/"report.json")==dict(bytes=2296,sha256="a122a69dd680e0aa8af89fb2e08b065894fabf0e662ecc69f35fa0350cd7a9ea")
assert archive["status"]=="PASS_COMPLETE_ARCHIVE_AND_EVERY_MEMBER_READBACK"and archive["all_raw_member_bytes_sha256_mode_and_unique_census_rechecked"]and archive["all_inputs_byte_mode_physical_unchanged"]
assert archive["raw_files"]==3619 and archive["raw_bytes"]==453523584 and archive["member_count"]==3620
assert identity(archive_root/"manifest.json")==dict(bytes=2007489,sha256="eb0d728a8b64da755df60fa0487ac15c5bec7133ceb06c90c1b5e3ac931259d5")
assert transport["whole_archive"]==archive["archive"]and transport["original_four_parts"]==archive["parts"]
assert len(transport["selected_parts"])==10 and transport["no_archive_recompression"]and transport["no_archive_member_changed"]and transport["original_parts_preserved"]
allparts=hashlib.sha256();size=0;by_path={x["path"]:x for x in staged}
for part in transport["selected_parts"]:
 assert part["offset"]==size and by_path[part["path"]]["source"]==part["source"]
 b=raw(part["source"]);assert len(b)==part["bytes"]and hashlib.sha256(b).hexdigest()==part["sha256"]==by_path[part["path"]]["sha256"]
 allparts.update(b);size+=len(b)
assert size==234548044 and allparts.hexdigest()==archive["archive"]["sha256"]=="ae51fad58cb2a7ea4b8ec4e38a4f44253a425514daea855b967aa9870815319d"
assert identity(archive_root/"complete.tar.xz")==dict(bytes=size,sha256=allparts.hexdigest())
for part in archive["parts"]:assert identity(part["path"])=={k:part[k]for k in("bytes","sha256")}
for name in("report.json",):add(archive_root/name,"archive/"+name)
driver_path=Path("/home/qian-qi/heptatorch-1b03-signbit97-current2019-run-v3/driver-report.json")
saved_path=Path("/home/qian-qi/heptatorch-1b03-saved-domain-supplements-v1/signbit97/report.json")
assert identity(driver_path)==dict(bytes=13907,sha256="a5917a4855b226637abd5c2187c9591eec77c98b0396dd3855a968a3689022cf")
assert identity(saved_path)==dict(bytes=5007,sha256="ecd78ea2d55a80d1cb7ea9edca5b61b7997f1c5726dc0a4a4a8a48bd81b116da")
driver=document(driver_path);saved=document(saved_path)
assert driver["status"]=="PASS_COMPLETE_ORIGINAL_SIGNBIT97_COMMON2019"and not driver["failures"]
assert driver["actual_original_gate"]["status"]=="PASS"and driver["actual_original_gate"]["native_executed"]and driver["actual_original_gate"]["Torch_executed"]
assert {k:driver["gate"][k]for k in("cases","native_sessions","frames","assertions","owner_snapshots","mapping_snapshots")}==dict(cases=97,native_sessions=106,frames=2347,assertions=8843,owner_snapshots=774,mapping_snapshots=12)
assert driver["source_files"]==504 and driver["all117_build_artifacts_and_all_source_ancestry_unchanged"]and driver["all12567_installed_snapshot_files_unchanged"]and driver["all17482_private_file_bytes_modes_physical_identities_unchanged"]
assert driver["negative_opcode_inputs_and_result_names_only"]and driver["all_original_packet_control_predicates_unchanged"]
assert not driver["numerical_expectations_modified"]and not driver["original_Owner_predicates_modified"]and not driver["original_reference_modified"]
assert saved["status"]=="PASS_COMPLETE_ORIGINAL_REPLAY_AND_EXACT_TENSOR_SAVED_OFFSET_DOMAIN"and saved["complete_original_physical_replay"]==driver["gate"]
assert saved["owner_observations"]==774 and saved["tensor_rows"]==1411 and saved["saved_rows"]==90 and saved["weak_rows"]==0
assert saved["maximum_Tensor_byte_offset"]==16 and saved["maximum_Saved_byte_offset"]==0 and saved["full_role_tables_decoded_from_original_raw_bytes"]
add(driver_path,"qualification/original-driver.json");add(saved_path,"qualification/saved-domain-report.json")

github=json.loads("{\"ref\":{\"content\":[{\"type\":\"text\",\"text\":\"Action completed.\"}],\"structuredContent\":{\"content\":\"{\\\"ref\\\":\\\"refs/heads/codex/hia-signbit97-full-raw-20261215\\\",\\\"node_id\\\":\\\"REF_kwDOVvZx0NoAMHJlZnMvaGVhZHMvY29kZXgvaGlhLXNpZ25iaXQ5Ny1mdWxsLXJhdy0yMDI2MTIxNQ\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/refs/heads/codex/hia-signbit97-full-raw-20261215\\\",\\\"object\\\":{\\\"sha\\\":\\\"f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"type\\\":\\\"commit\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\"}}\",\"title\":\"hia-signbit97-full-raw-20261215\",\"modified_date\":null,\"url\":\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/ref/heads/codex/hia-signbit97-full-raw-20261215\",\"display_url\":\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/ref/heads/codex/hia-signbit97-full-raw-20261215\",\"display_title\":\"hia-signbit97-full-raw-20261215\",\"structuredContent\":{\"title\":\"hia-signbit97-full-raw-20261215\",\"content\":\"{\\\"ref\\\":\\\"refs/heads/codex/hia-signbit97-full-raw-20261215\\\",\\\"node_id\\\":\\\"REF_kwDOVvZx0NoAMHJlZnMvaGVhZHMvY29kZXgvaGlhLXNpZ25iaXQ5Ny1mdWxsLXJhdy0yMDI2MTIxNQ\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/refs/heads/codex/hia-signbit97-full-raw-20261215\\\",\\\"object\\\":{\\\"sha\\\":\\\"f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"type\\\":\\\"commit\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\"}}\",\"display_url\":\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/ref/heads/codex/hia-signbit97-full-raw-20261215\"}},\"isError\":false},\"commit\":{\"content\":[{\"type\":\"text\",\"text\":\"Action completed.\"}],\"structuredContent\":{\"content\":\"{\\\"sha\\\":\\\"f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"node_id\\\":\\\"C_kwDOVvZx0NoAKGYzZmJjNzAwY2Y0ZjIyNWI2ZDUyNWMzYThmZTE4NjA1ODdhYTI4ZmU\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"html_url\\\":\\\"https://github.com/TrillionniumFoundation/HeptaTorch/commit/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"author\\\":{\\\"name\\\":\\\"Codex\\\",\\\"email\\\":\\\"codex@openai.com\\\",\\\"date\\\":\\\"2026-12-15T19:31:25Z\\\"},\\\"committer\\\":{\\\"name\\\":\\\"Codex\\\",\\\"email\\\":\\\"codex@openai.com\\\",\\\"date\\\":\\\"2026-12-15T19:31:25Z\\\"},\\\"tree\\\":{\\\"sha\\\":\\\"ab14efb21913db232b722163137e8e66a1e87381\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/trees/ab14efb21913db232b722163137e8e66a1e87381\\\"},\\\"message\\\":\\\"Publish Signbit97 unchanged archive remainder phase 08 of09\\\",\\\"parents\\\":[{\\\"sha\\\":\\\"01e197d3c247b39cefdd0d6b0edcc43f9ac3bc52\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/01e197d3c247b39cefdd0d6b0edcc43f9ac3bc52\\\",\\\"html_url\\\":\\\"https://github.com/TrillionniumFoundation/HeptaTorch/commit/01e197d3c247b39cefdd0d6b0edcc43f9ac3bc52\\\"}],\\\"verification\\\":{\\\"verified\\\":false,\\\"reason\\\":\\\"unsigned\\\",\\\"signature\\\":null,\\\"payload\\\":null,\\\"verified_at\\\":null}}\",\"title\":\"f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\",\"modified_date\":null,\"url\":\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\",\"display_url\":\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\",\"display_title\":\"f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\",\"structuredContent\":{\"title\":\"f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\",\"content\":\"{\\\"sha\\\":\\\"f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"node_id\\\":\\\"C_kwDOVvZx0NoAKGYzZmJjNzAwY2Y0ZjIyNWI2ZDUyNWMzYThmZTE4NjA1ODdhYTI4ZmU\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"html_url\\\":\\\"https://github.com/TrillionniumFoundation/HeptaTorch/commit/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\\\",\\\"author\\\":{\\\"name\\\":\\\"Codex\\\",\\\"email\\\":\\\"codex@openai.com\\\",\\\"date\\\":\\\"2026-12-15T19:31:25Z\\\"},\\\"committer\\\":{\\\"name\\\":\\\"Codex\\\",\\\"email\\\":\\\"codex@openai.com\\\",\\\"date\\\":\\\"2026-12-15T19:31:25Z\\\"},\\\"tree\\\":{\\\"sha\\\":\\\"ab14efb21913db232b722163137e8e66a1e87381\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/trees/ab14efb21913db232b722163137e8e66a1e87381\\\"},\\\"message\\\":\\\"Publish Signbit97 unchanged archive remainder phase 08 of09\\\",\\\"parents\\\":[{\\\"sha\\\":\\\"01e197d3c247b39cefdd0d6b0edcc43f9ac3bc52\\\",\\\"url\\\":\\\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/01e197d3c247b39cefdd0d6b0edcc43f9ac3bc52\\\",\\\"html_url\\\":\\\"https://github.com/TrillionniumFoundation/HeptaTorch/commit/01e197d3c247b39cefdd0d6b0edcc43f9ac3bc52\\\"}],\\\"verification\\\":{\\\"verified\\\":false,\\\"reason\\\":\\\"unsigned\\\",\\\"signature\\\":null,\\\"payload\\\":null,\\\"verified_at\\\":null}}\",\"display_url\":\"https://api.github.com/repos/TrillionniumFoundation/HeptaTorch/git/commits/f3fbc700cf4f225b6d525c3a8fe1860587aa28fe\"}},\"isError\":false}}")

for label,result in github.items():
 assert not result.get("isError")
 value=json.loads(result["structuredContent"]["content"])
 if label=="ref":assert value["ref"]=="refs/heads/codex/hia-signbit97-full-raw-20261215"and value["object"]["sha"]==parent
 else:assert value["sha"]==parent and value["tree"]["sha"]==chain[-1]["tree"]=="ab14efb21913db232b722163137e8e66a1e87381"
 control("publication/github-official/"+label+".json",json.dumps(result,sort_keys=True,indent=2)+"\n")
add(Path(__file__),"publication/final-capture.py")
summary=dict(schema="heptatorch.signbit97.complete-publication-and-qualification.v3",status="PASS_COMPLETE_ORIGINAL97_FULL_RAW_PUBLICATION_AND_TERMINAL_STREAM_CLOSURE",
 source_branch="codex/hia-signbit97-1b03-20261215",source_commit="bc88250b981e2b0096bb7c73aa93dee7e0f25c00",
 raw_branch="codex/hia-signbit97-full-raw-20261215",remote_commit=parent,remote_tree=chain[-1]["tree"],
 original_driver=identity(driver_path),saved_domain_report=identity(saved_path),
 functions=driver["functions"],units=driver["units"],source_sha256=driver["source_sha256"],native_sha256=driver["native_sha256"],build_sha256=driver["build_sha256"],
 original_cases=97,native_sessions=106,frames=2347,assertions=8843,owner_observations=774,mapping_snapshots=12,packet_controls=13,successful_FE_transactions=6,failed_FE_transactions=6,allocation_recoveries=2,
 original_reference_timeout_seconds=300,outer_native_phase_configured_timeout_seconds=driver["executions"]["signbit97"]["timeout_seconds"],actual_native_phase_seconds=driver["executions"]["signbit97"]["elapsed_seconds"],
 tensor_rows=1411,saved_rows=90,weak_rows=0,full_role_tables=8,maximum_tensor_byte_offset=16,maximum_saved_byte_offset=0,
 complete_archive=dict(bytes=size,sha256=allparts.hexdigest(),raw_files=3619,raw_bytes=453523584,members=3620,selected_transport_parts=10,original_parts_preserved=4),
 original_archive_every_member_already_read_back=True,archive_sha_and_all_selected_and_original_part_bytes_rechecked=True,
 original_snapshot_bytes_not_duplicated_in_archive=12567,all_original_snapshot_checks_retained=True,
 original_unknown_phase01_preserved_and_fenced=True,actual_phase01_http408_and_failed_authority_preserved=True,recovered_exact_original_prepared_commit=True,
 original_phases02_to04_never_executed=True,original_archive_report_publication_false_field_not_rewritten=True,
 published_unique_files=66,published_bytes=238204667,git_commands=commands,complete_git_streams=streams,preflight_streams=preflights,
 authoritative_terminal_jobs=6,complete_remainder_child_receipts=9,complete_commit_chain=chain,published_file_inventory=staged,
 numerical_and_Owner_predicates_modified=False,reference_modified=False,obsolete_negative_opcodes_only_rebound_with_whole_inverse=True,
 application_oracle_or_native_executed_by_this_closure=False,raw_publication_complete=True,original35_additional_groups=1,original35_additional_cases=97,
 full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0,project_status="HOLD")
control("qualification.json",json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n")
bundle=dict(schema="heptatorch.signbit97.verbatim-publication-proof-bundle.v3",files=files,identities=facts,summary=summary)
b=(json.dumps(bundle,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
(OUT/"bundle.json").write_bytes(b)
report=dict(status=summary["status"],bundle=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest()),text_files=len(files),text_bytes=sum(x["bytes"]for x in facts.values()),git_commands=commands,complete_git_streams=streams,preflight_streams=preflights,remote_commit=parent,remote_tree=chain[-1]["tree"])
(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True),flush=True)
