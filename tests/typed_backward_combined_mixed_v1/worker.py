#!/usr/bin/env python3
"""Execute or purely replay every declared same-image automatic/explicit integration case."""
import argparse
import json
import os
from pathlib import Path
import signal
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import shared as S
import mixed_gate as G

def reference_rows(context,root):
    raw=S.read(root/"reference/observations.jsonl")
    report=S.read(root/"reference/report.json")
    recipes=S.read(Path(context.support.HERE)/"recipes.jsonl")
    validation=context.model.validate(raw,json.loads(report),recipes)
    rows=[json.loads(x) for x in raw.splitlines()]
    G.plan(rows)
    return rows,validation,(raw,report,recipes)

def native(args,context,producer):
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    f=context.framework
    original_sources=f.old.original_inventory()
    report=dict(schema="heptatorch.combined2043.mixed6-native.v1",status="RUNNING",
        source_sha256=S.SOURCE_SHA,native_sha256=S.NATIVE_SHA,
        original_package=str(args.original_package),producers=producer,
        original_sources=original_sources,children=[],files={},native_executed=False,
        full_original136_gate_executed=False,full_original24_matrix_executed=False,
        this_is_an_additional_six_case_integration_gate=True,full_pytorch_rewrite_complete=False)
    current=None
    try:
        build=context.build.bind_current(args.build_report,args.binary)
        reference=context.reference.bind(args.reference)
        rows,validation,bodies=reference_rows(context,args.reference)
        S.need(validation==reference["complete_reference_validation"],
               "entire actual136 reference custody and independent IEEE model")
        report.update(build=build,reference=reference)
        for name,body in zip(context.execution.REFERENCE_FILES,bodies):
            with (output/name).open("xb") as stream:
                stream.write(body)
            report["files"][name]=S.file_record(output/name)
        for item in G.plan(rows):
            name="case-"+str(item["index"]).zfill(6)
            current=f.native.CapturedRun(f.wire,f.observe,args.binary,output/name)
            report["native_executed"]=True
            final=G.execute(context.gate,f,current,item)
            current.finish()
            census={str(p.relative_to(output)):S.file_record(p)
                    for p in sorted((output/name).rglob("*")) if p.is_file()}
            report["files"].update(census)
            child=dict(name=name,path=name,geometry_index=item["index"],frames=len(current.frames),
                owner_observations=len(current.owners),owner_objects=len(current.owner_objects),
                exit_code=current.session.poll(),native_sha256=current.session.binary_sha256,
                rollback_bytes=current.rollback_bytes,readonly_bytes=current.readonly_bytes,
                files={n:census[name+"/"+n] for n in sorted(f.replay.PRINCIPAL)},final=final)
            report["children"].append(child)
            current=None
            print(json.dumps(dict(completed=item["index"],kind=item["kind"],
                                  mixed_counts=final["mixed_counts"]),sort_keys=True),flush=True)
        totals=G.totals(report["children"])
        S.need(context.build.bind_current(args.build_report,args.binary)==build,
               "whole current117 artifacts, both complete input images and every ancestor unchanged")
        S.need(context.reference.bind(args.reference)==reference,
               "entire fresh actual136 reference and installation custody unchanged")
        S.need(S.inventory(args.original220,args.reader)==producer
               and f.old.original_inventory()==original_sources,"all complete current and original producers unchanged")
        S.need(f.replay.E.file_census(output)==set(report["files"]),"all actual raw files including complete Owner CAS")
        for name,record in report["files"].items():
            S.need(S.file_record(output/name)==record,"whole physical evidence unchanged")
        report.update(status="PASS_COMPLETE2043_MIXED6_NATIVE",**totals,
            complete_build_and_fresh_reference_bound_before_and_after=True,
            all_five_explicit_entries_tested_with_live_bound_gradients=True,
            original_clear_repeat_private_leaf_release_predicates_preserved=True,
            stale_version_with_existing_gradient_refused_without_mutation=True,
            full_Owner_late_rollback_and_temporary_result_reclamation_checked=True,
            explicit_output_reference_derivation="fresh first automatic gradient17; only export Version1->0",
            independent_integer_contribution_checked=True,raw_replay_required_separately=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
        if current is not None:
            try:
                code=current.failure()
                if code is None:
                    os.kill(current.session.pid,signal.SIGKILL)
                    until=time.monotonic()+5
                    while current.session.poll() is None and time.monotonic()<until:
                        time.sleep(.01)
                report["failed_child_exit_code"]=current.session.poll()
            except BaseException:
                report["cleanup_error"]=traceback.format_exc()
        raise
    finally:
        S.dump(output/"report.json",report)
    print(json.dumps(dict(status=report["status"],**totals),sort_keys=True),flush=True)
def replay(args,context,producer):
    root=args.record.resolve(strict=True)
    S.need(not args.output.resolve().is_relative_to(root),"separate pure replay output")
    report_identity=S.identity(root/"report.json")
    report=json.loads(S.read(root/"report.json"))
    S.need(report["schema"]=="heptatorch.combined2043.mixed6-native.v1"
           and report["status"]=="PASS_COMPLETE2043_MIXED6_NATIVE"
           and report["source_sha256"]==S.SOURCE_SHA and report["native_sha256"]==S.NATIVE_SHA
           and report["producers"]==producer,"exact whole qualified mixed record")
    S.need(report["build"]["functions"]==2043
           and all(report["build"].get(k) is True for k in (
               "complete_build_custody_rechecked","all_external_build_inputs_rechecked",
               "complete_parent_and_original_source_inverses_rechecked",
               "complete_both_input_images_and_ancestry_rechecked"))
           and report["reference"]["original_cases"]==136
           and report["reference"]["complete_fresh_reference_custody"],
           "whole recorded current/dual-parent build and actual complete reference custody")
    f=context.framework
    original=f.replay
    S.need(f.old.original_inventory()==report["original_sources"],
           "every complete original transport and Owner/replay producer")
    S.need(original.E.file_census(root)==set(report["files"])|{"report.json"},
           "all physical evidence and no unlisted files")
    before={name:S.file_record(root/name) for name in report["files"]}
    S.need(before==report["files"],"every complete raw file physical identity")
    raw,reference_report,recipes=[original.E.read(root/n) for n in context.execution.REFERENCE_FILES]
    S.need(recipes==S.read(Path(context.support.HERE)/"recipes.jsonl"),"all136 complete original recipes")
    for name,body in (("observations.jsonl",raw),("report.json",reference_report)):
        S.need(dict(bytes=len(body),sha256=context.support.sha(body))==
               report["reference"]["files"]["reference/"+name],
               "entire copied custody-bound actual reference")
    validation=context.model.validate(raw,json.loads(reference_report),recipes)
    S.need(validation==report["reference"]["complete_reference_validation"],
           "all136 actual reference rows and independent integer mathematics")
    rows=[json.loads(x) for x in raw.splitlines()]
    plan=G.plan(rows)
    S.need(len(report["children"])==len(plan)==6,"all declared additional integration cases")
    children=[]
    for item,child in zip(plan,report["children"]):
        session=original.ReplaySession(root,child,report["files"],S.NATIVE_SHA)
        run=f.native.CapturedRun(f.wire,f.observe,None,root/child["path"],session=session,persist=False)
        final=G.execute(context.gate,f,run,item)
        run.finish()
        children.append(session.check_reconstruction(run,final,item["index"]))
    totals=G.totals(children)
    S.need(children==report["children"] and all(report[k]==v for k,v in totals.items()),
           "every full original and added physical predicate and entire denominator reconstructed")
    S.need(len(original.E.FILES)==len(report["files"])
           and {str(Path(n).relative_to(root)) for n in original.E.FILES}==set(report["files"]),
           "all and only whole raw transport/reference/Owner files consumed")
    for name,row in report["files"].items():
        original.E.compare_file_record(original.E.FILES[str(root/name)],row)
        original.E.read(root/name,row["sha256"])
        S.need(S.file_record(root/name)==before[name],"every physical raw file unchanged after replay")
    S.need(original.E.file_census(root)==set(report["files"])|{"report.json"}
           and S.identity(root/"report.json")==report_identity
           and S.inventory(args.original220,args.reader)==producer
           and f.old.original_inventory()==report["original_sources"],
           "entire evidence census, record and complete producer bytes unchanged")
    result=dict(schema="heptatorch.combined2043.mixed6-raw-replay.v1",
        status="PASS_COMPLETE2043_MIXED6_PHYSICAL_REPLAY",native_record=report_identity,
        source_sha256=S.SOURCE_SHA,native_sha256=S.NATIVE_SHA,
        children=6,files_consumed=len(report["files"]),**totals,
        every_original_frame_and_Owner_CAS_consumed=True,
        all_added_full17_bound_gradient_preservation_and_reclamation_predicates_reexecuted=True,
        executable_or_Torch_launched=False,reader_is_not_an_independent_numerical_oracle=True,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    S.dump(args.output,result)
    print(json.dumps(result,sort_keys=True),flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("native","replay"),required=True)
    for name in ("original220","original-package","reader","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    for name in ("binary","build-report","reference","record"):
        parser.add_argument("--"+name,type=Path)
    args=parser.parse_args()
    S.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated complete integration execution or pure replay")
    for name in ("original220","original_package","reader"):
        setattr(args,name,getattr(args,name).resolve(strict=True))
    required=("binary","build_report","reference") if args.mode=="native" else ("record",)
    for name in required:
        S.need(getattr(args,name) is not None,"every explicit required current input")
        setattr(args,name,getattr(args,name).resolve(strict=True))
    producer=S.inventory(args.original220,args.reader)
    context=S.initialize(args.original220,args.original_package,args.reader)
    if args.mode=="native":
        native(args,context,producer)
    else:
        replay(args,context,producer)

if __name__=="__main__":
    main()
