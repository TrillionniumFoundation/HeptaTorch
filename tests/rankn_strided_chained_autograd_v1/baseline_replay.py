#!/usr/bin/env python3
"""Read every original old2398 chain failure frame and complete Owner without execution."""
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
spec=importlib.util.spec_from_file_location("chain1032_complete_old_baseline",HERE/"baseline.py")
baseline=importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
native,s,need=baseline.old,baseline.s,baseline.need
ORIGINAL=HERE.parent/"rankn_triangle_autograd_v1/replay.py"
ORIGINAL_SHA="8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
raw=ORIGINAL.read_bytes()
need(hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA,"whole original complete raw transport")
text=raw.decode()
selected={node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and node.name in ("Replay","inventory","json_lines")}
need(set(selected)=={"Replay","inventory","json_lines"},"all unchanged complete original transport definitions")
cas=baseline.load(HERE.parent/"rankn_views/owner_cas.py","chain1032_baseline_cas")
scope=dict(native=native,s=s,cas=cas,struct=struct,json=json,Path=Path)
exec(compile("\n\n".join(selected.values())+"\n",str(HERE/"unchanged-baseline-transport.py"),"exec"),scope)
Replay,inventory=(scope[name] for name in ("Replay","inventory"))
TRANSPORT=dict(original=baseline.identity(ORIGINAL),
    definitions={name:dict(bytes=len(body.encode()),sha256=s.sha(body.encode())) for name,body in selected.items()},
    complete_original_definitions_unchanged=True)
need(ORIGINAL.read_bytes()==raw,"complete transport source stable")


def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    baseline.arguments(parser)
    parser.add_argument("--native",type=Path,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated whole failure reader")
    root=args.native.resolve(strict=True)
    originals=inventory(root)
    report=json.loads((root/"report.json").read_bytes())
    need(report["status"]=="OPEN_OLD2398_CHAINED_AS_STRIDED_DIFFERENTIAL"
         and report["complete_population_attempted"] is True and report["native_chained_autograd_qualified"] is False,
         "literal fully captured old image failure remains a failure")
    binary,build_path=args.runtime.resolve(strict=True),args.build_report.resolve(strict=True)
    build=baseline.bind(binary,build_path)
    need(build==report["build"]==report["post_execution_build"],"same whole old2398 image and build sources")
    recipes=baseline.cases.cases()
    actual,reference=baseline.reader.read(args.reference.resolve(strict=True),recipes)
    need(reference==report["reference"] and baseline.cases.digest(recipes)==report["population_sha256"]==baseline.POPULATION,
         "every complete actual oracle row and source unchanged")
    expected=dict(cases_attempted=1032,complete_refusals=1032,actual_construction_success=1032,
        actual_backward_success=4128,native_backward_executed=0,capture_failures=0)
    need(report["counts"]==expected and report["failures"]==[] and report["planned_view_constructions"]==2316,
         "all original fixed baseline denominators before replay")
    required={p.relative_to(baseline.ROOT).as_posix() for p in baseline.producer_paths()}
    need(set(report["sources"])==required,"complete exact baseline producer census")
    for name,pin in report["sources"].items():
        need(baseline.identity(root/"producer"/name)==pin==baseline.identity(baseline.ROOT/name),
             "every saved and current whole original producer")
    reader_sources={str(p.resolve()):baseline.identity(p) for p in
        (Path(__file__),ORIGINAL,HERE/"baseline.py",HERE.parent/"rankn_views/owner_cas.py")}
    need(baseline.identity(root/"cases.jsonl.gz")==report["complete_cases"],"entire compressed baseline records")
    names=["case-%04d"%i for i in range(1032)]
    need([item["directory"] for item in report["sessions"]]==names,"every original baseline child")
    sessions=[]
    with gzip.open(root/"cases.jsonl.gz","rb") as stream:
        for index,(row,observed,session) in enumerate(zip(recipes,actual,report["sessions"])):
            line=stream.readline()
            need(line.endswith(b"\n"),"complete original case row")
            saved=json.loads(line)
            need(saved["directory"]==names[index] and saved["session"]==session
                 and session["exit_code"]==0 and session["stdout_EOF"] is True and session["stderr_EOF"] is True,
                 "every actual original child reached terminal streams")
            run=Replay(root/names[index],build)
            value=baseline.execute(run,row,observed)
            need(value=={key:item for key,item in saved.items() if key not in ("directory","session")},
                 "every complete original observed failure, logical byte, physical byte and Owner replays identically")
            need(value["construction_success"]==value["construction_refusal"]==value["complete_prefix_rollbacks"]==
                 value["stale_refusals"]==1 and value["native_refusal_status"]==7
                 and value["actual_construction_status"]=="success" and value["backward_not_attempted"]==4
                 and value["all_owners_reclaimed"] is True,"all literal old image failure predicates preserved")
            sessions.append(run.finish(session))
        need(stream.read()==b"","whole original gzip trailer and no extra cases")
    for key in ("frames","owner_observations","rollback_frames"):
        need(sum(row[key] for row in sessions)==report[key],"whole independently rebuilt baseline "+key)
    need(baseline.bind(binary,build_path)==build and baseline.reader.read(args.reference,recipes)[1]==reference,
         "all old image products and actual references unchanged after complete read")
    need(inventory(root)==originals,"every original baseline byte unchanged")
    need(all(baseline.identity(p)==pin for p,pin in reader_sources.items()),"all original reader producers unchanged")
    result=dict(schema="heptatorch.chained-as-strided2398.baseline-readback.v1",
        status="PASS_COMPLETE_OLD2398_CHAIN_FAILURE_RAW_READBACK",counts=expected,build=build,reference=reference,
        population_sha256=baseline.POPULATION,original_inventory=originals,
        original_report=baseline.identity(root/"report.json"),complete_original_files=len(originals),
        complete_original_bytes=sum(pin["bytes"] for pin in originals.values()),sessions=sessions,
        complete_owner_bytes_read=sum(row["complete_owner_bytes_read"] for row in sessions),
        frames=sum(row["frames"] for row in sessions),owner_observations=sum(row["owner_observations"] for row in sessions),
        rollback_frames=sum(row["rollback_frames"] for row in sessions),transport_derivation=TRANSPORT,
        reader_sources=reader_sources,native_executed_by_reader=False,torch_executed_by_reader=False,
        old2398_chain_gap_remains_open=True,original_evidence_modified=False,
        failure_relabelled_as_success=False,native_chained_autograd_qualified=False,full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps({key:result[key] for key in ("status","counts","complete_original_files","complete_owner_bytes_read",
        "frames","owner_observations","rollback_frames")}),flush=True)


if __name__=="__main__":
    main()
