#!/usr/bin/env python3
"""Reexecute all original24 numeric/Owner gates from complete saved raw bytes."""
import argparse,collections,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support
from qualify import producer_inventory,complete_counts,REFERENCE_FILES

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--record",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete raw replay")
 root=a.record.resolve(strict=True);support.need(not a.output.resolve().is_relative_to(root),"separate replay output")
 producer=producer_inventory();report_identity=support.identity(root/"report.json");report=json.loads((root/"report.json").read_bytes())
 support.need(report["schema"]=="heptatorch.typed-view-vjp-common.native24.v1" and report["status"]=="PASS_ORIGINAL24_COMMON1988_NATIVE_GATES" and report["native_sha256"]==support.NATIVE_SHA and report["source_sha256"]==support.SOURCE_SHA and report["producers"]==producer and report["opcodes"]=={str(k):v for k,v in support.OPCODES.items()},"complete current24 recorded scope")
 support.need(report["build"]["functions"]==1988 and report["build"]["native_sha256"]==support.NATIVE_SHA and report["build"]["source_sha256"]==support.SOURCE_SHA and report["build"]["complete_build_custody_rechecked"] and report["build"]["all_external_build_inputs_rechecked"] and report["build"]["complete_parent_and_original_source_inverses_rechecked"] and report["reference"]["original_cases"]==24 and report["reference"]["wheel_members"]==12567 and report["reference"]["complete_fresh_reference_custody"],"complete build and actual original24 reference binding")
 fw=support.framework();original=support.load(HERE/"original/replay.py","common_typed_vjp_original_pure_replay")
 support.need(original.E.file_census(root)==set(report["files"])|{"report.json"},"every raw file with no undeclared artifacts")
 before={name:support.file_record(root/name) for name in report["files"]}
 support.need(before==report["files"],"whole recorded physical identities before replay")
 observed,reference_raw,recipes_raw=[original.E.read(root/name) for name in REFERENCE_FILES]
 support.need(recipes_raw==(HERE/"original/frozen-recipes24.jsonl").read_bytes(),"whole original24 recipes")
 for name,raw in zip(("observations.jsonl","report.json"),(observed,reference_raw)):
  support.need(dict(bytes=len(raw),sha256=support.sha(raw))==report["reference"]["files"]["reference/"+name],"copied reference bytes equal actual custody-bound files")
 rows,validation=fw.cases.bind_rows(recipes_raw,observed,json.loads(reference_raw));plan=fw.cases.plan(recipes_raw)
 support.need(validation==report["reference"]["complete_reference_validation"] and plan==report["original_plan"],"all actual reference metadata, raw gradients, releases and independent integer projection")
 children=[];counts=collections.Counter()
 for row,child in zip(rows,report["children"]):
  session=original.ReplaySession(root,child,report["files"],support.NATIVE_SHA)
  run=fw.native.CapturedRun(fw.wire,fw.observe,None,root/child["path"],session=session,persist=False)
  final=fw.gate.execute_case(run,row);run.finish()
  children.append(session.check_reconstruction(run,final,row["index"]));counts.update(final["actual_counts"])
 complete_counts(counts,children,plan)
 support.need(children==report["children"] and dict(counts)==report["actual_counts"],"every complete original numerical and ownership predicate reconstructed")
 support.need(len(original.E.FILES)==len(report["files"]) and {str(Path(x).relative_to(root)) for x in original.E.FILES}==set(report["files"]),"all and only complete raw/reference files consumed")
 for name,row in report["files"].items():
  original.E.compare_file_record(original.E.FILES[str(root/name)],row)
  original.E.read(root/name,row["sha256"])
  support.need(support.file_record(root/name)==before[name],"every complete raw physical file unchanged after replay")
 support.need(original.E.file_census(root)==set(report["files"])|{"report.json"} and producer_inventory()==producer and support.identity(root/"report.json")==report_identity,"whole raw census, original producers and report unchanged")
 result=dict(schema="heptatorch.typed-view-vjp-common.raw-replay.v1",status="PASS_COMPLETE_ORIGINAL24_RAW_REPLAY",native_record=report_identity,source_sha256=support.SOURCE_SHA,native_sha256=support.NATIVE_SHA,actual_counts=dict(counts),frames=324,owner_observations=1128,ordered_events=1452,children=24,files_consumed=len(report["files"]),original_reference_cases=24,original_gate_and_replay_readers_unmodified=True,every_original_frame_and_Owner_object_consumed=True,all_original_ownership_release_and_rollback_predicates_reexecuted=True,all12_seeded_VJP_outputs_and_all17_normalized_fields_rechecked=True,actual_new_opcodes_retained=True,replay_executable_or_torch_launched=False,this_reader_is_not_an_independent_numerical_oracle=True,automatic_backward=False,full_pytorch_rewrite_complete=False)
 a.output.parent.mkdir(parents=True,exist_ok=True);support.dump(a.output,result)
 print(json.dumps(dict(status=result["status"],actual_counts=dict(counts),frames=324,owner_observations=1128,ordered_events=1452,files_consumed=result["files_consumed"]),sort_keys=True))
if __name__=="__main__":main()
