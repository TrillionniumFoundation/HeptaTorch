#!/usr/bin/env python3
"""Run every original Saved4/17 predicate on the fixed fully bound native2841 ELF."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import lzma
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent

def need(value,message):
    if not value:raise ValueError(message)
def identity(path):
    raw=Path(path).read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    with Path(path).open("x") as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def load(path,name):
    before=identity(path);spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(identity(path)==before,"complete producer unchanged");return module
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--cpu",type=int,required=True)
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original assertions enabled and no bytecode writes")
    need(args.cpu in os.sched_getaffinity(0),"explicit available single CPU")
    os.sched_setaffinity(0,{args.cpu})
    out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
    adapter=load(HERE/"adapt.py","saved4_complete_source_adapter")
    before={str(p):identity(p) for p in adapter.source_paths()}
    save(out/"producer-inputs-before.json",before)
    inverse=adapter.generate(out/"derived")
    binding=load(out/"derived/binding.py","saved4_supervisor_complete_binding")
    cold_before=binding.verify_build(args.build)
    save(out/"complete-build-before.json",cold_before)
    driver=out/"derived/test_saved_owner10.py"
    bootstrap="import pathlib,sys;p=pathlib.Path(sys.argv[1]);sys.argv=sys.argv[1:];sys.path.insert(0,str(p.parent));exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),{'__name__':'__main__','__file__':str(p)})"
    argv=[sys.executable,"-I","-S","-B","-c",bootstrap,str(driver),
        "--build",str(args.build.resolve()),"--protocol",str(out/"derived/wire/protocol.py"),
        "--output",str(out/"actual")]
    process=out/"process";process.mkdir()
    request=dict(argv=argv,cwd=str(out/"derived"),timeout_seconds=1200,affinity=[args.cpu])
    save(process/"request.json",request)
    start=time.monotonic()
    child=subprocess.Popen(argv,cwd=out/"derived",stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    timed_out=False
    try:stdout,stderr=child.communicate(timeout=1200)
    except subprocess.TimeoutExpired:
        timed_out=True;os.killpg(child.pid,signal.SIGKILL);stdout,stderr=child.communicate(timeout=20)
    (process/"stdout").write_bytes(stdout);(process/"stderr").write_bytes(stderr)
    terminal=dict(request=request,pid=child.pid,exit_code=child.returncode,timed_out=timed_out,
        stdout_EOF=True,stderr_EOF=True,elapsed_seconds=time.monotonic()-start,
        stdout=identity(process/"stdout"),stderr=identity(process/"stderr"))
    save(process/"terminal.json",terminal)
    cold_after=binding.verify_build(args.build)
    save(out/"complete-build-after.json",cold_after)
    after={str(p):identity(p) for p in adapter.source_paths()}
    save(out/"producer-inputs-after.json",after)
    need(cold_before==cold_after and before==after,"all complete cold and producer inputs unchanged")
    actual_path=out/"actual/report.json"
    actual=json.loads(actual_path.read_bytes()) if actual_path.is_file() else {}
    passed=child.returncode==0 and not timed_out and not stderr and actual.get("status")=="PASS"
    report=dict(schema="heptatorch.saved-owner4-native2841.actual.v1",
        status="PASS_COMPLETE_ORIGINAL_SAVED4_AND_17_NEGATIVES" if passed else "FAIL_COMPLETE_ORIGINAL_SAVED4_AND_17_NEGATIVES",
        target_profile=binding.PROFILE,terminal=terminal,actual_report=identity(actual_path) if actual_path.exists() else None,
        complete_original_source_inverses=True,complete_original_672_owner_preserved=True,
        original_isolated_transition_scope_unchanged=True,
        separate_exact_I64_ViewInfo_transition_selected_explicitly=True,
        complete_original_cold_reader_before_after=True,
        all_cold_and_source_inputs_unchanged=True,native_executed=bool(actual.get("cases")),
        Torch_executed=False,historical_numerical_qualification_transferred=False,
        original_Generator131_gate_modified=False,full_pytorch_rewrite_complete=False)
    if passed:
        cases=actual["cases"]
        need([row["name"] for row in cases]==["mixed-view-release","duplicate-slots","gradient-detach-cleanup","Saved-Version-history"]
             and all(row["status"]=="PASS" and row["EOF_exit_code"]==0
             and row["all_responses_before_stdin_EOF"] is True for row in cases),"all original four complete real children")
        negatives=actual["negative_controls"]
        need(negatives["status"]=="PASS" and negatives["negative_count"]==17
             and len(negatives["cases"])==17 and negatives["new_native_executions"]==0
             and negatives["target_memory_written"] is False
             and all(r["expected_rule"]==r["observed_rule"] and r["native_snapshot_unchanged"] is True for r in negatives["cases"]),
             "all seventeen original copied adversarial predicates")
        history=load(out/"derived/history_transition.py","saved4_independent_history_controls")
        history_controls=history.run_copied_controls(out/"actual",out/"history-controls")
        save(out/"history-ledger-source-inverse.json",history.history_ledger()[1])
        snapshots=0;live_saved_observations=0;maximum_live_saved=0;owner_bytes=0
        for case in cases:
            directory=out/"actual"/case["name"]
            with gzip.open(directory/"snapshots.jsonl.gz","rb") as stream:
                for line in stream:
                    row=json.loads(line);snapshot=row["snapshot"];raw=row["raw"]
                    archived=(directory/raw["path"]).read_bytes()
                    need(len(archived)==raw["archive_bytes"] and hashlib.sha256(archived).hexdigest()==raw["archive_sha256"],
                         "every archived complete original own-child Owner")
                    original=lzma.decompress(archived)
                    need(len(original)==raw["bytes"]==snapshot["length"]
                         and hashlib.sha256(original).hexdigest()==raw["sha256"]==snapshot["full_sha256"],
                         "every complete raw Owner restored through EOF")
                    count=sum(r[1]==1 for r in snapshot["tables"].get("5",[]))
                    maximum_live_saved=max(maximum_live_saved,count)
                    live_saved_observations+=count>0;snapshots+=1;owner_bytes+=len(original)
        need(snapshots==actual["snapshot_checks"] and maximum_live_saved>0 and live_saved_observations>0,
             "actual nonempty kind5 Saved population observed under all original predicates")
        report.update(cases=4,negative_controls=17,maximum_live_saved=maximum_live_saved,
            nonempty_live_saved_owner_observations=live_saved_observations,
            complete_owner_snapshots=snapshots,complete_owner_logical_bytes=owner_bytes,
            original_counters={k:actual[k] for k in ("frames_before_EOF","snapshot_checks","isolated_transition_checks","ordinary_rollback_bytes","checks")},
            separate_history_copied_negative_controls=history_controls,
            live_Saved_nonempty_coverage=True)
    save(out/"report.json",report)
    print(json.dumps(report,sort_keys=True),flush=True)
    if not passed:raise SystemExit(1)

if __name__=="__main__":
    main()
