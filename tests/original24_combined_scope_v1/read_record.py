#!/usr/bin/env python3
"""Pure replay of every fixed24 successor frame and complete Owner CAS object."""
import argparse,collections,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import core

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("profile","inherited","record","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--mode",choices=("extension","inherited212"),required=True);a=p.parse_args()
 core.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete pure replay")
 c=core.Context(a.profile,a.inherited,a.mode);fw=c.framework;reader=c.raw_reader
 root=a.record.resolve(strict=True);core.need(not a.output.resolve().is_relative_to(root),"separate replay output")
 producer=c.inventory();report_id=core.identity(root/"report.json");report=json.loads((root/"report.json").read_bytes())
 core.need(report["schema"]=="heptatorch.original24-successor-scope.native.v1" and report["status"]=="PASS_FIXED24_SUCCESSOR_SCOPE_NATIVE" and report["source_sha256"]==c.profile.SOURCE_SHA and report["native_sha256"]==c.profile.NATIVE_SHA and report["functions"]==c.profile.FUNCTIONS and report["scope"]==c.description and report["producers"]==producer,"complete fixed successor scope and whole producer identities")
 build=report["build"]
 core.need(build["functions"]==c.profile.FUNCTIONS and build["native_sha256"]==c.profile.NATIVE_SHA and build["source_sha256"]==c.profile.SOURCE_SHA and all(build.get(k) is True for k in ("complete_build_custody_rechecked","all_external_build_inputs_rechecked","complete_parent_and_original_source_inverses_rechecked")),"recorded complete build and ancestry custody")
 core.need(report["reference"]["original_cases"]==24 and report["reference"]["wheel_members"]==12567 and report["reference"]["complete_fresh_reference_custody"],"actual full original24 fixed private reference")
 core.need(reader.E.file_census(root)==set(report["files"])|{"report.json"},"every raw file and no undeclared artifacts")
 before={name:core.file_record(root/name) for name in report["files"]};core.need(before==report["files"],"every recorded physical identity before replay")
 observed,reference_raw,recipes_raw=[reader.E.read(root/name) for name in core.REFERENCE_FILES]
 core.need(recipes_raw==(c.inherited_path/"original/frozen-recipes24.jsonl").read_bytes(),"whole original24 recipes including original12/12 labels")
 for name,raw in zip(("observations.jsonl","report.json"),(observed,reference_raw)):
  core.need(dict(bytes=len(raw),sha256=core.sha(raw))==report["reference"]["files"]["reference/"+name],"copied reference equals complete actual custody-bound bytes")
 rows,validation,additional=c.bind_rows(recipes_raw,observed,json.loads(reference_raw));plan=fw.cases.plan(recipes_raw)
 core.need(validation==report["reference"]["complete_reference_validation"] and additional==report["additional_reference_checks"] and plan==report["protocol_plan"],"all original reference and added exact mathematics/output17 checks reexecuted")
 core.need(len(rows)==len(report["children"])==24,"full original24 child population")
 children=[];counts=collections.Counter()
 for row,child in zip(rows,report["children"]):
  session=reader.ReplaySession(root,child,report["files"],c.profile.NATIVE_SHA)
  run=fw.native.CapturedRun(fw.wire,fw.observe,None,root/child["path"],session=session,persist=False)
  final=fw.gate.execute_case(run,row);run.finish()
  children.append(session.check_reconstruction(run,final,row["index"]));counts.update(final["actual_counts"])
 complete=c.complete_counts(counts,children,plan)
 core.need(children==report["children"] and dict(counts)==report["actual_counts"] and complete==report["complete_denominators"],"every numerical/Owner/release predicate and complete recorded observation reconstructed")
 core.need(len(reader.E.FILES)==len(report["files"]) and {str(Path(x).relative_to(root)) for x in reader.E.FILES}==set(report["files"]),"all and only complete raw/reference files consumed")
 for name,row in report["files"].items():
  reader.E.compare_file_record(reader.E.FILES[str(root/name)],row);reader.E.read(root/name,row["sha256"])
  core.need(core.file_record(root/name)==before[name],"every entire physical raw record unchanged")
 core.need(reader.E.file_census(root)==set(report["files"])|{"report.json"} and c.inventory()==producer and core.identity(root/"report.json")==report_id,"whole raw census and all producers/report unchanged")
 core.need("torch" not in sys.modules,"pure reader imports no Torch")
 result=dict(schema="heptatorch.original24-successor-scope.raw-replay.v1",status="PASS_COMPLETE_FIXED24_SUCCESSOR_SCOPE_RAW_REPLAY",scope=c.description,native_record=report_id,source_sha256=c.profile.SOURCE_SHA,native_sha256=c.profile.NATIVE_SHA,functions=c.profile.FUNCTIONS,actual_counts=dict(counts),complete_denominators=complete,children=24,files_consumed=len(report["files"]),original_reference_cases=24,scope_supported=12+len(c.added),scope_refused=12-len(c.added),all_original_files_unmodified=True,new_gate_cases_complete_byte_inverse=True,every_original_frame_and_Owner_object_consumed=True,all_original_ownership_release_and_rollback_predicates_reexecuted=True,all_supported_seeded_VJP_outputs_and_all17_fields_rechecked=True,original_reference_labels_unchanged=True,actual_new_opcodes_retained=True,replay_executable_or_torch_launched=False,this_reader_is_not_an_independent_numerical_oracle=True,automatic_backward=False,full_pytorch_rewrite_complete=False)
 a.output.parent.mkdir(parents=True,exist_ok=True);core.dump(a.output,result)
 print(json.dumps(dict(status=result["status"],scope=c.profile.SCOPE,mode=c.mode,actual_counts=dict(counts),complete_denominators=complete,files_consumed=result["files_consumed"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
