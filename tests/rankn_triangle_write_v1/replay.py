#!/usr/bin/env python3
"""Replay all original write frames and complete raw Owner snapshots without native execution."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent


def load(path,name):
    import importlib.util
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


native=load(HERE/"native.py","triangle_write_original_native_predicates")
s=native.s
ORIGINAL=HERE.parent/"rankn_triangle_autograd_v1/replay.py"
s.need(s.sha(ORIGINAL.read_bytes())=="8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945",
       "complete frozen raw transport and lossless Owner reader")
transport=load(ORIGINAL,"triangle_write_original_pure_transport")
# One protocol Payload class and the new complete physical decoder; every
# inherited framed transport and full-Owner method remains unchanged.
transport.native=native
transport.s=s
Replay=transport.Replay
inventory=transport.inventory
json_lines=transport.json_lines


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("native","runtime","build-report","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--reference",type=Path)
    mode.add_argument("--capture-only",action="store_true")
    args=parser.parse_args()
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "run unoptimized Python -I -S -B")
    root=args.native.resolve(strict=True)
    originals=inventory(root)
    report=json.loads((root/"report.json").read_bytes())
    allowed=("PASS_NATIVE_TRIANGLE_WRITE_CAPTURE_ONLY",) if args.capture_only else (
        "FAIL_NATIVE_TRIANGLE_WRITE_BOUNDED_DIFFERENTIAL",
        "PASS_NATIVE_TRIANGLE_WRITE_BOUNDED_WITH_COMPLETE_DIAGNOSTICS")
    s.need(report["schema"]=="heptatorch.rankn-triangle-write.native.v1"
           and report["status"] in allowed and report["native_executed"] is True
           and report["actual_torch_comparison"] is (not args.capture_only)
           and report["diagnostic_population_preserved"] is True,
           "complete original native mode and full predefined diagnostics")
    binary=args.runtime.resolve(strict=True)
    build_report=args.build_report.resolve(strict=True)
    build=native.bind(binary,build_report)
    s.need(build==report["build"]==report["post_execution_build"],
           "same complete source inverse, two cold builds and exact original ELF")
    recipes=native.cases.cases()
    observations,reference=(None,None) if args.capture_only else native.reader.read(args.reference,recipes)
    s.need(reference==report["reference"] and len(recipes)==report["cases"]==report["planned_cases"]==6660
           and native.cases.digest(recipes)==report["population_sha256"]
           and native.cases.coverage(recipes)==report["coverage"],
           "every original raw case and diagnostic remains in its frozen population")
    paths={path.relative_to(native.ROOT).as_posix() for path in native.producer_paths()}
    s.need(set(report["sources"])==paths,"exact entire producer census")
    for relative,digest in report["sources"].items():
        raw=(root/"producer"/relative).read_bytes()
        s.need(s.sha(raw)==digest and raw==(native.ROOT/relative).read_bytes(),
               "every entire original producer is unchanged")
    results=json_lines(root/"cases.jsonl")
    s.need(len(results)==6660,"every original complete native observation retained")
    expected_names=[f"batch-{index:04d}" for index in range((6660+native.BATCH-1)//native.BATCH)]+["controls"]
    s.need([row["directory"] for row in report["sessions"]]==expected_names,
           "complete original bounded native sessions and controls")
    replayed,outcomes=[],[]
    cursor=0
    for session in report["sessions"][:-1]:
        run=Replay(root/session["directory"],build)
        count=min(native.BATCH,6660-cursor)
        for _ in range(count):
            outcome=native.execute(run,recipes[cursor],None if observations is None else observations[cursor])
            outcome["session"]=session["directory"]
            s.need(outcome==results[cursor],"every original raw value, identity, diagnostic and mismatch replays exactly")
            outcomes.append(outcome)
            cursor+=1
        replayed.append(run.finish(session))
        print(native.cases.canonical(dict(completed=cursor,planned=6660)),flush=True)
    run=Replay(root/"controls",build)
    s.need(native.controls(run)==report["controls"],"every entire original protocol/AD/transaction control")
    replayed.append(run.finish(report["sessions"][-1]))
    counts=native.summed(outcomes)
    s.need(cursor==6660 and counts==report["counts"],"all actual original write counters recomputed")
    s.need({key:counts[key] for key in ("cases","bounded","diagnostics","native_success","native_refused",
           "write_prefix_rollbacks","stale_refusals")}==dict(cases=6660,bounded=5580,diagnostics=1080,
           native_success=5580,native_refused=1080,write_prefix_rollbacks=5580,stale_refusals=6660),
           "all fixed complete native denominator counts")
    for key in ("frames","owner_observations","rollback_frames"):
        s.need(sum(item[key] for item in replayed)==report[key],"all complete original "+key)
    expected_status="PASS_NATIVE_TRIANGLE_WRITE_CAPTURE_ONLY" if args.capture_only else (
        "FAIL_NATIVE_TRIANGLE_WRITE_BOUNDED_DIFFERENTIAL" if counts["bounded_mismatches"] else
        "PASS_NATIVE_TRIANGLE_WRITE_BOUNDED_WITH_COMPLETE_DIAGNOSTICS")
    s.need(report["status"]==expected_status
           and report["bounded_numerical_parity_closed"] is (not args.capture_only and counts["bounded_mismatches"]==0)
           and report["complete_write_population_parity_closed"] is
               (not args.capture_only and counts["bounded_mismatches"]==counts["diagnostic_mismatches"]==0),
           "every original qualification flag follows all recomputed mismatches")
    s.need(native.bind(binary,build_report)==build,"all original complete cold-build bytes unchanged after replay")
    if observations is not None:
        s.need(native.reader.read(args.reference,recipes)[1]==reference,"all actual reference bytes unchanged")
    s.need(inventory(root)==originals,"exact complete original file census and bytes unchanged by pure reader")
    result=dict(schema="heptatorch.rankn-triangle-write.replay.v1",
        status="PASS_COMPLETE_TRIANGLE_WRITE_RAW_READBACK",cases=cursor,counts=counts,
        original_native_status=report["status"],build=build,reference=reference,
        complete_owner_bytes_read=sum(item["complete_owner_bytes_read"] for item in replayed),
        frames=sum(item["frames"] for item in replayed),
        owner_observations=sum(item["owner_observations"] for item in replayed),
        rollback_frames=sum(item["rollback_frames"] for item in replayed),
        complete_original_files=len(originals),complete_original_bytes=sum(v["bytes"] for v in originals.values()),
        original_inventory=originals,sessions=replayed,original_report=native.reader.identity(root/"report.json"),
        actual_torch_comparison=not args.capture_only,
        bounded_numerical_parity_closed=report["bounded_numerical_parity_closed"],
        complete_write_population_parity_closed=report["complete_write_population_parity_closed"],
        diagnostic_population_preserved=True,native_executed_by_reader=False,torch_executed_by_reader=False,
        original_evidence_modified=False,full_pytorch_rewrite_complete=False)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(native.cases.canonical({key:result[key] for key in
          ("status","cases","counts","complete_original_files","complete_owner_bytes_read")}))


if __name__=="__main__":
    main()
