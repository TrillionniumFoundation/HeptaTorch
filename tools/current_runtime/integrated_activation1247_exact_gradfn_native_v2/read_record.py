#!/usr/bin/env python3
"""Pure complete physical replay of explicit getter protocol controls."""
import argparse
from collections import OrderedDict
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
FROZEN_REPLAY="fc6aee39bbeefcfb0ae427f6b49b28bfa3e7ebdd68c62acb2dfb2732fb664dea"
def need(ok,message):
 if not ok:raise AssertionError("Explicit getter physical replay: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"complete canonical regular input")
 raw=path.read_bytes();b=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(b) and (pin is None or sha(raw)==pin),"stable complete input")
 return raw
def load(path,name,pin):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec);sys.modules[name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def census(directory):
 rows=set()
 for path in directory.rglob("*"):
  need(not path.is_symlink(),"no symlink in original complete execution")
  if path.is_file():
   need(path.stat().st_nlink==1,"no hard-linked physical record")
   rows.add(str(path.relative_to(directory)))
  else:need(path.is_dir(),"no special physical record")
 return rows
def dump(path,value):
 with Path(path).open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def run(args):
 directory=args.directory.resolve(strict=True);output=args.output.resolve()
 need(not output.is_relative_to(directory),"independent create-only reader output")
 output.mkdir(parents=True,exist_ok=False)
 this=read(Path(__file__).resolve());lib=None
 try:
  report=json.loads(read(directory/"report.json",args.expected_report_sha256))
  need(report["schema"]=="heptatorch.explicit-gradfn.native.v1"
   and report["status"]=="PASS_ACTUAL_EXPLICIT_GRADFN_PROTOCOL_AND_OWNER_CONTROLS"
   and report["expected"]==dict(geometries=3,reads=33,refusals=81)
   and report["native_processes"]==1 and report["native_executed"] is True
   and report["Torch_executed"] is False and report["compiler_executed"] is False
   and report["numerical_qualification_claimed"] is False
   and report["original76_pass_claimed"] is False and report["original804_pass_claimed"] is False
   and report["original76_and_original804_separate_required"] is True,"exact bounded protocol-only native report")
  own=json.loads(read(HERE/"source-contract.json",report["source_contract_sha256"]))
  need(own["inputs"]["read_record.py"]==sha(this),"reader frozen before native execution")
  p=load(HERE/"project.py","getter_reader_project",own["inputs"]["project.py"]);p.python()
  need(p.contract(report["source_contract_sha256"])==own and own["expected"]==p.EXPECTED,
       "entire source contract and dependencies unchanged")
  need(report["source_sha256"]==p.SOURCE and report["functions"]==p.FUNCTIONS==1177,
       "one final combined source identity")
  libpath=ROOT/"tools/current_runtime/empty_saved_view_lifetime/validation/replay.py"
  lib=load(libpath,"getter_original_physical_replay",FROZEN_REPLAY)
  original_replay_image=lib.NATIVE
  actual_files=census(directory)
  need({x.name for x in directory.iterdir()}=={"profile.json","two-cold-admission.json","source-input-manifest.json",
       "actual.json","native-processes.json","report.json","source-inputs","owners","native-protocol"},
       "all and only complete producer outputs")
  all_files={}
  for relative in sorted(actual_files):
   raw=lib.read(lib.inside(directory,relative));all_files[relative]=dict(bytes=len(raw),sha256=sha(raw))
  sources=lib.jsonfile(directory/"source-input-manifest.json",report["source_input_manifest_sha256"])
  snapshots=set()
  for spelling,row in sources.items():
   need(set(row)=={"bytes","sha256","mode","snapshot"} and row["snapshot"]=="source-inputs/"+row["sha256"]+".bin",
        "one complete source snapshot")
   path=Path(spelling)
   frozen=lib.read(lib.inside(directory,row["snapshot"]),row["sha256"]);current=lib.read(path,row["sha256"])
   need(current==frozen and len(current)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],
        "whole actual source and build bytes, mode and snapshot")
   snapshots.add(row["snapshot"])
  need({x for x in actual_files if x.startswith("source-inputs/")}==snapshots,"all and only original source snapshots")
  def bound(path,pin=None):
   path=Path(path)
   need(str(path) in sources,"every replayed dependency captured before native execution")
   row=sources[str(path)];need(pin is None or row["sha256"]==pin,"predeclared dependency pin")
   return lib.read(path,row["sha256"])
  def module(path,name,pin=None):
   raw=bound(path,pin);return load(path,name,sha(raw))
  bound(HERE/"source-contract.json",report["source_contract_sha256"])
  for name,pin in own["inputs"].items():bound(HERE/name,pin)
  for relative,pin in own["dependencies"].items():bound(ROOT/relative,pin)
  profile=lib.jsonfile(directory/"profile.json",report["profile_sha256"])
  admission=lib.jsonfile(directory/"two-cold-admission.json",report["two_cold_admission_sha256"])
  need(profile["source_sha256"]==p.SOURCE and profile["functions"]==1177
       and profile["native_sha256"]==report["native_sha256"] and admission["profile"]==profile
       and admission["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
       and admission["source_inverse"]["whole_actual_to_original800_source_chain_verified"] is True,
       "actual physical pair and whole original800 admission")
  candidate=ROOT/own["candidate_directory"]
  bound(candidate/"source-contract.json",own["candidate_contract_sha256"])
  cp=module(candidate/"project.py","getter_reader_candidate",own["candidate_project_sha256"])
  pp=ROOT/"tools/current_runtime/successor_admission/profile.py"
  pm=module(pp,"getter_reader_two_cold",own["dependencies"][str(pp.relative_to(ROOT))])
  again,physical_again=pm.admit_pair(Path(profile["build_directory"]),Path(profile["second_build_directory"]),
   cp.verify_source,expected_build_sha256=(profile["build_sha256"],profile["second_build_sha256"]),bind=bound)
  need(again==profile and physical_again==admission,"all original two-cold and complete source predicates reexecuted")
  qp=ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py"
  q=module(qp,"getter_reader_capture_helpers",own["dependencies"][str(qp.relative_to(ROOT))]);ctx=q.helpers()
  hp=ROOT/"tools/current_runtime/integrated_activation1177_gradfn_mode/history_model.py"
  history=module(hp,"getter_reader_physical_decoder",own["dependencies"][str(hp.relative_to(ROOT))])
  gate=module(HERE/"gate.py","getter_reader_exact_native_predicates",own["inputs"]["gate.py"])
  need(gate.EXPECTED==p.EXPECTED,"fixed original control denominators")
  for path,raw in q.witness.source_inventory([q,history,gate,pm,cp,*ctx["modules"],*list(sys.modules.values())]).items():
   if path==Path(__file__).resolve():continue
   need(bound(path)==raw,"all actual imported source bytes present before execution")
  processes=lib.jsonfile(directory/"native-processes.json",report["native_processes_sha256"])
  need(len(processes)==1,"exact one original native process")
  process=processes[0]
  need(process["path"]=="native-protocol" and type(process["pid"]) is int and process["pid"]>0
       and process["exit_code"]==0 and process["stdout_EOF"] is True and process["stderr_EOF"] is True
       and process["family"]=="explicit-gradfn-protocol" and process["first_case"]==0 and process["cases"]==3,
       "actual exact process and terminal identity")
  need({x.name for x in (directory/"native-protocol").iterdir()}==
       {"requests.frames.bin","responses.frames.bin","owner-events.jsonl","transport.json","native-terminal.json"},
       "five complete original physical stream records")
  class Owners(lib.OwnerReader):
   def __init__(self,root,rows):
    self.directory=root;self.rows=rows;self.cache=OrderedDict();self.observed=set()
    need(bool(rows),"nonempty complete physical Owner inventory")
    actual={str(x.relative_to(root)) for x in (root/"owners").iterdir()}
    need(actual=={row["path"] for row in rows.values()},"all and only original Owner archives")
  owners=Owners(directory,report["owner_files"])
  lib.NATIVE=profile["native_sha256"]
  Replay=lib.replay_class(ctx["wire"]);replay=Replay(directory/"native-protocol",process,owners)
  ctx["count"].initialize(ctx["prod"],ctx["wire"],replay,ctx["Memory"],ctx["life"])
  state=dict(ctx=ctx,project=cp,history_memory=history.Memory)
  result=gate.execute(state,replay)
  actual=lib.jsonfile(directory/"actual.json",report["actual_sha256"])
  need(json.loads(json.dumps(result,sort_keys=True,allow_nan=False))==actual,"complete actual result, counters, metadata and every raw Owner hash reproduced")
  need({key:result[key] for key in p.EXPECTED}==p.EXPECTED,"all three geometries,33 reads and81 refusals")
  replay.finish()
  need(replay.frames==process["frames"]==report["frames"] and replay.refusals==81,
       "every original frame consumed once and all exact refusal statuses replayed")
  need(owners.observed==set(owners.rows),"every complete original Owner archive consumed")
  p.python()
  for spelling,row in list(lib.FILES.items()):
   path=Path(spelling);raw=read(path,row["sha256"])
   need(len(raw)==row["bytes"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"every source and physical file unchanged after replay")
  need(census(directory)==actual_files and read(Path(__file__).resolve())==this,"complete execution census and reader remain unchanged")
  dump(output/"evidence-files.json",all_files);dump(output/"read-files.json",lib.FILES)
  final=dict(schema="heptatorch.explicit-gradfn.readback.v1",
   status="PASS_ALL_EXPLICIT_GETTER_NATIVE_PROTOCOL_PREDICATES_REPLAYED",
   source_sha256=p.SOURCE,native_sha256=profile["native_sha256"],functions=1177,
   native_report_sha256=args.expected_report_sha256,reader_sha256=sha(this),
   frozen_replay_source_sha256=FROZEN_REPLAY,only_replay_constant_adapted="NATIVE",
   original_replay_native_constant=original_replay_image,
   expected=p.EXPECTED,native_processes=1,frames=replay.frames,refusal_frames=replay.refusals,
   physical_owner_files=len(owners.rows),physical_owner_bytes=sum(row["bytes"] for row in owners.rows.values()),
   complete_original800_and_two_cold_replayed=True,whole_actual_result_and_counters_equal=True,
   complete_execution_census_verified=True,all_original_frames_and_owners_consumed=True,
   numerical_qualification_claimed=False,original76_pass_claimed=False,original804_pass_claimed=False,
   original76_and_original804_separate_required=True,
   native_executed_by_reader=False,Torch_executed_by_reader=False,compiler_executed_by_reader=False,
   live_process_memory_read_or_written_by_reader=False,full_pytorch_rewrite_complete=False,
   evidence_files_sha256=sha((output/"evidence-files.json").read_bytes()),
   read_files_sha256=sha((output/"read-files.json").read_bytes()))
  dump(output/"report.json",final)
  print(json.dumps({k:final[k] for k in ("status","expected","frames","physical_owner_files")},sort_keys=True),flush=True)
 except BaseException:
  dump(output/"failure.json",dict(status="FAIL",traceback=traceback.format_exc(),
   complete_files_read=len(lib.FILES) if lib is not None else 0,no_failed_native_result_reclassified=True))
  raise
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--directory",type=Path,required=True);ap.add_argument("--expected-report-sha256",required=True)
 ap.add_argument("--output",type=Path,required=True);run(ap.parse_args())
if __name__=="__main__":main()
