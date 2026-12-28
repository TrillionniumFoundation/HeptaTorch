"""Strict offline small-record verification. Never executes SOURCE, HIA or native."""
import hashlib,json,os,resource,signal,stat,sys
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict reader")
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
 root=Path(__file__).absolute().parent
 def read(n):
  p=root/n;need(p.is_relative_to(root)and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
  a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");b=p.read_bytes();z=p.stat()
  need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable full read");return b
 lock=parse(read("LOCK.json"));mr=read("MANIFEST.json");need(pin(mr)==lock["manifest"],"whole manifest")
 manifest=parse(mr);members=set(manifest["files"])|{"LOCK.json","MANIFEST.json"}
 need(members==set(lock["members"])and len(members)==64,"closed64")
 observed=set()
 for p in root.rglob("*"):
  need(not p.is_symlink()and(stat.S_ISREG(p.lstat().st_mode)or stat.S_ISDIR(p.lstat().st_mode)),"ordinary archive")
  if p.is_file():observed.add(p.relative_to(root).as_posix())
 need(observed==members,"complete membership")
 raw={n:read(n)for n in members}
 for n,p in manifest["files"].items():need(pin(raw[n])==p,"whole member "+n)
 L=parse(raw["ORIGINAL_LOCATORS.json"])["files"]
 for row in L.values():need(pin(raw[row["file"]])=={k:row[k]for k in("bytes","sha256")},"whole original locator")
 def ref(row):
  need(row["path"]in L,"original record included");b=raw[L[row["path"]]["file"]]
  need(pin(b)=={k:row[k]for k in("bytes","sha256")},"exact referenced record");return b
 p="source-proposal-v1/";a="actual-source-v1/";d=a+"receipts/getw32-fp8-complete-source-cast-v1/"
 R=parse(raw[p+"REPORT.json"]);I=parse(raw[p+"STATIC_SOURCE_INDEX.json"]);H=parse(raw[p+"HANDOFF.json"]);F=parse(raw[a+"FINAL_REPORT.json"])
 need(R["status"]=="PASS_COMPLETE_PHYSICAL_SOURCE_WITH_BOUND_MODELS"and F["status"]=="PASS_ACTUAL_COMPLETE_SOURCE_WITH_BOUND_MODELS","recorded scoped success")
 pending=["owner_complete","adjoint_complete","integer_getter_complete","client_diagnostics_complete","graph_lifecycle_complete"]
 for value in(R,I,H,F,parse(raw[a+"HANDOFF.json"])):
  need(value["full_original_semantic_core_reexecuted"]is False and value["full_SOURCE_admission"]is None and value["pending_historical_semantic_groups"]==pending,"all historical semantic groups remain pending")
 for k in("HIA_interpreter_executed","model_replayed","compiler_executed","linker_executed","native_executed","Torch_executed","prior_qualification_transferred"):need(R[k]is False,"no later execution "+k)
 need(ref(R["source_index"])==raw[p+"STATIC_SOURCE_INDEX.json"]and ref(H["report"])==raw[p+"REPORT.json"]and ref(F["report"])==raw[p+"REPORT.json"],"whole endpoint/report chain")
 need(ref(R["controller"])==raw[p+"SOURCE.py"]==raw["controls/SOURCE.py"],"complete actual source code")
 C=parse(raw["controls/CONTROL_MANIFEST.json"])
 for n in("SOURCE.py","RUN_SOURCE.py","MODEL_BINDING_CHECK.py","MODEL_SOURCE_INPUTS.json","RUN_SOURCE_INPUTS.json","MODELED_PHYSICAL_INDEX.original.json","ORIGINAL_SOURCE_SUPERVISOR.py","LOCAL_STAGE_ENTRY.py","CONTRACT.json"):need(pin(raw["controls/"+n])==C["files"][n],"published controller bytes")
 modeled=parse(raw["controls/MODELED_PHYSICAL_INDEX.original.json"])
 for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(set(I[group])==set(modeled[group])and len(I[group])==count,"all110 membership")
  for n,row in I[group].items():need({k:row[k]for k in("bytes","sha256")}=={k:modeled[group][n][k]for k in("bytes","sha256")},"all110 modeled content")
 need(I["limits"]==modeled["limits"]and len(I["limits"])==14 and I["unit_count"]==64,"original64/14")
 need(R["counts"]==dict(functions=4460,blocks=44254,instructions=211075,external_calls=25246,unit_count=64),"complete actual counts")
 q=parse(raw[d+"REQUEST.json"]);receipt=parse(raw[d+"RECEIPT.json"]);obs=parse(raw[d+"OBSERVED_CGROUP.json"])
 need(receipt["exit_code"]==0 and receipt["error"]is None and receipt["output_complete"]is True and receipt["observation_check"]is True and receipt["supervisor_timeout"]is False,"original actual termination")
 need(receipt["timeout_seconds"]==q["timeout_seconds"]==180 and receipt["memory_max_bytes"]==q["memory_max_bytes"]==2147483648,"original observed resources")
 need(obs["actual_command"]==receipt["command"]==q["command"]and obs["cwd"]==receipt["cwd"]==q["cwd"]and obs["unit"]==q["unit"]==receipt["unit"],"actual argv/cwd/unit")
 need(obs["uid"]==q["uid"]and obs["gid"]==q["gid"]and obs["memory_max"]=="2147483648"and obs["runtime_max_seconds"]==180,"live process and limits")
 need(obs["systemd_properties"]["MainPID"]==str(obs["pid"])and obs["systemd_properties"]["MemoryMax"]=="2147483648"and obs["systemd_properties"]["RuntimeMaxUSec"]=="3min","actual systemd resource data")
 need(q["source_script"]==pin(raw["controls/SOURCE.py"])and obs["request"]==pin(raw[d+"REQUEST.json"]),"one executed source identity")
 for key in("request","launch","observed_cgroup","stdout","stderr","unit_before","unit_after"):ref(receipt[key])
 need(raw[d+"stderr.log"]==b"","independent source stderr")
 launch=parse(raw[d+"LAUNCH.json"]);need(launch["argv"][0]=="/usr/bin/systemd-run","original systemd launch")
 need(obs["systemd_properties"]["Nice"]=="0"and obs["systemd_properties"]["CPUQuotaPerSecUSec"]=="infinity","no hidden CPU change")
 for ancestor in obs["ancestor_cgroups"]:
  if "memory.max"in ancestor:need(ancestor["memory.max"]in("max","2147483648"),"ancestor memory")
  if "cpu.max"in ancestor:need(ancestor["cpu.max"].split()[0]=="max","ancestor CPU")
 summary=parse(raw[d+"stdout.log"].strip().splitlines()[-1]);need(summary["status"]==R["status"],"source stdout status")
 need(ref(summary["handoff"])==raw[p+"HANDOFF.json"],"source stdout complete handoff")
 for kind in("source","materialization"):
  t="original-terminals/"+kind+"/";rq=parse(raw[t+"request.json"]);start=parse(raw[t+"started.json"]);end=parse(raw[t+"exit.json"])
  need(end["exit_code"]==0 and end["state"]=="exited"and end["output_complete"]is True and end["capture_error"]is None,"complete terminal "+kind)
  need(end["pid"]==start["pid"]and end["owner_pid"]==start["owner_pid"]and end["boot"]==start["boot"],"terminal process identity")
  need(end["bytes_seen"]==end["bytes_stored"]==len(raw[t+"output.log"]),"whole terminal stream")
  need(rq["executable"]=="/usr/bin/python3"and rq["env"]=={},"terminal command environment")
  if kind=="source":
   need(rq["args"]==["-I","-S","-B",q["cwd"]+"/RUN_SOURCE.py"],"original full outer command")
  else:
   m="actual-source-control-materialization-v1/"
   need(rq["args"][:4]==["-I","-S","-B","-c"]and len(rq["args"])==6,"materializer command")
   need(rq["args"][4].encode()==raw[m+"SOURCE.py"]and rq["args"][5].encode()==raw[m+"INPUTS.json"],"materializer raw code and input")
   mrpt=parse(raw[m+"REPORT.json"])
   need(mrpt["status"]=="PASS_COMPLETE_CONTROLS_AST_AND_INVERSES_ONLY"and mrpt["file_count"]==122 and len(mrpt["compiled"])==39,"whole preparation")
   need(mrpt["budget"]==dict(cpu_seconds=10,address_space_bytes=536870912,alarm_seconds=60),"original preparation budget")
   for k in("source_executed","HIA_interpreter_executed","model_executed","compiler_executed","native_executed"):need(mrpt[k]is False,"preparation only")
 pq=parse(raw[p+"ORIGINAL_MODEL_POSTCHECK_REQUEST.json"]);pr=parse(raw[p+"ORIGINAL_MODEL_POSTCHECK_RECEIPT.json"])
 pc=raw[p+"original-model-record-recheck/CHECK_MODELS.py"];pi=raw[p+"original-model-record-recheck/INPUTS.json"]
 need(pq["argv"]==["/usr/bin/python3","-I","-S","-B","-c",pc.decode(),pi.decode()],"unchanged original POST entire argv")
 need(pq["controller"]==pin(pc)and pq["input_declaration"]==pin(pi),"full POST inputs")
 need(pq["child_code_enforced_cpu_seconds"]==30 and pq["child_code_enforced_address_space_bytes"]==2147483648 and pq["child_code_enforced_alarm_seconds"]==pq["timeout_seconds"]==90,"POST original limits")
 need(pr["exit_code"]==0 and pr["stdout_EOF"]is True and pr["stderr_EOF"]is True,"POST full termination")
 need(pr["HIA_executed"]is False and pr["models_replayed"]is False and pq["HIA_executed"]is False and pq["models_replayed"]is False,"readonly POST")
 for k in("request","stdout","stderr"):ref(pr[k])
 need(raw[p+"original-model-postcheck.stderr.log"]==b"","independent POST stderr")
 inv=parse(raw[p+"ORIGINAL_MODEL_POSTCHECK_OUTPUT_INVERSE.json"]);before=inv["whole_before_utf8"].encode();after=inv["whole_after_utf8"].encode()
 need(pin(before)==inv["before"]and pin(after)==inv["after"]and after==pi,"full POST input inverse")
 bt=inv["before_token"].encode();at=inv["after_token"].encode()
 need(before.count(bt)==after.count(at)==1 and before.replace(bt,at,1)==after and after.replace(at,bt,1)==before,"unique output locator inverse")
 bq=parse(before);aq=parse(after);need(set(bq)==set(aq)and {k:v for k,v in bq.items()if k!="output"}=={k:v for k,v in aq.items()if k!="output"},"only POST output changed")
 old=parse(raw["controls/COMPLETED_POSTCHECK.original.json"]);new=parse(raw[p+"original-model-record-recheck/REPORT.json"])
 need(set(old)==set(new)and all(old[k]==new[k]for k in old if k not in("started_ns","finished_ns")),"complete POST equality except original two clocks")
 need(all(type(x[k])is int for x in(old,new)for k in("started_ns","finished_ns")),"raw nanosecond integers")
 bound=parse(raw[p+"COMPLETED_ORIGINAL_MODEL_BINDING.json"])
 need(bound["status"]=="PASS_EXISTING_MODELS_BOUND_TO_IDENTICAL_PHYSICAL110"and bound["original_models_replayed"]is False,"bound existing models")
 for k in("all32_complete_body_projection","all4428_ordinary_HIA_bodies_and_calls_unchanged","all_actual_model_results_equal_completed_record","all_original_4_8_130_4_32_6_and1302_8","original_P8_full36_table_unchanged"):need(bound[k]is True,"complete original model binding "+k)
 failure=parse(raw["preparation/EMPTY_TRANSFER_FAILURE.json"]);need(failure["status"]=="FAILED_TRANSPORT_PREPARATION_NO_EXECUTION"and failure["source_executed"]is False,"preserved preparation failure")
 transport=parse(raw["preparation/TRANSFER_LOCATOR_WHOLE_INVERSE.json"])
 for field in("before","after"):need(pin(transport["whole_"+field+"_utf8"].encode())==transport[field],"whole preparation locator inverse")
 need(transport["whole_after_utf8"].encode()==raw["actual-source-control-materialization-v1/INPUTS.json"]and transport["transport_bytes_and_all_controls_unchanged"]is True and transport["no_controller_execution_before_correction"]is True,"corrected preparation before execution")
 large=parse(raw["LARGE_PROOF_LOCATORS.json"]);need(large["large_files_embedded"]is False and large["lossless_permanent_large_proof_archive_pending"]is True,"large proof archive boundary")
 print(json.dumps(dict(status="PASS_SCOPED_SOURCE_SMALL_RECORD_ARCHIVE_ONLY",files=64,original_source_exit=0,original_source_seconds=receipt["elapsed_seconds"],resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),complete_physical_counts=R["counts"],bound_original_model_records=True,full_original_semantic_core_reexecuted=False,full_SOURCE_admission=None,pending_historical_semantic_groups=pending,large_proofs_embedded=False,SOURCE_reexecuted=False,HIA_executed=False,models_replayed=False,compiler_executed=False,native_executed=False),sort_keys=True))
if __name__=="__main__":main()
