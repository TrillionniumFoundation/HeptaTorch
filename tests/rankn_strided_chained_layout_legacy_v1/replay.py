#!/usr/bin/env python3
"""Read all unchanged chained AD numerical, lifetime and complete Owner predicates."""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("chained_complete_native_predicates",HERE/"native.py")
native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
s,need=native.s,native.need
ORIGINAL=HERE.parent/"rankn_triangle_autograd_v1/replay.py"
ORIGINAL_SHA="8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
raw=ORIGINAL.read_bytes()
need(hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA,"whole unchanged original transport and Owner reader")
text=raw.decode()
selected={node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in ("Replay","inventory","json_lines")}
need(set(selected)=={"Replay","inventory","json_lines"},"all complete original transport definitions")
cas=native.load(HERE.parent/"rankn_views/owner_cas.py","chained_complete_owner_cas")
source="\n\n".join(selected.values())+"\n"
scopes=[]
for module in (native,native.old):
    scope=dict(native=module,s=s,cas=cas,struct=struct,json=json,Path=Path)
    exec(compile(source,str(HERE/"unchanged-transport.py"),"exec"),scope)
    scopes.append(scope)
Replay,OriginalReplay=scopes[0]["Replay"],scopes[1]["Replay"]
inventory=scopes[0]["inventory"]
TRANSPORT=dict(original=native.identity(ORIGINAL),
    definitions={name:dict(bytes=len(body.encode()),sha256=s.sha(body.encode())) for name,body in selected.items()},
    complete_original_definitions_unchanged=True,
    original_control_observer_binding_preserved=True)
need(ORIGINAL.read_bytes()==raw,"whole transport source unchanged during load")
EXPECTED=dict(cases_attempted=1032,forward_success=1032,view_constructions=2316,
    backward_success=4128,gradient_clear=1032,prefix_rollbacks=7476,
    stale_refusals=6444,actual_mismatches=0,capture_failures=0)


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    native.arguments(parser)
    parser.add_argument("--native",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated whole original numerical and lifetime reader")
    root=args.native.resolve(strict=True)
    originals=inventory(root)
    report=json.loads((root/"report.json").read_bytes())
    need(report["schema"]=="heptatorch.chained-as-strided2409.native.v1"
         and report["status"]=="PASS_NATIVE_ACTUAL_CHAINED_AS_STRIDED1032"
         and report["native_executed"] is True and report["actual_torch_differential"] is True
         and report["actual_torch_executed_this_run"] is False
         and report["complete_population_attempted"] is True
         and report["actual_population_or_predicates_changed"] is False,
         "literal complete native numerical qualification")
    need(report["counts"]==report["required_counts"]==EXPECTED and report["failures"]==[],
         "all fixed original denominators and zero original failures")
    need(report["observer_derivation"]==native.observer.DERIVATION
         and report["old2398_baseline_source"]==native.identity(native.BASELINE),
         "same complete original semantics and Owner derivation")
    binary,build_path=args.runtime.resolve(strict=True),args.build_report.resolve(strict=True)
    build=native.bind(binary,build_path)
    need(build==report["build"]==report["post_execution_build"],"same whole source and both actual cold builds")
    recipes=native.cases.cases()
    actual,reference=native.reader.read(args.reference.resolve(strict=True),recipes)
    need(len(recipes)==len(actual)==1032
         and native.cases.digest(recipes)==native.POPULATION==report["population_sha256"]
         and reference==report["reference"],"every fixed actual reference row and complete source identity")
    required={path.relative_to(native.ROOT).as_posix() for path in native.producer_paths()}
    need(set(report["sources"])==required,"exact whole native producer census")
    for name,pin in report["sources"].items():
        need(native.identity(root/"producer"/name)==pin==native.identity(native.ROOT/name)
             and (root/"producer"/name).read_bytes()==(native.ROOT/name).read_bytes(),
             "every saved and current original producer byte")
    reader_paths=set(native.producer_paths())|{Path(__file__),ORIGINAL,HERE.parent/"rankn_views/owner_cas.py"}
    reader_sources={str(path.resolve()):native.identity(path) for path in reader_paths}
    client=native.ROOT/"tests/differentiable_view_native_review/owner_client.py"
    need(native.identity(client)["sha256"]=="dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b",
         "complete actual own-child transport matches the literal original imported identity")
    reader_sources[str(client.resolve())]=native.identity(client)
    need(native.identity(root/"cases.jsonl.gz")==report["complete_cases"],"whole original compressed numerical stream")
    names=["original60015-controls","new60016-controls"]+["case-%04d"%i for i in range(1032)]
    need([row["directory"] for row in report["sessions"]]==names,"all exact original child processes")
    for session in report["sessions"]:
        need(session["exit_code"]==0 and session["stdout_EOF"] is True and session["stderr_EOF"] is True,
             "each actual native child reached successful terminal streams")
    sessions=[]
    for index,reader,execute,field in (
        (0,OriginalReplay,native.old.controls,"original60015_controls"),
        (1,Replay,native.controls,"new60016_controls")):
        run=reader(root/names[index],build)
        value=execute(run)
        need(value==report[field],"all unchanged original lifecycle, header and refusal controls")
        sessions.append(run.finish(report["sessions"][index]))
    counts={key:0 for key in EXPECTED}
    with gzip.open(root/"cases.jsonl.gz","rb") as stream:
        for index,(row,observed,session) in enumerate(zip(recipes,actual,report["sessions"][2:])):
            line=stream.readline()
            need(line.endswith(b"\n"),"one complete original numerical row")
            saved=json.loads(line)
            need(saved["directory"]==names[index+2] and saved["session"]==session,
                 "original case joins its exact native child")
            run=Replay(root/names[index+2],build)
            value=native.execute(run,row,observed)
            need(value=={key:item for key,item in saved.items() if key not in ("directory","session")},
                 "every complete original graph, gradient, Storage, Version, physical and logical byte")
            need(value["status"]=="PASS_NATIVE_ACTUAL_CHAINED_AS_STRIDED_CASE"
                 and value["view_constructions"]==len(value["constructions"])==row["chain_depth"]
                 and value["backward_calls"]==len(value["backward"])==4
                 and value["gradient_clear_calls"]==1
                 and value["complete_prefix_rollbacks"]==row["chain_depth"]+5
                 and value["stale_refusals"]==row["chain_depth"]+4
                 and value["actual_differences"]==[] and value["all_owners_reclaimed"] is True,
                 "all literal original per-case numerical and lifetime predicates")
            counts["cases_attempted"]+=1;counts["forward_success"]+=1
            counts["view_constructions"]+=value["view_constructions"]
            counts["backward_success"]+=value["backward_calls"]
            counts["gradient_clear"]+=value["gradient_clear_calls"]
            counts["prefix_rollbacks"]+=value["complete_prefix_rollbacks"]
            counts["stale_refusals"]+=value["stale_refusals"]
            counts["actual_mismatches"]+=len(value["actual_differences"])
            sessions.append(run.finish(session))
            if (index+1)%64==0 or index+1==1032:
                print(json.dumps(dict(completed=index+1,planned=1032)),flush=True)
        need(stream.read()==b"","whole gzip footer and no trailing case rows")
    need(counts==report["counts"]==EXPECTED,"all nine original counters independently rebuilt")
    for key in ("frames","owner_observations","rollback_frames"):
        need(sum(row[key] for row in sessions)==report[key],"all original "+key+" independently rebuilt")
    need(native.bind(binary,build_path)==build and native.reader.read(args.reference,recipes)[1]==reference,
         "all full source, products and actual oracle unchanged after readback")
    need(inventory(root)==originals,"all original evidence files and bytes unchanged")
    need(all(native.identity(path)==pin for path,pin in reader_sources.items()),"every complete reader source unchanged")
    result=dict(schema="heptatorch.chained-as-strided.complete-readback.v1",
        status="PASS_COMPLETE_CHAINED_AS_STRIDED1032_RAW_READBACK",counts=counts,build=build,reference=reference,
        population_sha256=native.POPULATION,original_inventory=originals,original_report=native.identity(root/"report.json"),
        complete_original_files=len(originals),complete_original_bytes=sum(pin["bytes"] for pin in originals.values()),
        sessions=sessions,complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in sessions),
        frames=sum(row["frames"] for row in sessions),owner_observations=sum(row["owner_observations"] for row in sessions),
        rollback_frames=sum(row["rollback_frames"] for row in sessions),transport_derivation=TRANSPORT,
        reader_sources=reader_sources,native_derivation=native.DERIVATION,
        native_executed_by_reader=False,torch_executed_by_reader=False,
        original_evidence_modified=False,original_numerical_oracle_modified=False,
        parent_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","counts","complete_original_files",
        "complete_owner_bytes_read","frames","owner_observations","rollback_frames")}),flush=True)


if __name__=="__main__":
    main()
