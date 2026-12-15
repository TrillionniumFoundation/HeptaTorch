#!/usr/bin/env python3
"""Strict reversible scheduling adapter for the unchanged f735 boundary gate."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
FILES=("README.md","run.py","worker.py")
FROZEN={
    "README.md":"2890f9cdd219c57f0e785ce01b547bc49abb717da830e5d0a4f34fd0d9c9855f",
    "gate.py":"a913660fd9cf1d47c366f32f44e916f840eff0fa4c96a2f83a6140fc79940372",
    "live.py":"501b44a3e52eedc1e37a1b53e65a0ade24b61e92252fc97c0f15cf73aa4bc46d",
    "run.py":"c454a490168371248bb1beedc2135411b69b5883664f486163f59499f104a522",
    "support.py":"068b5f842b2294710b7728db23fcb1e6999c5681f9dc302d65bb1262a4367397",
}


def need(value,message):
    if not value:raise AssertionError(message)


def read(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link source")
    raw=path.read_bytes();b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete source read")
    return raw


def identity(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def inventory():
    need({str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}==set(FILES),"complete independent parallel adapter population")
    return {name:identity(HERE/name) for name in FILES}


def verify_frozen(producer):
    directory=Path(producer)/"boundary"
    need({str(p.relative_to(directory)) for p in directory.rglob("*") if p.is_file()}==set(FROZEN),"unchanged five-file original native gate population")
    result={name:identity(directory/name) for name in FROZEN}
    need(all(result[name]["sha256"]==pin for name,pin in FROZEN.items()),"all five complete f735 sources remain unchanged")
    return result


def assignment(worker_id,workers):
    need(1<=workers<=16 and 0<=worker_id<workers,"fixed valid independent worker assignment")
    return dict(worker_id=worker_id,workers=workers,formula="batch.index > 0 and (batch.index - 1) % workers == worker_id",first_batch_excluded=True,total_cases=29920,total_batches=484)


def adapt(raw):
    need(hashlib.sha256(raw).hexdigest()==FROZEN["live.py"],"entire unchanged original live driver")
    original=raw.decode("utf-8")
    replacements=[
      ('    parser.add_argument("--phase",choices=("first","remaining"),required=True)\n    args=parser.parse_args()',
       '    parser.add_argument("--worker-id",type=int,required=True)\n    parser.add_argument("--workers",type=int,required=True)\n    args=parser.parse_args()\n    args.phase="worker"\n    _parallel.assignment(args.worker_id,args.workers)'),
      ('    if args.phase=="first":\n        record.mkdir(parents=True,exist_ok=False)\n        for name in ("reports","inputs","manifests","sealed","checkpoints"):(record/name).mkdir()\n    else:B.need(record.is_dir(),"resume the existing first-batch record")',
       '    record.mkdir(parents=True,exist_ok=False)\n    for name in ("reports","inputs","manifests","sealed","checkpoints"):(record/name).mkdir()'),
      ('    phase_path=record/("phase-first.json" if args.phase=="first" else "report.json")',
       '    report["parallel_assignment"]=_parallel.assignment(args.worker_id,args.workers)\n    report["parallel_adapter"]=_parallel.admission\n    phase_path=record/"report.json"'),
      ('        plan=B.batches(specs)',
       '        full_plan=B.batches(specs)\n        plan=[batch for batch in full_plan if batch["index"]>0 and (batch["index"]-1)%args.workers==args.worker_id]\n        B.need(bool(plan),"nonempty fixed worker partition")'),
      ('            B.need(batch["index"]==len(checkpoints),"contiguous fixed batch sequence with no skips")',
       '            B.need(batch["index"]==plan[len(checkpoints)]["index"],"contiguous assigned fixed batch sequence with no skips")'),
      ('                status="PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY",batch=batch,child=child,files=files,',
       '                status="PASS_COMPLETE_BOUNDARY_BATCH_NATIVE_AND_PURE_REPLAY",batch=batch,child=child,files=files,\n                parallel_assignment=report["parallel_assignment"],parallel_adapter=report["parallel_adapter"],'),
      ('            checkpoint=dict(status=batch_report["status"],batch=batch,',
       '            checkpoint=dict(status=batch_report["status"],batch=batch,\n                parallel_assignment=report["parallel_assignment"],parallel_adapter=report["parallel_adapter"],'),
      ('        expected_cases=64 if args.phase=="first" else 29920\n        expected_batches=1 if args.phase=="first" else 484',
       '        expected_cases=sum(len(batch["indices"]) for batch in plan)\n        expected_batches=len(plan)'),
      ('        report.update(status="PASS_FIXED_FIRST64_NATIVE_REPLAY_BATCH_ONLY" if args.phase=="first" else "PASS_ALL_29920_BOUNDARY215_NATIVE_AND_COMPLETE_RAW_REPLAYS",',
       '        report.update(status="PASS_ASSIGNED_BOUNDARY215_NATIVE_AND_COMPLETE_RAW_REPLAYS",'),
      ('        B.need("torch" not in sys.modules,"native and pure replay phases import no Torch")',
       '        _parallel.verify()\n        B.need("torch" not in sys.modules,"native and pure replay phases import no Torch")'),
    ]
    modified=original
    for old,new in replacements:
        need(modified.count(old)==1,"exact one scheduling substitution")
        modified=modified.replace(old,new,1)
    inverse=modified
    for old,new in reversed(replacements):
        need(inverse.count(new)==1,"exact one inverse scheduling substitution")
        inverse=inverse.replace(new,old,1)
    need(inverse==original,"complete byte-for-byte inverse to the frozen live driver")
    def other_nodes(text):
        return [ast.dump(node,include_attributes=False) for node in ast.parse(text).body
                if not isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) or node.name!="main"]
    need(other_nodes(modified)==other_nodes(original),"every import, global, seal, checkpoint verifier and entrypoint AST unchanged")
    return modified,dict(original_live_sha256=hashlib.sha256(raw).hexdigest(),
        adapted_live_sha256=hashlib.sha256(modified.encode()).hexdigest(),
        inverse_live_sha256=hashlib.sha256(inverse.encode()).hexdigest(),
        exact_reversible_substitutions=len(replacements),
        only_main_scheduling_and_provenance_changed=True,
        original_gate_and_all_numerical_Owner_replay_predicates_unmodified=True,
        original_full_before_and_after_build_and_reference_binding_unmodified=True)


def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("--producer",type=Path,required=True)
    args,_=parser.parse_known_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated no-site exact scheduling adapter")
    producer=args.producer.resolve(strict=True);own=inventory();frozen=verify_frozen(producer)
    source=producer/"boundary/live.py";modified,admission=adapt(read(source))
    admission.update(driver_files=own,frozen_boundary_files=frozen)
    def verify():
        need(inventory()==own and verify_frozen(producer)==frozen,"whole parallel adapter and frozen gate unchanged after actual work")
    parallel=types.SimpleNamespace(assignment=assignment,admission=admission,verify=verify)
    namespace={"__file__":str(source),"__name__":"boundary215_parallel_scheduling_adapter","_parallel":parallel}
    exec(compile(modified,str(source),"exec",dont_inherit=True,optimize=0),namespace)
    namespace["main"]()


if __name__=="__main__":main()
