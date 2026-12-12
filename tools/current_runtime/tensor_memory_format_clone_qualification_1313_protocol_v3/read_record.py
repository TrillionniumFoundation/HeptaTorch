#!/usr/bin/env python3
"""Full original1190 replay, preserved historical failure, and actual ten-control continuation."""
from pathlib import Path
from collections import OrderedDict
import argparse,hashlib,importlib.util,json,stat,sys,traceback
HERE=Path(__file__).resolve().parent
def boot(expected):
 raw=(HERE/"source-contract.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==expected
 c=json.loads(raw);p=HERE/"support.py";b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==c["local_inputs"]["support.py"]
 spec=importlib.util.spec_from_file_location("clone143_pure_support",p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m,m.load_base()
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
def main(a):
 h,s=boot(a.expected_contract_sha256)
 s.need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and "torch"not in sys.modules,"pure isolated CPython312")
 s.need(s.sha(s.read(Path(__file__)))==a.expected_reader_sha256,"whole pure reader externally pinned")
 sys.addaudithook(deny);a.directory=a.directory.resolve(strict=True);a.output=a.output.absolute()
 s.need(a.directory!=h.OLD and h.OLD not in a.directory.parents and all(a.output!=p and p not in a.output.parents for p in(h.OLD,a.directory)),"new protocol and pure output outside immutable original evidence")
 a.output.mkdir(parents=True,exist_ok=False);sys.pycache_prefix=str(a.output/"NO_BYTECODE_CACHE")
 try:
  previous=s.contract(h.OLD_CONTRACT);lib=s.load(h.OLDQ/"physical_replay.py","clone143_original_full_physical_reader",previous["local_inputs"]["physical_replay.py"])
  originals={label:census(directory)for label,directory in(("original",h.OLD),("continuation",a.directory))}
  evidence={}
  for label,directory in(("original",h.OLD),("continuation",a.directory)):
   evidence[label]={}
   for relative in sorted(originals[label]):
    raw=lib.read(lib.inside(directory,relative));evidence[label][relative]=dict(bytes=len(raw),sha256=s.sha(raw))
  c,previous,rows,proof,failure,old_processes,old_receipt=h.admit(s,a.expected_contract_sha256,lib.read)
  report=lib.jsonfile(a.directory/"report.json",a.expected_report_sha256)
  s.need(report["schema"]=="heptatorch.clone143.protocol-continuation-native.v2"and report["status"]=="PASS_TEN_PROTOCOL_CONTROLS_OLD1190_NOT_REEXECUTED"
   and report["source_sha256"]==s.SOURCE_SHA and report["functions"]==1313 and report["native_sha256"]==s.NATIVE_SHA and report["build_sha256"]==s.BUILD_SHA
   and report["source_contract_sha256"]==a.expected_contract_sha256 and report["producer_sha256"]==c["local_inputs"]["qualify.py"]
   and report["original_job_id"]==h.OLD_JOB and report["original_job_state"]=="failed"and report["original_job_exit_code"]==1
   and report["original_authority_sha256"]==h.OLD_AUTHORITY_SHA and report["original_completed_cases"]==1190
   and report["original_failure_sha256"]==c["original_evidence"]["failure.json"]["sha256"]
   and report["original_actual_sha256"]==c["original_evidence"]["actual.jsonl"]["sha256"]
   and report["original_cases_reexecuted"] is False and report["old_failure_preserved"] is True
   and report["reference_sha256"]==s.REFERENCE_SHA and report["view_fields_reference_sha256"]==s.VIEW_REFERENCE_SHA and report["cases_sha256"]==s.CASES_SHA
   and report["cases"]==10 and report["native_processes"]==1
   and report["native_executed"] is report["Torch_executed"] is report["all_inputs_unchanged"] is True
   and report["original_reference_regenerated"] is report["other_candidate_qualification_transferred"] is report["two_cold_build_claimed"] is report["full_upstream_contract_qualified"] is False
   and report["single_fresh_build"] is True and report["original_elapsed_milliseconds"]==old_receipt["elapsed_milliseconds"]
   and report["native_cumulative_budget_seconds"]==h.OLD_NATIVE_BUDGET and report["protocol_budget_seconds"]==h.NEW_PROTOCOL_BUDGET,"complete actual protocol-only report and original failed identity")
  receipt=h.authority(s,lib.jsonfile(a.terminal,a.expected_terminal_sha256),a.expected_job_id,"succeeded",0,h.NEW_PROTOCOL_BUDGET,HERE/"qualify.py")
  request=receipt["request"];args=request["args"]
  s.need(args[args.index("--output")+1]==str(a.directory)
   and args[args.index("--expected-contract-sha256")+1]==a.expected_contract_sha256
   and args[args.index("--expected-producer-sha256")+1]==c["local_inputs"]["qualify.py"],"exact actual continuation arguments")
  s.need(receipt["raws"]["stderr"]==b""and old_receipt["elapsed_milliseconds"]+receipt["elapsed_milliseconds"]<=h.OLD_NATIVE_BUDGET*1000,"new actual success and unchanged total native budget")
  emitted=json.loads(receipt["raws"]["stdout"].decode().splitlines()[-1])
  s.need(emitted==dict(status=report["status"],counts=report["counts"],frames=report["frames"],native_processes=1,report_sha256=a.expected_report_sha256),"entire emitted native completion")
  for directory in(h.OLD,a.directory):
   s.need(proof==lib.jsonfile(directory/"source-proof.json"),"full original1300/combined1313 source and all parents recomputed")
   sources=lib.jsonfile(directory/"source-input-manifest.json")
   if directory==a.directory:s.need(s.sha(lib.read(directory/"source-input-manifest.json"))==report["source_input_manifest_sha256"],"new captured source manifest")
   for spelling,row in sources.items():
    snapshot=lib.read(lib.inside(directory,row["snapshot"]),row["sha256"]);current=lib.read(Path(spelling),row["sha256"])
    s.need(current==snapshot and len(current)==row["bytes"]and stat.S_IMODE(Path(spelling).stat().st_mode)==row["mode"],"all old/new actual source snapshot/current bytes and modes")
  state=s.helpers(lib.read);ctx=state["ctx"]
  old_gate=s.load(h.OLDQ/"gate.py","clone143_frozen_original_gate",h.OLD_GATE,lib.read)
  gate=s.load(HERE/"gate.py","clone143_documented_protocol_successor",c["local_inputs"]["gate.py"],lib.read)
  old_controls=s.load(h.OLDQ/"source_controls.py","clone143_frozen_original_controls",previous["local_inputs"]["source_controls.py"],lib.read)
  s.need(old_controls.check(s,previous,old_gate)==lib.jsonfile(h.OLD/"source-controls.json"),"all59 actual original source refusals reproduced")
  controls=s.load(HERE/"source_controls.py","clone143_continuation_controls",c["local_inputs"]["source_controls.py"],lib.read)
  s.need(controls.check(h,s,c,previous,gate)==lib.jsonfile(a.directory/"source-controls.json"),"all59+43 continuation refusals reproduced")
  actual=lib.jsonlines(h.OLD/"actual.jsonl");s.need(len(actual)==1190,"all original result rows")
  old_manifest=dict(files=failure["owner_files"],raw_bytes=sum(r["bytes"]for r in failure["owner_files"].values()),compressed_bytes=sum(r["compressed_bytes"]for r in failure["owner_files"].values()))
  new_manifest=lib.jsonfile(a.directory/"owner-manifest.json",report["owner_manifest_sha256"])
  class Owners(lib.OwnerReader):
   def __init__(self,directory,manifest):
    self.directory=directory;self.rows=manifest["files"];self.cache=OrderedDict();self.observed=set()
    s.need({str(p.relative_to(directory))for p in(directory/"owners").iterdir()}=={r["path"]for r in self.rows.values()},"every and only actual Owner archive")
    s.need(sum(r["bytes"]for r in self.rows.values())==manifest["raw_bytes"]and sum(r["compressed_bytes"]for r in self.rows.values())==manifest["compressed_bytes"],"all raw/compressed Owner byte totals")
  old_owners=Owners(h.OLD,old_manifest);new_owners=Owners(a.directory,new_manifest);Replay=lib.replay_class(ctx["wire"])
  old_totals=old_gate.counters();new_totals=gate.counters();result_rows=[];seen=0;refusals=0
  for ordinal,process in enumerate(old_processes):
   replay=Replay(lib.inside(h.OLD,process["path"]),process,old_owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
   first=ordinal*16;count=min(16,1190-first)
   s.need((process["path"],process["family"],process["first_case"],process["cases"])==("native-%03d"%ordinal,"original1190",first,count),"original ordered partitions")
   for i in range(first,first+count):
    s.need(old_gate.execute(state,replay,rows[i],old_totals)==actual[i],"whole frozen original1190 predicate and observed result")
    seen+=1
   replay.phase="terminal-owner-audit";old_gate.audit(state,replay,old_totals,"terminal");replay.finish()
   s.need(replay.frames==process["frames"],"all original frames exactly consumed");refusals+=replay.refusals;old_owners.cache.clear()
   result_rows.append(dict(directory="original",path=process["path"],pid=replay.pid,frames=replay.frames))
   if(ordinal+1)%16==0:print(json.dumps(dict(stage="pure-clone143-original1190",processes=ordinal+1,total=75)),flush=True)
  s.need(seen==1190 and all(old_totals[k]==v for k,v in h.ORIGINAL_COUNTS.items())and old_totals["protocol_refusals"]==0 and refusals==350,"all original1190 and350 refusals; no expectation changed")
  failed_process=h.failed_protocol_process(s,lib.read)
  replay=Replay(lib.inside(h.OLD,failed_process["path"]),failed_process,old_owners)
  ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
  historical=old_gate.counters()
  try:old_gate.protocol(state,replay,historical)
  except AssertionError as error:
   s.need(error.args==((7,1),)and replay.frames==4 and replay.refusals==1 and historical==old_gate.counters(),"exact historical wrong-expectation failure reproduced, not accepted as a passed check")
  else:raise AssertionError("historical failed gate must still fail")
  replay.finish();refusals+=replay.refusals;old_owners.cache.clear()
  result_rows.append(dict(directory="original",path="protocol-native",pid=replay.pid,frames=4,historical_gate_status="FAIL",actual_status=7,old_expected_status=1))
  s.need(old_owners.observed==set(old_owners.rows),"every old Owner including original partial failure consumed")
  new_processes=lib.jsonfile(a.directory/"native-processes.json",report["native_processes_sha256"])
  s.need(len(new_processes)==1,"one fresh actual protocol child")
  process=new_processes[0]
  s.need((process["path"],process["family"],process["first_case"],process["cases"])==("protocol-native","protocol",0,10),"exact successor protocol scope")
  s.need(process["pid"]not in{r["pid"]for r in old_processes}|{failed_process["pid"]},"new separate actual child identity")
  replay=Replay(lib.inside(a.directory,process["path"]),process,new_owners)
  ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
  s.need(gate.protocol(state,replay,new_totals)==lib.jsonfile(a.directory/"protocol.json",report["protocol_sha256"]),"all10 actual protocol controls and whole rollback replayed")
  replay.phase="terminal-owner-audit";gate.audit(state,replay,new_totals,"terminal");replay.finish();refusals+=replay.refusals
  s.need(new_totals==report["counts"]==dict(gate.counters(),Owner_audits=12,protocol_refusals=10)
   and replay.frames==report["frames"]==process["frames"]and new_owners.observed==set(new_owners.rows),"new entire counter/frame/Owner equality")
  result_rows.append(dict(directory="continuation",path=process["path"],pid=replay.pid,frames=replay.frames))
  s.need(refusals==361 and len(result_rows)==77,"350 original +1 historical failed expectation +10 successor refusals;77 physical children")
  reference=dict(original=s.replay_custody(s.REFERENCE,state["custody"],lib.read),appended_view_fields=s.replay_custody(s.VIEW_REFERENCE,state["custody"],lib.read))
  for directory in(h.OLD,a.directory):
   s.need(reference==lib.jsonfile(directory/"original-reference-custody.json"),"all original fixed reference custody reproduced")
   s.replay_custody(directory,state["custody"],lib.read)
  rc=report["reference_custody"]
  s.need(rc["installed_before_members"]==rc["installed_after_members"]==12567 and len(rc["original_eleven_checks"])==11 and all(v is True for v in rc["original_eleven_checks"].values()),"all11/12567 new actual oracle gates")
  for spelling,row in list(lib.FILES.items()):s.need(len(lib.read(Path(spelling),row["sha256"]))==row["bytes"],"every complete read unchanged")
  for label,directory in(("original",h.OLD),("continuation",a.directory)):s.need(census(directory)==originals[label],"both native evidence directories immutable")
  s.need(not Path(sys.pycache_prefix).exists()and not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch/native/process/cache in pure reader")
  s.dump(a.output/"evidence-files.json",evidence);s.dump(a.output/"read-files.json",lib.FILES)
  result=dict(schema="heptatorch.clone143.complete-continuation-pure.v2",status="PASS_ORIGINAL1190_AND_CORRECTED_PROTOCOL_COMPLETE_REPLAY_WITH_OLD_FAILURE_PRESERVED",
   original_job_id=h.OLD_JOB,original_job_state="failed",original_job_exit_code=1,original_authority_sha256=h.OLD_AUTHORITY_SHA,
   protocol_job_id=a.expected_job_id,protocol_job_state="succeeded",protocol_report_sha256=a.expected_report_sha256,
   source_sha256=s.SOURCE_SHA,functions=1313,native_sha256=s.NATIVE_SHA,build_sha256=s.BUILD_SHA,source_contract_sha256=a.expected_contract_sha256,
   original_counts=old_totals,protocol_counts=new_totals,cases=1190,protocol_cases=10,original_reference_refusals=350,
   historical_failed_protocol_frames=4,historical_failure_reproduced=True,actual_refused_frames=refusals,processes=77,
   frames=sum(r["frames"]for r in result_rows),Owner_files=len(old_owners.rows)+len(new_owners.rows),
   Owner_raw_bytes=old_manifest["raw_bytes"]+new_manifest["raw_bytes"],rows=result_rows,
   original_elapsed_milliseconds=old_receipt["elapsed_milliseconds"],protocol_elapsed_milliseconds=receipt["elapsed_milliseconds"],
   native_cumulative_budget_seconds=h.OLD_NATIVE_BUDGET,pure_budget_seconds=h.PURE_BUDGET,
   all_original1190_gate_functions_unchanged=True,all_original350_refusals_unchanged=True,complete_physical_streams_replayed=True,
   original1190_native_reexecuted=False,native_or_Torch_executed=False,qualification_transferred=False,full_upstream_contract_qualified=False)
  s.dump(a.output/"report.json",result)
  print(json.dumps(dict(status=result["status"],cases=1190,protocol_cases=10,frames=result["frames"],Owner_files=result["Owner_files"],report_sha256=s.sha(s.read(a.output/"report.json")))),flush=True)
 except BaseException:
  s.dump(a.output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),original_job_id=h.OLD_JOB,original_job_state="failed",native_or_Torch_executed=False));raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in("directory","output","terminal"):p.add_argument("--"+n,type=Path,required=True)
 for n in("expected-contract-sha256","expected-reader-sha256","expected-report-sha256","expected-terminal-sha256","expected-job-id"):p.add_argument("--"+n,required=True)
 main(p.parse_args())
