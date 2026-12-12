#!/usr/bin/env python3
"""Pure replay of the isolated exact1411 original role7; unchanged original gate, full frames/Owner and actual H authority."""
from pathlib import Path
from collections import OrderedDict
import argparse,hashlib,importlib.util,json,stat,sys,traceback
PURE_HERE=Path(__file__).resolve().parent
HERE=PURE_HERE.parent/"rankn_i64_dims_singleton_role7_v1"
def boot(expected):
 raw=(HERE/"source-contract.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==expected
 c=json.loads(raw);p=HERE/"support.py";b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==c["local_inputs"]["support.py"]
 spec=importlib.util.spec_from_file_location("rankn152_resources_pure_support",p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def deny(event,args):
 if event in("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","resource.prlimit","resource.setrlimit"):raise RuntimeError("pure reader refuses live execution")
 if event=="import"and args and(args[0]=="torch"or args[0].startswith("torch.")):raise RuntimeError("pure reader refuses Torch")
 if event=="open"and args and isinstance(args[0],(str,bytes)):
  n=args[0].decode()if isinstance(args[0],bytes)else args[0]
  if n=="/proc"or n.startswith("/proc/"):raise RuntimeError("pure reader refuses live process read")
def census(root):
 result=set()
 for p in root.rglob("*"):
  if p.is_symlink():raise AssertionError("no symlink evidence")
  if p.is_file():result.add(str(p.relative_to(root)))
  elif not p.is_dir():raise AssertionError("no special evidence")
 return result
def pure_binding(s,expected):
 raw=s.read(PURE_HERE/"source-contract.json");s.need(s.sha(raw)==expected,"explicit new pure source contract")
 c=json.loads(raw)
 s.need(c["schema"]=="heptatorch.singleton1411.role7.independent-pure-source.v3"
  and c["original_native_source_contract_sha256"]=="f2377c40b53bdeacc47d8f18a986ded3ccd3d90953cbc40d859f5cea4f9b9d0d"
  and c["source_sha256"]==s.SOURCE_SHA=="2d67b07f1099ea4b65f2ef55ea69d8e404ff38dc67de74ba32bd8d64d27db668"
  and c["native_sha256"]==s.NATIVE_SHA=="2716f32f2d4d256d90eb748b97c707db58c22ba0021be14e94811749d4ba625e"
  and c["build_sha256"]==s.BUILD_SHA=="b6216dc4c849d56e01cd7b211e38098d46bf85bf654474332a9ccf30db4bf09c"
  and c["original_reader_sha256"]=="3fa1b84a1008435f33e78d59e784f6e7cd0884f265c734f25f02e5259fc13b63" and c["original_physical_reader_sha256"]=="9c470e6911763ce5c80e35103ae0d2603d54f1826962d9f9dcdd45c4b66d9313"
  and c["original_native_job_id"]=="1a269f434a7-10ced-e5c1"
  and c["original_native_report_sha256"]=="a8676ed08ca39afdc92fa376c71118f087b7b83d01a7aa6f5560764b0e283633"
  and c["native_launch_enabled"]is False and c["native_qualification_transferred"]is False
  and c["old_pure_failure_retained"]is True and len(c["original_inputs"])==22 and len(c["local_inputs"])==26,"complete explicit pure identity and scope")
 for name,row in c["original_inputs"].items():
  original=s.read(HERE/name);copy=s.read(PURE_HERE/"origins/original-22"/name)
  s.need(len(original)==row["bytes"]and s.sha(original)==row["sha256"]and copy==original,"all frozen22 native source inputs remain byte identical")
 for name,pin in c["local_inputs"].items():s.need(s.sha(s.read(PURE_HERE/name))==pin,"all complete new pure local sources")
 s.need(s.sha(s.read(HERE/"source-contract.json"))==c["original_native_source_contract_sha256"],"original native contract remains unchanged")
 return c
def main(a):
 s=boot(a.expected_contract_sha256)
 s.need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and"torch"not in sys.modules,"pure isolated CPython312")
 s.need(s.sha(s.read(Path(__file__)))==a.expected_reader_sha256,"entire pure reader externally pinned")
 sys.addaudithook(deny);a.directory=a.directory.resolve(strict=True);a.output=a.output.absolute()
 s.need(a.directory not in a.output.parents and a.directory!=a.output,"fresh replay outside immutable actual execution")
 a.output.mkdir(parents=True,exist_ok=False);sys.pycache_prefix=str(a.output/"NO_BYTECODE_CACHE")
 try:
  contract=s.contract(a.expected_contract_sha256);s.need(contract["native_launch_enabled"] is True,"explicit native gate contract")
  pure_contract=pure_binding(s,a.expected_pure_contract_sha256)
  lib=s.load(PURE_HERE/"physical_replay.py","rankn152_resources_fixed_physical_reader",pure_contract["local_inputs"]["physical_replay.py"])
  lib.read(PURE_HERE/"source-contract.json",a.expected_pure_contract_sha256)
  for name,pin in pure_contract["local_inputs"].items():lib.read(PURE_HERE/name,pin)
  s.need(lib.SOURCE==s.SOURCE_SHA and lib.NATIVE==s.NATIVE_SHA,"physical replay constants equal independently admitted source and native")
  original_census=census(a.directory);all_evidence={}
  for relative in sorted(original_census):
   raw=lib.read(lib.inside(a.directory,relative));all_evidence[relative]=dict(bytes=len(raw),sha256=s.sha(raw))
  report=lib.jsonfile(a.directory/"report.json",a.expected_report_sha256)
  s.need(report["schema"]=="heptatorch.rankn152.singleton1411.original-role7.native.v1"and report["status"]=="PASS_ORIGINAL_ROLE7_128MiB_SAME_REQUEST_RECOVERY_NATIVE_ONLY"
   and report["source_sha256"]==s.SOURCE_SHA and report["native_sha256"]==s.NATIVE_SHA and report["build_sha256"]==s.BUILD_SHA
   and report["functions"]==1411 and report["source_contract_sha256"]==a.expected_contract_sha256
   and report["reference_sha256"]==s.REFERENCE_SHA and report["cases_sha256"]==s.PLAN_SHA and report["cases"]==1
   and report["original_plan_roles"]==12 and report["selected_original_role"]==7
   and report["native_executed"] is report["Torch_executed"] is report["all_inputs_unchanged"] is True
   and report["single_fresh_build"] is True and report["two_cold_build_claimed"] is report["other_candidate_qualification_transferred"] is False
   and report["resource12_qualified"] is False and report["original_role7_qualified"] is True and report["old_roles0_to6_repeated"] is False
   and report["native_request_timeout_seconds"]==120 and report["native_timeout_seconds"]==1800 and report["maximum_output_bytes"]==134217728
   and report["original_db47_failure_retained"]is True and report["allocation_failure_site_observed"] is False
   and report["Owner_capture_limit_bytes"]==536870912 and report["wire_limit_unchanged"]==1048576
   and report["resource16_reference_sha256"]==s.REFERENCE_SHA and report["page_setup_reference_sha256"]==s.SETUP_REFERENCE_SHA
   and report["pressure_attempts_limit"]==128,"entire successful actual scope")
  s.need(a.directory not in a.terminal.absolute().parents and a.terminal.absolute()!=a.directory,"original H authority remains outside immutable native record census")
  authority=lib.jsonfile(a.terminal,a.expected_terminal_sha256)
  s.need(authority["job_id"]==a.expected_job_id,"actual external authority identity")
  outputs=authority.get("output_pages",[authority["output"]]if"output"in authority else [])
  parser=s.load(HERE/"authority.py","rankn152_full_H_pagination",contract["local_inputs"]["authority.py"])
  t,raws=parser.complete_h_authority(authority["terminal"],outputs,a.expected_job_id)
  s.need(raws["stderr"]==b"","complete successful native qualification stderr")
  emitted=json.loads(raws["stdout"].decode().splitlines()[-1]);s.need(emitted["report_sha256"]==a.expected_report_sha256 and emitted["counts"]==report["counts"] and emitted["status"]==report["status"],"whole emitted actual completion")
  c,rows,proof=s.admit(a.expected_contract_sha256,lib.read)
  s.need(proof==lib.jsonfile(a.directory/"source-proof.json"),"full original1409 and own1411 source/model/cold admission reconstructed")
  sources=lib.jsonfile(a.directory/"source-input-manifest.json",report["source_input_manifest_sha256"])
  for spelling,row in sources.items():
   snapshot=lib.read(lib.inside(a.directory,row["snapshot"]),row["sha256"])
   current=lib.read(Path(spelling),row["sha256"])
   s.need(current==snapshot and len(current)==row["bytes"]and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],"complete actual input/snapshot/current byte identity")
  state=s.helpers(lib.read);gate=s.load(HERE/"gate.py","rankn152_resources_frozen_replayed_gate",c["local_inputs"]["gate.py"],lib.read)
  controls=s.load(HERE/"source_controls.py","rankn152_resources_replayed_source_controls",c["local_inputs"]["source_controls.py"],lib.read)
  selected=s.load(HERE/"selected_scope.py","rankn1411_replayed_original_role7_selection",c["local_inputs"]["selected_scope.py"],lib.read)
  pagination=s.load(HERE/"pagination_controls.py","rankn1411_replayed_original_pagination26",c["local_inputs"]["pagination_controls.py"],lib.read)
  s.need(dict(original12=controls.check(s,c,gate,rows,state),selected_role7=selected.check_source(s,gate,rows,state),actual_pagination26=pagination.check(s,c,lib.read))==lib.jsonfile(a.directory/"source-controls.json"),"all original and explicitly selected corruption controls")
  ctx=state["ctx"];processes=lib.jsonfile(a.directory/"native-processes.json",report["native_processes_sha256"])
  actual=lib.jsonlines(a.directory/"actual.jsonl");s.need(len(actual)==1 and s.sha(lib.read(a.directory/"actual.jsonl"))==report["actual_sha256"],"every original case result")
  manifest=lib.jsonfile(a.directory/"owner-manifest.json",report["owner_manifest_sha256"])
  class Owners(lib.OwnerReader):
   def __init__(self,directory,manifest):
    self.directory=directory;self.rows=manifest["files"];self.cache=OrderedDict();self.observed=set()
    s.need({str(p.relative_to(directory))for p in(directory/"owners").iterdir()}=={r["path"]for r in self.rows.values()},"every and only actual Owner archive")
    s.need(sum(r["bytes"]for r in self.rows.values())==manifest["raw_bytes"]and sum(r["compressed_bytes"]for r in self.rows.values())==manifest["compressed_bytes"],"complete physical Owner totals")
  owners=Owners(a.directory,manifest);Replay=lib.replay_class(ctx["wire"]);totals=gate.counters();seen=0;result_rows=[];refusals=0
  s.need(len(processes)==report["native_processes"]==1 and len({p["pid"]for p in processes})==1,"one own-image child for only the original role7")
  for ordinal,process in enumerate(processes):
   replay=Replay(lib.inside(a.directory,process["path"]),process,owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
   s.need((process["path"],process["family"],process["first_case"],process["cases"])==("native-007","original-role7",7,1),"explicit original role7 partition")
   state["limits"]=state["limits_module"].Replay(state["capacity"],replay.directory,lib.read)
   selected.select(rows);result=gate.execute(state,replay,rows[7],totals);selected.validate_result(result,gate)
   s.need(result==actual[ordinal],"same complete original resource predicates/full result");seen+=1
   replay.phase="terminal-owner-audit";gate.audit(state,replay,totals,"terminal");replay.finish()
   s.need(replay.frames==process["frames"],"all recorded frames consumed");refusals+=replay.refusals;owners.cache.clear()
   result_rows.append(dict(path=process["path"],pid=replay.pid,frames=replay.frames))
   if (ordinal+1)%16==0:print(json.dumps(dict(stage="pure-rankn152_original_role7",processes=ordinal+1,total=1)),flush=True)
  s.need(seen==1 and owners.observed==set(owners.rows)and totals==report["counts"]and refusals==totals["actual_OOM_refusals"]+totals["reply_capacity_refusals"]+totals["transaction_refusals"]+totals["semantic_refusals"]+totals["stale_refusals"],"complete selected role7,whole counters,every actual OOM/stale rollback,and every Owner")
  selected.final_check(rows,totals,ctx["wire"],gate)
  s.need(sum(r["frames"]for r in result_rows)==report["frames"],"complete actual frame count")
  reference=dict(resource16=s.replay_custody(s.REFERENCE,state["custody"],lib.read),page_setup=s.replay_custody(s.SETUP_REFERENCE,state["custody"],lib.read));s.need(reference==lib.jsonfile(a.directory/"original-reference-custody.json"),"original fixed16 and setup reference custody remains fully reproducible")
  current_reference=s.replay_custody(a.directory,state["custody"],lib.read)
  s.need(report["reference_custody"]["installed_before_members"]==report["reference_custody"]["installed_after_members"]==12567 and len(report["reference_custody"]["original_eleven_checks"])==11 and all(v is True for v in report["reference_custody"]["original_eleven_checks"].values()),"all original11 and12567 gates")
  for spelling,row in list(lib.FILES.items()):s.need(len(lib.read(Path(spelling),row["sha256"]))==row["bytes"],"every read source/evidence byte unchanged")
  s.need(census(a.directory)==original_census and not Path(sys.pycache_prefix).exists()and not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"immutable complete native evidence; no Torch/native/cache")
  s.dump(a.output/"evidence-files.json",all_evidence);s.dump(a.output/"read-files.json",lib.FILES)
  result=dict(schema="heptatorch.rankn152.singleton1411.original-role7.pure.v1",status="PASS_ORIGINAL_ROLE7_128MiB_AND_COMPLETE_PHYSICAL_REPLAY",
   native_report_sha256=a.expected_report_sha256,native_job_id=a.expected_job_id,source_sha256=s.SOURCE_SHA,native_sha256=s.NATIVE_SHA,
   pure_source_contract_sha256=a.expected_pure_contract_sha256,old_pure_failure_job_id="1a269f9bc96-10ced-e61c",old_pure_failure_retained=True,
   cases=1,original_plan_roles=12,selected_original_role=7,counts=totals,processes=1,frames=report["frames"],refusals=refusals,Owner_files=len(owners.rows),Owner_raw_bytes=manifest["raw_bytes"],
   complete_original_gate_reexecuted=True,complete_request_response_Owner_sequence=True,native_or_Torch_executed=False,
   other_candidate_qualification_transferred=False,full_upstream_contract_qualified=False,all_fixed12_resource_and_recovery_gates_replayed=False,original_role7_only_replayed=True,old_roles0_to6_repeated=False,original_db47_failure_retained=True,
   maximum_I64_result128MiB_completely_compared=True,Owner_capture_limit_bytes=536870912,wire_limit_unchanged=1048576,allocation_failure_site_claimed=False,rows=result_rows)
  s.dump(a.output/"report.json",result);print(json.dumps(dict(status=result["status"],cases=1,frames=result["frames"],Owner_files=result["Owner_files"],report_sha256=s.sha(s.read(a.output/"report.json")))),flush=True)
 except BaseException:
  s.dump(a.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),native_or_Torch_executed=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in("directory","output","terminal"):p.add_argument("--"+n,type=Path,required=True)
 for n in("expected-contract-sha256","expected-reader-sha256","expected-report-sha256","expected-terminal-sha256","expected-job-id","expected-pure-contract-sha256"):p.add_argument("--"+n,required=True)
 main(p.parse_args())
