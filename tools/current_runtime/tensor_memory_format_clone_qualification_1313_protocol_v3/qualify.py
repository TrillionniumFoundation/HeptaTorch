#!/usr/bin/env python3
"""Only ten protocol controls; original failed1190 native execution is preserved and not repeated."""
from pathlib import Path
import argparse,fcntl,gc,hashlib,importlib.util,json,sys,time,traceback
HERE=Path(__file__).resolve().parent
def boot(expected):
 raw=(HERE/"source-contract.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==expected
 c=json.loads(raw);p=HERE/"support.py";b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==c["local_inputs"]["support.py"]
 spec=importlib.util.spec_from_file_location("clone143_support",p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m,m.load_base()
def main(a):
 h,s=boot(a.expected_contract_sha256);s.need(s.sha(s.read(Path(__file__)))==a.expected_producer_sha256,"whole actual producer externally pinned")
 s.need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and "torch"not in sys.modules and Path.cwd()==s.ROOT,"fresh isolated CPython312 before Torch")
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();stage="admission";native=None;owners=None;state=None;custody_finished=False;processes=[];completed=0
 try:
  common=s.load(s.COMMON_PATH,"clone143_capture_common",s.COMMON_SHA)
  bind,sources=common.source_capture(a.output);c,previous,rows,proof,failure,old_processes,receipt=h.admit(s,a.expected_contract_sha256,bind);s.require_native_launch(previous)
  state=s.helpers(bind);q,ctx,strict,custody=(state[x]for x in("q","ctx","strict","custody"))
  gate=s.load(HERE/"gate.py","clone143_exact_gate",c["local_inputs"]["gate.py"],bind)
  controls=s.load(HERE/"source_controls.py","clone143_controls",c["local_inputs"]["source_controls.py"],bind)
  control_result=controls.check(h,s,c,previous,gate);s.dump(a.output/"source-controls.json",control_result)
  s.dump(a.output/"source-proof.json",proof)
  for path,raw in q.witness.source_inventory([h,s,common,q,strict,custody,gate,controls,*ctx["modules"],*list(sys.modules.values())]).items():
   s.need(bind(path,s.sha(raw))==raw,"entire actual imported source captured")
  bind(s.ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(s.ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
  s.dump(a.output/"source-input-manifest.json",sources)
  cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);state.update(sources=sources,cache=cache)
  stage="fixed-original-reference-custody"
  s.dump(a.output/"original-reference-custody.json",dict(original=s.replay_custody(s.REFERENCE,custody,bind),appended_view_fields=s.replay_custody(s.VIEW_REFERENCE,custody,bind)))
  # Custody reads add complete reference documents to the same captured input inventory.
  (a.output/"source-input-manifest.json").write_text(json.dumps(sources,sort_keys=True,indent=2)+"\n")
  totals=gate.counters();owners=q.Owners(a.output);Capture=q.capture_session_class(ctx["wire"])
  def finish(family,first,count):
   nonlocal native
   native.phase="terminal-owner-audit";gate.audit(state,native,totals,"terminal")
   native.finish();terminal=json.loads(s.read(native.directory/"native-terminal.json"))
   row=dict(path=str(native.directory.relative_to(a.output)),family=family,first_case=first,cases=count,pid=native.pid,frames=native.frames,exit_code=native.exit_code,
    stdout_EOF=terminal["stdout_EOF_observed_by_frozen_finish"],stderr_EOF=terminal["stderr_EOF_observed_by_frozen_finish"])
   for label,name in(("requests","requests.frames.bin"),("responses","responses.frames.bin"),("owner_events","owner-events.jsonl"),("transport","transport.json"),("terminal","native-terminal.json")):row[label+"_sha256"]=s.sha(s.read(native.directory/name))
   processes.append(row);native.events.clear();native.rows.clear();native=None;gc.collect()
   (a.output/"native-processes.json").write_text(json.dumps(processes,sort_keys=True,indent=2)+"\n")
  with a.oracle_lock.open("a+b")as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);stage="actual-strict-oracle";strict.start_oracle(state,a.output)
   s.need(receipt["elapsed_milliseconds"]+h.NEW_PROTOCOL_BUDGET*1000<=h.OLD_NATIVE_BUDGET*1000,"same cumulative native budget")
   stage="actual-wire-controls"
   native=Capture(s.COLD/"heptatorch",a.output/"protocol-native",owners)
   ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
   s.dump(a.output/"protocol.json",gate.protocol(state,native,totals));finish("protocol",0,10)
   stage="final-custody";custody_result=strict.finish_oracle(state,a.output);custody_finished=True
  s.need(totals==dict(gate.counters(),Owner_audits=12,protocol_refusals=10),"only ten protocol controls and all twelve audits; no original1190 native reexecution")
  for path,row in list(sources.items()):s.need(len(s.read(Path(path),row["sha256"]))==row["bytes"],"every original input unchanged at completion")
  s.dump(a.output/"owner-manifest.json",dict(files=owners.records,raw_bytes=sum(x["bytes"]for x in owners.records.values()),compressed_bytes=sum(x["compressed_bytes"]for x in owners.records.values())))
  seconds=time.monotonic()-started
  s.need(seconds<=h.NEW_PROTOCOL_BUDGET and receipt["elapsed_milliseconds"]+int(seconds*1000)<=h.OLD_NATIVE_BUDGET*1000,"bounded continuation inside original cumulative budget")
  report=dict(schema="heptatorch.clone143.protocol-continuation-native.v2",status="PASS_TEN_PROTOCOL_CONTROLS_OLD1190_NOT_REEXECUTED",
   source_sha256=s.SOURCE_SHA,functions=1313,native_sha256=s.NATIVE_SHA,build_sha256=s.BUILD_SHA,
   source_contract_sha256=a.expected_contract_sha256,producer_sha256=a.expected_producer_sha256,
   original_job_id=h.OLD_JOB,original_job_state="failed",original_job_exit_code=1,original_authority_sha256=h.OLD_AUTHORITY_SHA,
   original_failure_sha256=c["original_evidence"]["failure.json"]["sha256"],original_actual_sha256=c["original_evidence"]["actual.jsonl"]["sha256"],
   original_completed_cases=1190,original_cases_reexecuted=False,old_failure_preserved=True,
   reference_sha256=s.REFERENCE_SHA,view_fields_reference_sha256=s.VIEW_REFERENCE_SHA,cases_sha256=s.CASES_SHA,
   cases=10,counts=totals,native_processes=len(processes),frames=sum(x["frames"]for x in processes),
   native_processes_sha256=s.sha(s.read(a.output/"native-processes.json")),protocol_sha256=s.sha(s.read(a.output/"protocol.json")),
   owner_manifest_sha256=s.sha(s.read(a.output/"owner-manifest.json")),source_input_manifest_sha256=s.sha(s.read(a.output/"source-input-manifest.json")),
   reference_custody=custody_result,all_inputs_unchanged=True,native_executed=True,Torch_executed=True,
   original_reference_regenerated=False,single_fresh_build=True,two_cold_build_claimed=False,other_candidate_qualification_transferred=False,
   full_upstream_contract_qualified=False,original_elapsed_milliseconds=receipt["elapsed_milliseconds"],
   native_cumulative_budget_seconds=h.OLD_NATIVE_BUDGET,protocol_budget_seconds=h.NEW_PROTOCOL_BUDGET,seconds=seconds)
  s.dump(a.output/"report.json",report);print(json.dumps(dict(status=report["status"],counts=totals,frames=report["frames"],native_processes=len(processes),report_sha256=s.sha(s.read(a.output/"report.json")))),flush=True)
 except BaseException:
  error=traceback.format_exc();cleanup=[]
  if native is not None:
   try:native.finish()
   except BaseException:cleanup.append(traceback.format_exc())
  if state is not None and"wheel"in state and not custody_finished:
   try:strict.finish_oracle(state,a.output)
   except BaseException:cleanup.append(traceback.format_exc())
  s.dump(a.output/"failure.json",dict(status="FAIL",stage=stage,completed_cases=completed,traceback=error,cleanup_errors=cleanup,processes=processes,owner_files={}if owners is None else owners.records))
  raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).absolute(),required=True);p.add_argument("--oracle-lock",type=Path,required=True)
 p.add_argument("--expected-contract-sha256",required=True);p.add_argument("--expected-producer-sha256",required=True);main(p.parse_args())
