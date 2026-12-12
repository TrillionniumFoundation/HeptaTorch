#!/usr/bin/env python3
"""Actual one-image rankn_geometry_alias qualification against all2268 frozen observations."""
from pathlib import Path
import argparse,fcntl,gc,hashlib,importlib.util,json,sys,time,traceback
HERE=Path(__file__).resolve().parent
def boot(expected):
 raw=(HERE/"source-contract.json").read_bytes();assert hashlib.sha256(raw).hexdigest()==expected
 c=json.loads(raw);p=HERE/"support.py";b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==c["local_inputs"]["support.py"]
 spec=importlib.util.spec_from_file_location("rankn_geometry_alias_support",p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m
 exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main(a):
 s=boot(a.expected_contract_sha256);s.need(s.sha(s.read(Path(__file__)))==a.expected_producer_sha256,"whole actual producer externally pinned")
 s.need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and __debug__ and "torch"not in sys.modules and Path.cwd()==s.ROOT,"fresh isolated CPython312 before Torch")
 a.output.mkdir(parents=True,exist_ok=False);started=time.monotonic();stage="admission";native=None;owners=None;state=None;custody_finished=False;processes=[];completed=0
 try:
  common=s.load(s.COMMON_PATH,"rankn_geometry_alias_capture_common",s.COMMON_SHA)
  bind,sources=common.source_capture(a.output);c,rows,proof=s.admit(a.expected_contract_sha256,bind);s.need(c["native_launch_enabled"] is True,"explicit native qualification authorization")
  state=s.helpers(bind);q,ctx,strict,custody=(state[x]for x in("q","ctx","strict","custody"))
  gate=s.load(HERE/"gate.py","rankn_geometry_alias_exact_gate",c["local_inputs"]["gate.py"],bind)
  controls=s.load(HERE/"source_controls.py","rankn_geometry_alias_controls",c["local_inputs"]["source_controls.py"],bind)
  control_result=controls.check(s,c,gate);s.dump(a.output/"source-controls.json",control_result)
  s.dump(a.output/"source-proof.json",proof)
  for path,raw in q.witness.source_inventory([s,common,q,strict,custody,gate,controls,*ctx["modules"],*list(sys.modules.values())]).items():
   s.need(bind(path,s.sha(raw))==raw,"entire actual imported source captured")
  bind(s.ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(s.ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
  s.dump(a.output/"source-input-manifest.json",sources)
  cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);state.update(sources=sources,cache=cache)
  stage="fixed-original-reference-custody"
  s.dump(a.output/"original-reference-custody.json",dict(original=s.replay_custody(s.REFERENCE,custody,bind)))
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
   stage="actual-original2268"
   with(a.output/"actual.jsonl").open("x")as stream:
    for group,first in enumerate(range(0,len(rows),16)):
     native=Capture(s.D/"cold/heptatorch",a.output/("native-%03d"%group),owners)
     ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
     end=min(first+16,len(rows))
     for i in range(first,end):
      stage="original-case-%04d"%i
      (a.output/"current-case.json").write_text(json.dumps(rows[i],sort_keys=True,indent=2)+"\n")
      result=gate.execute(state,native,rows[i],totals);stream.write(json.dumps(result,sort_keys=True,allow_nan=False)+"\n");stream.flush();completed+=1
     finish("original2268",first,end-first)
     print(json.dumps(dict(stage="actual-rankn_geometry_alias",completed=completed,cases=len(rows))),flush=True)
   stage="final-custody";custody_result=strict.finish_oracle(state,a.output);custody_finished=True
  s.need(all(totals[k]==v for k,v in dict(cases=2268,success=2268,reference_queries=27216,reference_copies=216,aliases=6804,version_mutations=2268,release_events=9072,snapshots=60048,Owner_audits=20986,stale_refusals=9288,released_tensors=9288).items()),"entire original2268 alias/query/shared-Version/copy/release matrix")
  for path,row in list(sources.items()):s.need(len(s.read(Path(path),row["sha256"]))==row["bytes"],"every original input unchanged at completion")
  s.dump(a.output/"owner-manifest.json",dict(files=owners.records,raw_bytes=sum(x["bytes"]for x in owners.records.values()),compressed_bytes=sum(x["compressed_bytes"]for x in owners.records.values())))
  report=dict(schema="heptatorch.rankn_geometry_alias.complete-native-qualification.v1",status="PASS_ORIGINAL2268_ALIASES_NATIVE_ONLY",
   source_sha256=s.SOURCE_SHA,functions=1347,native_sha256=s.NATIVE_SHA,build_sha256=s.BUILD_SHA,
   source_contract_sha256=a.expected_contract_sha256,producer_sha256=a.expected_producer_sha256,reference_sha256=s.REFERENCE_SHA,cases_sha256=s.CASES_SHA,
   cases=2268,counts=totals,native_processes=len(processes),frames=sum(x["frames"]for x in processes),
   native_processes_sha256=s.sha(s.read(a.output/"native-processes.json")),actual_sha256=s.sha(s.read(a.output/"actual.jsonl")),
   owner_manifest_sha256=s.sha(s.read(a.output/"owner-manifest.json")),source_input_manifest_sha256=s.sha(s.read(a.output/"source-input-manifest.json")),
   reference_custody=custody_result,all_inputs_unchanged=True,native_executed=True,Torch_executed=True,
   original_reference_regenerated=False,single_fresh_build=True,two_cold_build_claimed=False,other_candidate_qualification_transferred=False,
   full_upstream_contract_qualified=False,rankn_core1998_qualification_transferred=False,rankn_OOM_qualified=False,rankn_autograd_qualified=False,seconds=time.monotonic()-started)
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
