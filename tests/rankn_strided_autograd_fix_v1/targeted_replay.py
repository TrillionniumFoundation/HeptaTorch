#!/usr/bin/env python3
"""Reconstruct every targeted observation from complete original native frames."""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys
import importlib.util

HERE=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location("strided2398_targeted_whole_gate",HERE/"targeted.py")
target=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(target)
native,s,need=target.native,target.native.s,target.need
ORIGINAL=HERE.parent/"rankn_triangle_autograd_v1/replay.py"
ORIGINAL_SHA="8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
_raw=ORIGINAL.read_bytes()
need(hashlib.sha256(_raw).hexdigest()==ORIGINAL_SHA,"whole pinned original raw Owner reader")
_text=_raw.decode()
_selected={node.name:ast.get_source_segment(_text,node) for node in ast.parse(_text).body
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in ("Replay","inventory","json_lines")}
need(set(_selected)=={"Replay","inventory","json_lines"},"all complete original reader definitions")
cas=native.load(HERE.parent/"rankn_views/owner_cas.py","strided2398_target_owner_cas")
_scope=dict(native=native,s=s,cas=cas,struct=struct,json=json,Path=Path)
exec(compile("\n\n".join(_selected.values())+"\n",str(HERE/"unchanged-target-reader.py"),"exec"),_scope)
Replay,inventory,json_lines=(_scope[name] for name in ("Replay","inventory","json_lines"))
TRANSPORT_DERIVATION=dict(original=target.identity(ORIGINAL),
    unchanged_definitions={name:dict(bytes=len(body.encode()),sha256=s.sha(body.encode())) for name,body in _selected.items()},
    complete_original_definitions_unchanged=True)
need(ORIGINAL.read_bytes()==_raw,"whole original reader stable through import")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    target.arguments(parser)
    parser.add_argument("--native",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated no-site no-bytecode pure reader")
    root=args.native.resolve(strict=True)
    original=inventory(root)
    reader_sources={str(path.resolve()):target.identity(path) for path in
        (Path(__file__),ORIGINAL,HERE.parent/"rankn_views/owner_cas.py")}
    report=json.loads((root/"report.json").read_bytes())
    need(report["schema"]=="heptatorch.strided2398.targeted-native.v1"
         and report["status"]=="PASS_NATIVE_ACTUAL_STRIDED2398_TARGETED"
         and report["population"]==args.population and report["complete_population_attempted"] is True
         and report["whole_population_qualified"] is True and report["native_executed"] is True
         and report["actual_torch_differential"] is True and report["actual_torch_executed_this_run"] is False,
         "entire native targeted actual differential and original scope")
    binary,build_path=args.runtime.resolve(strict=True),args.build_report.resolve(strict=True)
    build=native.bind(binary,build_path,args.source_sha256,args.native_sha256)
    need(build==report["build"]==report["post_execution_build"],"all complete original paired source and products")
    cases,reader,recipes,digest=target.population(args.population)
    observed,reference=reader.read(args.reference.resolve(strict=True),recipes)
    need(reference==report["reference"] and digest==report["population_sha256"],"every complete original actual reference")
    count=len(recipes)
    expected=dict(cases=count,forward_success=count,backward_success=4*count,gradient_clear=count,
        prefix_rollbacks=(6 if args.population=="layout112" else 7)*count,stale_refusals=5*count,actual_mismatches=0)
    need(report["counts"]==report["required_counts"]==expected,"all fixed report counters before raw replay")
    required={str(path.relative_to(target.ROOT)) for path in target.producer_paths(reader)}
    need(set(report["sources"])==required,"entire exact producer source census")
    for name,pin in report["sources"].items():
        saved=root/"producer"/name
        need(target.identity(saved)==pin and saved.read_bytes()==(target.ROOT/name).read_bytes(),
             "every original complete native producer remains identical")
    need(report["original_native_derivation"]==native.DERIVATION
         and native.DERIVATION["complete_original_inverse"] is True,
         "complete original semantic and ownership gate recovered")
    need(target.identity(root/"cases.jsonl.gz")==report["complete_cases"],"whole compressed case stream")
    names=["case-%04d" % index for index in range(count)]
    need([row["directory"] for row in report["sessions"]]==names,"all original native process directories")
    counts={key:0 for key in expected}
    sessions,summaries=[],[]
    with gzip.open(root/"cases.jsonl.gz","rb") as stream:
        for index,(recipe,actual,session) in enumerate(zip(recipes,observed,report["sessions"])):
            need(session["exit_code"]==0 and session["stdout_EOF"] is True and session["stderr_EOF"] is True,
                 "every original process reached terminal stdout and stderr EOF")
            line=stream.readline()
            need(line and line.endswith(b"\n"),"every complete original case row")
            saved=json.loads(line)
            need(saved["id"]==recipe["id"] and saved["recipe_sha256"]==cases.digest(recipe)
                 and saved["actual_reference_sha256"]==cases.digest(actual)
                 and saved["directory"]==names[index] and saved["session"]==session
                 and saved["status"]=="PASS_NATIVE_ACTUAL_TARGETED_CASE",
                 "whole original case identity and successful process binding")
            run=Replay(root/names[index],build)
            outcome=target.execute(args.population,run,recipe,actual)
            need(outcome==saved["outcome"],"every complete original numerical and Owner observation replays exactly")
            need(outcome["backward_calls"]==len(outcome["backward"])==4
                 and outcome["clear_calls"]==1 and outcome["stale_refusals"]==5
                 and outcome["complete_prefix_rollbacks"]==(6 if args.population=="layout112" else 7)
                 and outcome["actual_differences"]==[] and outcome["all_owners_reclaimed"] is True,
                 "all per-case original denominators and exact results")
            sessions.append(run.finish(session))
            counts["cases"]+=1
            counts["forward_success"]+=1
            counts["backward_success"]+=outcome["backward_calls"]
            counts["gradient_clear"]+=outcome["clear_calls"]
            counts["prefix_rollbacks"]+=outcome["complete_prefix_rollbacks"]
            counts["stale_refusals"]+=outcome["stale_refusals"]
            counts["actual_mismatches"]+=len(outcome["actual_differences"])
            summaries.append({key:saved[key] for key in ("id","status","directory")})
        need(stream.read()==b"","no extra rows and entire gzip trailer consumed")
    need(counts==expected==report["counts"] and summaries==report["case_records"],
         "every report counter independently reconstructed from all original rows")
    for field in ("frames","owner_observations","rollback_frames"):
        need(sum(item[field] for item in sessions)==report[field],"all complete original "+field)
    need(native.bind(binary,build_path,args.source_sha256,args.native_sha256)==build,
         "every complete bound source and product unchanged after full read")
    need(reader.read(args.reference,recipes)[1]==reference,"every complete original actual reference unchanged")
    need(inventory(root)==original,"every original evidence file remains byte-identical")
    need(all(target.identity(path)==pin for path,pin in reader_sources.items()),"all complete reader producers unchanged")
    result=dict(schema="heptatorch.strided2398.targeted-replay.v1",
        status="PASS_COMPLETE_STRIDED2398_TARGETED_RAW_READBACK",population=args.population,
        population_sha256=digest,counts=counts,build=build,reference=reference,
        original_report=target.identity(root/"report.json"),original_inventory=original,
        complete_original_files=len(original),complete_original_bytes=sum(pin["bytes"] for pin in original.values()),
        sessions=sessions,complete_owner_bytes_read=sum(item["complete_owner_bytes_read"] for item in sessions),
        frames=sum(item["frames"] for item in sessions),owner_observations=sum(item["owner_observations"] for item in sessions),
        rollback_frames=sum(item["rollback_frames"] for item in sessions),
        transport_derivation=TRANSPORT_DERIVATION,original_native_derivation=native.DERIVATION,
        reader_sources=reader_sources,native_executed_by_reader=False,torch_executed_by_reader=False,
        original_evidence_modified=False,full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","population","counts","complete_original_files",
        "complete_owner_bytes_read","frames","owner_observations","rollback_frames")}),flush=True)


if __name__=="__main__":
    main()
