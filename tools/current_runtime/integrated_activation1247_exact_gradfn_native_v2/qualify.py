#!/usr/bin/env python3
"""Execute strict explicit-getter protocol controls on one admitted final image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
def boot(pin):
 raw=(HERE/"source-contract.json").read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise AssertionError("externally pinned whole source contract")
 own=json.loads(raw);source=(HERE/"project.py").read_bytes()
 if hashlib.sha256(source).hexdigest()!=own["inputs"]["project.py"]:raise AssertionError("complete source framework")
 spec=importlib.util.spec_from_file_location("gradfn_native_project",HERE/"project.py")
 p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
 exec(compile(source,str(HERE/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
 return p
def process(p,native):
 directory=native.directory
 transport=json.loads(p.read(directory/"transport.json"));terminal=json.loads(p.read(directory/"native-terminal.json"))
 p.need(native.exit_code==0 and terminal["exit_code"]==0 and terminal["stdin_closed"]
  and terminal["stdout_EOF_observed_by_frozen_finish"] and terminal["stderr_EOF_observed_by_frozen_finish"],"actual native exit and both EOFs")
 return dict(path=directory.name,pid=native.pid,frames=native.frames,exit_code=0,
  stdout_EOF=True,stderr_EOF=True,family="explicit-gradfn-protocol",first_case=0,cases=3,
  requests_sha256=p.sha(p.read(directory/"requests.frames.bin")),
  responses_sha256=p.sha(p.read(directory/"responses.frames.bin")),
  owner_events_sha256=p.sha(p.read(directory/"owner-events.jsonl")),
  transport_sha256=p.sha(p.read(directory/"transport.json")),
  terminal_sha256=p.sha(p.read(directory/"native-terminal.json")))
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 for key in ("build","second-build","output"):ap.add_argument("--"+key,type=lambda x:Path(x).resolve(),required=True)
 for key in ("expected-first-build-sha256","expected-second-build-sha256","expected-native-sha256","expected-source-contract-sha256"):
  ap.add_argument("--"+key,required=True)
 args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=False)
 p=state=native=owners=None;processes=[]
 try:
  p=boot(args.expected_source_contract_sha256);state=p.setup(args);q=state["q"];ctx=state["ctx"]
  owners=q.Owners(args.output);Capture=q.capture_session_class(ctx["wire"])
  native=Capture(args.build/"heptatorch",args.output/"native-protocol",owners)
  ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
  result=state["gate"].execute(state,native)
  p.need({k:result[k] for k in p.EXPECTED}==p.EXPECTED,"all fixed actual native protocol controls")
  native.finish();processes.append(process(p,native));native=None
  p.dump(args.output/"actual.json",result);p.dump(args.output/"native-processes.json",processes)
  state["watched"].check();p.python()
  report=dict(schema="heptatorch.explicit-gradfn.native.v1",
   status="PASS_ACTUAL_EXPLICIT_GRADFN_PROTOCOL_AND_OWNER_CONTROLS",
   source_sha256=p.SOURCE,native_sha256=state["profile"]["native_sha256"],functions=p.FUNCTIONS,
   source_contract_sha256=args.expected_source_contract_sha256,expected=p.EXPECTED,
   native_processes=1,frames=processes[0]["frames"],owner_files=owners.records,
   profile_sha256=p.sha(p.read(args.output/"profile.json")),
   two_cold_admission_sha256=p.sha(p.read(args.output/"two-cold-admission.json")),
   source_input_manifest_sha256=p.sha(p.read(args.output/"source-input-manifest.json")),
   actual_sha256=p.sha(p.read(args.output/"actual.json")),
   native_processes_sha256=p.sha(p.read(args.output/"native-processes.json")),
   complete_two_cold_and_original800_admission=True,all_source_inputs_unchanged=True,
   original76_and_original804_separate_required=True,original76_pass_claimed=False,original804_pass_claimed=False,
   numerical_qualification_claimed=False,native_executed=True,Torch_executed=False,compiler_executed=False,
   all_invalid_packets_complete_Owner_including_pointer_unchanged=True,
   same_epoch_complete_Owner_contents_unchanged=True,mode0_complete_Owner_contents_unchanged=True,
   successful_owner_transport_pointer_identity_required=False,physical_readback_completed=False,
   full_pytorch_rewrite_complete=False)
  p.dump(args.output/"report.json",report)
  print(json.dumps({k:report[k] for k in ("status","source_sha256","native_sha256","expected","frames")},sort_keys=True),flush=True)
 except BaseException:
  original=traceback.format_exc();cleanup=[]
  if native is not None:
   try:
    native.finish()
    if p is not None:processes.append(process(p,native))
   except BaseException:cleanup.append(traceback.format_exc())
  failure=dict(status="FAIL",traceback=original,cleanup_errors=cleanup,native_processes=processes,
   owner_files=owners.records if owners is not None else {},
   phase=getattr(native,"phase",None),no_failed_case_reclassified=True,
   original76_and_original804_separate_required=True)
  with (args.output/"failure.json").open("x") as f:json.dump(failure,f,sort_keys=True,indent=2);f.write("\n")
  raise
if __name__=="__main__":main()
