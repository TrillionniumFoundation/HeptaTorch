#!/usr/bin/env python3
"""Reexecute every148 gradient/metadata/Owner/lifetime predicate from complete recorded bytes only."""
import argparse,collections,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import support,build_binding,gate,model,execution_support as X
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in("record","original-package","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete pure replay")
 root=a.record.resolve(strict=True);support.need(not a.output.resolve().is_relative_to(root),"separate replay result")
 producer=X.producer_inventory();report_identity=support.identity(root/"report.json");report=json.loads((root/"report.json").read_bytes())
 support.need(report["schema"]=="heptatorch.typed-backward221.native148.v1"and report["status"]=="PASS_COMPLETE_TYPED_BACKWARD148_NATIVE"
     and report["native_sha256"]==report["build"]["native_sha256"] and report["source_sha256"]==build_binding.SOURCE_SHA and report["producers"]==producer,"exact qualified148 record")
 support.need(report["build"]["functions"]==2069 and report["build"]["complete_build_custody_rechecked"]and report["build"]["all_external_build_inputs_rechecked"]
     and report["build"]["complete_parent_and_original_source_inverses_rechecked"]and report["reference"]["original_cases"]==148 and report["reference"]["wheel_members"]==12567
     and report["reference"]["complete_fresh_reference_custody"],"full complete build and actual reference custody")
 f=gate.framework(a.original_package);original=f.replay
 support.need(f.old.original_inventory()==report["original_sources"],"every unchanged original transport/Owner/replay source")
 support.need(original.E.file_census(root)==set(report["files"])|{"report.json"},"every raw file and no unexplained artifacts")
 before={name:X.file_record(root/name)for name in report["files"]};support.need(before==report["files"],"all physical raw identities before pure replay")
 raw,refraw,recipes=[original.E.read(root/n)for n in X.REFERENCE_FILES]
 support.need(recipes==(HERE/"recipes.jsonl").read_bytes(),"complete148 fixed raw recipes")
 for name,body in(("observations.jsonl",raw),("report.json",refraw)):
  support.need(dict(bytes=len(body),sha256=support.sha(body))==report["reference"]["files"]["reference/"+name],"all copied actual custody-bound bytes")
 validation=model.validate(raw,json.loads(refraw),recipes)
 support.need(validation==report["reference"]["complete_reference_validation"],"all148 actual reference and independent exact IEEE subchecks")
 rows=[json.loads(x)for x in raw.splitlines()];support.need(len(report["children"])==len(rows)==148,"all148 complete children")
 children=[];counts=collections.Counter()
 for row,child in zip(rows,report["children"]):
  session=original.ReplaySession(root,child,report["files"],report["native_sha256"])
  run=f.native.CapturedRun(f.wire,f.observe,None,root/child["path"],session=session,persist=False)
  final=gate.execute_case(f,run,row);run.finish();children.append(session.check_reconstruction(run,final,row["spec"]["index"]))
  counts.update(final["actual_counts"])
 totals=X.complete_counts(counts,children,rows)
 support.need(children==report["children"]and dict(counts)==report["actual_counts"]and all(report[k]==v for k,v in totals.items()),"every complete original physical predicate and exact denominator reconstructed")
 support.need(len(original.E.FILES)==len(report["files"])and{str(Path(n).relative_to(root))for n in original.E.FILES}==set(report["files"]),"all and only complete transport/reference/CAS files consumed")
 for name,row in report["files"].items():
  original.E.compare_file_record(original.E.FILES[str(root/name)],row);original.E.read(root/name,row["sha256"])
  support.need(X.file_record(root/name)==before[name],"every actual full physical raw file unchanged")
 support.need(original.E.file_census(root)==set(report["files"])|{"report.json"}and X.producer_inventory()==producer
     and support.identity(root/"report.json")==report_identity,"complete evidence census/report/producers unchanged")
 result=dict(schema="heptatorch.typed-backward221.raw-replay148.v1",status="PASS_COMPLETE_TYPED_BACKWARD148_RAW_REPLAY",
     native_record=report_identity,source_sha256=build_binding.SOURCE_SHA,native_sha256=report["native_sha256"],
     actual_counts=dict(counts),children=148,files_consumed=len(report["files"]),**totals,
     all132_actual_backward_cases_rechecked=True,every_original_frame_and_Owner_object_consumed=True,
     all_gradient_math_full17_leaf_binding_accumulation_clear_and_release_reexecuted=True,
     all_full_Owner_rollback_predicates_reexecuted=True,replay_executable_or_Torch_launched=False,
     reader_is_not_independent_numerical_oracle=True,full_pytorch_rewrite_complete=False)
 a.output.parent.mkdir(parents=True,exist_ok=True);support.dump(a.output,result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
