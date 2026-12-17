#!/usr/bin/env python3
"""Exact common2699 four-case F64 factory successor and lossless full physical replay."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
import cases
import engine
import legacy
import reference_read
import transport

def arguments():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=("native","replay","legacy","legacy-replay"),required=True)
    for flag in ("binary","build-report","parent-source","donor-parent-source",
                 "base-build-report","common-build-report","reference","output"):
        p.add_argument("--"+flag,type=Path,required=True)
    p.add_argument("--evidence",type=Path)
    p.add_argument("--temporary-root",type=Path,required=True)
    a=p.parse_args()
    if not (sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__):
        p.error("use isolated Python -I -B, assertions enabled")
    if ("replay" in a.mode)!=(a.evidence is not None):
        p.error("exact recorded evidence is required only by replay modes")
    for name,value in vars(a).items():
        if isinstance(value,Path):setattr(a,name,value.absolute())
    return a

def capture_sources(output,inputs):
    result={}
    for path in binding.source_paths():
        raw=inputs.bind(path)
        relative=path.relative_to(binding.ROOT)
        target=output/"producer"/relative
        target.parent.mkdir(parents=True,exist_ok=True)
        with target.open("xb") as stream:stream.write(raw)
        os.chmod(target,inputs.records[str(path.absolute())]["mode"])
        binding.need(target.read_bytes()==raw,"whole original/current producer captured")
        result[str(relative)]=binding.bytes_identity(raw)
    return result

def current_sources(output,expected):
    for relative,record in expected.items():
        raw=(binding.ROOT/relative).read_bytes()
        binding.need(binding.bytes_identity(raw)==record
                     and (output/"producer"/relative).read_bytes()==raw,
                     "complete native producer capture still equals current exact source")
    binding.need({str(p.relative_to(binding.ROOT)) for p in binding.source_paths()}==set(expected),
                 "whole explicit producer census unchanged")

def main():
    a=arguments();started=time.monotonic()
    binding.need(a.temporary_root.is_dir() and not a.temporary_root.is_symlink(),
                 "explicit ordinary temporary root")
    binding.need(a.output.parent.is_dir() and not a.output.exists(),"fresh complete evidence output")
    binding.need(os.stat(a.output.parent).st_dev==os.stat(a.temporary_root).st_dev,
                 "explicit output and temporary root on one declared filesystem")
    os.environ["TMPDIR"]=str(a.temporary_root)
    a.output.mkdir()
    inputs=binding.Inputs();results=[];finished=[]
    pure="replay" in a.mode;old=a.mode.startswith("legacy")
    try:
        binding.save(a.output/"invocation.json",dict(argv=sys.argv,mode=a.mode,
            temporary_root=str(a.temporary_root),same_output_and_temporary_filesystem=True,
            new_native_processes=not pure,whole_old_group_qualification_transferred=False))
        source_files=capture_sources(a.output,inputs)
        before=binding.bind(a);binding.save(a.output/"complete-build-before.json",before)
        rows,observed,reference_before=reference_read.read_reference(a.reference)
        reference_files=binding.census(a.reference,inputs)
        binding.save(a.output/"complete-reference-before.json",reference_before)
        native=transport.original(inputs);wire=native.load_wire(binding.ROOT,inputs.bind)
        Live,Replay=transport.classes(native)
        original_functions,original_proofs=legacy.build()
        original_proofs=legacy.source_check(wire)
        binding.save(a.output/"original-refusal-source-proof.json",original_proofs)
        expected=None;original_files=None
        if pure:
            original_files=binding.census(a.evidence,inputs)
            expected=json.loads(inputs.bind(a.evidence/"report.json"))
            binding.need(expected["schema"]=="heptatorch.common2699.f64-factory-successor.native.v1"
                 and expected["mode"]==("legacy" if old else "native")
                 and expected["source_sha256"]==binding.SOURCE and expected["native_sha256"]==binding.NATIVE,
                 "same exact actual native image and explicit original population")
            current_sources(a.evidence,expected["source_files"])
        selected=list(zip(rows,observed))[::2] if old else list(zip(rows,observed))
        for index,(sample,actual) in enumerate(selected):
            directory=(a.evidence if pure else a.output)/("case-%02d"%index)
            session=(Replay if pure else Live)(a.binary,wire,directory,inputs.bind)
            n=native.Observer(session,wire,{})
            result=None
            try:
                if old:
                    result=engine.legacy_probe(n,native,sample,actual,original_functions,original_proofs)
                else:
                    result=engine.execute(n,native,sample,actual)
            finally:
                stream=session.finish()
                finished.append(dict(case=index,**stream))
            results.append(dict(result=result,transport=stream))
            if pure:
                binding.need(results[-1]==expected["results"][index],
                             "entire reconstructed predicate result and complete physical transport equals actual native")
            binding.save(a.output/("result-%02d.json"%index),results[-1])
        binding.need(len(results)==(2 if old else 4),"complete fixed F64 scope with no skipped cases")
        if pure:binding.need(results==expected["results"],"whole original population fully replayed")
        current_sources(a.output,source_files)
        rows_after,actual_after,reference_after=reference_read.read_reference(a.reference)
        binding.need((rows_after,actual_after,reference_after)==(rows,observed,reference_before),
                     "complete actual reference re-read after every original predicate")
        binding.need(binding.census(a.reference,inputs)==reference_files,"all physical reference files unchanged")
        after=binding.bind(a);binding.save(a.output/"complete-build-after.json",after)
        binding.need(before==after,"complete original three-build admission unchanged before/after")
        inputs.recheck()
        if pure:binding.need(binding.census(a.evidence,inputs)==original_files,"all complete native evidence unchanged")
        binding.save(a.output/"inputs.json",inputs.records)
        status=("PASS_PURE_REPLAY_OF_RETAINED_ORIGINAL_FAILURES" if pure else
                "FAIL_ORIGINAL_F64_REFUSAL_PREDICATES_RETAINED") if old else (
                "PASS_ALL4_AND_EVERY_PHYSICAL_OWNER_REPLAYED" if pure else "PASS_ALL4_EXPLICIT_F64_FACTORY_SUCCESSOR_CASES")
        report=dict(schema="heptatorch.common2699.f64-factory-successor."+("replay" if pure else "native")+".v1",
            status=status,mode=a.mode,source_sha256=binding.SOURCE,native_sha256=binding.NATIVE,
            cases=len(results),actual_reference_cases=4,actual_reference_events=20,
            source_files=source_files,reference=reference_before,reference_files=reference_files,
            complete_physical_native_files=original_files if pure else None,
            sessions=len(finished),frames=sum(r["frames"] for r in finished),
            owner_reads=sum(r["owner_reads"] for r in finished),mapping_reads=sum(r.get("mapping_reads",0) for r in finished),
            results=results,source_before_after_equal=True,reference_before_after_equal=True,
            complete_three_build_before_after_equal=True,original_expected_status5_predicate_unchanged=True,
            original_failures_reclassified_as_numerical_success=False,
            full_f64_autograd_or_historical_group_qualification_claimed=False,
            torch_executed_here=False,native_executed_here=not pure,elapsed_seconds=time.monotonic()-started)
        if not old:
            report.update(backward_calls=sum(r["result"]["actual_backward_calls"] for r in results),
                leaf_retain_noops=sum(r["result"]["actual_leaf_retain_noops"] for r in results),
                prefix_rollbacks=sum(r["result"]["successful_prefix_rollbacks"] for r in results),
                stale_capability_refusals=sum(r["result"]["stale_capability_refusals"] for r in results))
            binding.need([report[k] for k in ("backward_calls","leaf_retain_noops","prefix_rollbacks","stale_capability_refusals")]
                         ==[12,8,26,26],"complete exact new-contract counter population")
        binding.save(a.output/"report.json",report)
        print(json.dumps({k:report[k] for k in ("status","cases","sessions","frames","owner_reads")}),flush=True)
        return 1 if old and not pure else 0
    except BaseException:
        binding.save(a.output/"failure.json",dict(status="FAIL",mode=a.mode,completed=len(results),
            completed_transports=finished,traceback=traceback.format_exc(),inputs=inputs.records))
        raise

if __name__=="__main__":
    raise SystemExit(main())
